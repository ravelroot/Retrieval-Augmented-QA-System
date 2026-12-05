from __future__ import annotations

import csv
import hashlib
import io
import json
import logging
import math
import re
import secrets
import time
import unicodedata
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path
from typing import Literal
from urllib.parse import urlparse

from fastapi import APIRouter, Depends, File, Form, Query, Response, UploadFile
from fastapi.responses import FileResponse, StreamingResponse
from pypdf import PdfReader
from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from nexo import __version__, audit, db, jobs, knowledge, runtime, webhooks
from nexo.api import schemas as sc
from nexo.api.deps import ApiError, Principal, current_user, get_users, must_change_password, question_quota
from nexo.config import Settings, get_settings
from nexo.rag import providers
from nexo.migrations import ensure_default_base
from nexo.rag.engine import Answer, BotProfile, get_engine, small_talk
from nexo.rag.providers import ProviderError
from nexo.security import hash_api_key, issue_token, new_api_key
from nexo.users import UserError, UserStore

log = logging.getLogger("nexo.api")
router = APIRouter(prefix="/api")


def _user_error(e: UserError) -> ApiError:
    status = {"INVALID_CREDENTIALS": 401, "LOCKED": 429, "USERNAME_TAKEN": 409, "NOT_FOUND": 404}.get(e.code, 400)
    return ApiError(status, e.code, e.message, {e.field: e.message} if e.field else None)


def user_out(user, settings: Settings) -> sc.UserOut:
    return sc.UserOut(**user.public(), must_change_password=must_change_password(user, get_users(), settings))


def _session(settings: Settings, user) -> sc.SessionOut:
    token, expires = issue_token(settings, user.username, user.role, user.session_version)
    return sc.SessionOut(token=token, expires_at=expires, user=user_out(user, settings))


def _require_admin(p: Principal, message: str) -> None:
    if not p.is_admin:
        raise ApiError(403, "FORBIDDEN", message)


def _require_ready(database: Session, action: str) -> None:
    ready = database.scalar(select(func.count()).select_from(db.DocumentRow).where(db.DocumentRow.status == "READY"))
    if not ready:
        raise ApiError(409, "NO_DOCUMENTS", f"Envie e aguarde a indexação de ao menos um PDF antes de {action}.")


@router.get("/health")
def health() -> dict:
    return {"status": "ok", "version": __version__}


@router.get("/health/ready")
def ready() -> Response:
    try:
        with db.session() as s:
            s.execute(select(1))
    except Exception as e:
        log.warning("Banco indisponível: %s", e)
        return Response(json.dumps({"status": "unavailable", "version": __version__, "database": False}),
                        status_code=503, media_type="application/json")
    return Response(json.dumps({"status": "ok", "version": __version__, "database": True}),
                    media_type="application/json")


@router.get("/auth/options")
def auth_options(settings: Settings = Depends(get_settings), users: UserStore = Depends(get_users)) -> dict:
    return {"registration": settings.allow_registration, "default_admin": users.default_admin_active()}


@router.post("/auth/login", response_model=sc.SessionOut)
def login(body: sc.LoginIn, settings: Settings = Depends(get_settings), users: UserStore = Depends(get_users)):
    username = body.username.strip().lower()[:32]
    try:
        user = users.authenticate(body.username, body.password)
    except UserError as e:
        audit.record("auth.login_failed", "user", username, e.code, actor=username or "anônimo")
        raise _user_error(e)
    audit.record("auth.login", "user", user.username, actor=user.username)
    return _session(settings, user)


@router.post("/auth/register", response_model=sc.SessionOut, status_code=201)
def register(body: sc.RegisterIn, settings: Settings = Depends(get_settings), users: UserStore = Depends(get_users)):
    if not settings.allow_registration:
        raise ApiError(403, "REGISTRATION_DISABLED", "O cadastro de novas contas está desativado.")
    try:
        user = users.register(body.name, body.username, body.password)
    except UserError as e:
        raise _user_error(e)
    audit.record("auth.register", "user", user.username, actor=user.username)
    return _session(settings, user)


@router.get("/auth/me", response_model=sc.UserOut)
def me(p: Principal = Depends(current_user), users: UserStore = Depends(get_users), settings: Settings = Depends(get_settings)):
    return user_out(users.get(p.username), settings)


@router.patch("/auth/me", response_model=sc.UserOut)
def update_me(body: sc.ProfilePatch, p: Principal = Depends(current_user), users: UserStore = Depends(get_users)):
    try:
        return sc.UserOut(**users.rename(p.username, body.name).public())
    except UserError as e:
        raise _user_error(e)


@router.put("/auth/password", response_model=sc.SessionOut)
def change_password(body: sc.PasswordIn, p: Principal = Depends(current_user), settings: Settings = Depends(get_settings),
                    users: UserStore = Depends(get_users)):
    try:
        user = users.change_password(p.username, body.current_password, body.new_password)
    except UserError as e:
        raise _user_error(e)
    audit.record("auth.password", "user", p.username, actor=p.username)
    return _session(settings, user)


@router.post("/auth/sessions/revoke", response_model=sc.SessionOut)
def revoke_sessions(p: Principal = Depends(current_user), settings: Settings = Depends(get_settings),
                    users: UserStore = Depends(get_users)):
    try:
        user = users.revoke_sessions(p.username)
    except UserError as e:
        raise _user_error(e)
    audit.record("auth.revoke", "user", p.username, actor=p.username)
    return _session(settings, user)


@router.put("/auth/tutorial", response_model=sc.UserOut)
def tutorial(body: sc.TutorialIn, p: Principal = Depends(current_user), users: UserStore = Depends(get_users)):
    try:
        return sc.UserOut(**users.set_tutorial(p.username, body.done).public())
    except UserError as e:
        raise _user_error(e)


@router.get("/formats")
def formats(settings: Settings = Depends(get_settings)) -> dict:
    return {"extensions": list(knowledge.FILE_EXTENSIONS), "max_upload_mb": settings.max_upload_mb}


@router.get("/system/status")
def status(p: Principal = Depends(current_user), settings: Settings = Depends(get_settings),
           database: Session = Depends(db.get_db), users: UserStore = Depends(get_users)) -> dict:
    counts = dict(database.execute(select(db.DocumentRow.status, func.count()).group_by(db.DocumentRow.status)).all())
    chunks = database.scalar(select(func.coalesce(func.sum(db.DocumentRow.chunks), 0))) or 0
    keys = database.scalar(select(func.count()).select_from(db.ApiKeyRow).where(db.ApiKeyRow.owner == p.username))
    hooks = database.scalar(select(func.count()).select_from(db.WebhookRow)) if p.is_admin else None
    signature = providers.index_signature(settings)
    outdated = database.scalar(select(func.count()).select_from(db.DocumentRow)
                               .where(db.DocumentRow.status == "READY", db.DocumentRow.index_signature.is_not(None),
                                      db.DocumentRow.index_signature != signature)) or 0
    return {
        "version": __version__,
        "providers": providers.describe(settings),
        "documents": {"total": sum(counts.values()), "by_status": counts, "chunks": int(chunks), "outdated": int(outdated)},
        "users": len(users.all()) if p.is_admin else None,
        "registration": settings.allow_registration,
        "database": "SQLite" if settings.sqlalchemy_url.startswith("sqlite") else settings.sqlalchemy_url.split(":")[0],
        "integrations": {"api_keys": int(keys or 0), "webhooks": int(hooks or 0) if p.is_admin else None},
        "agents": {
            "bases": int(database.scalar(select(func.count()).select_from(db.KnowledgeBaseRow)) or 0),
            "bots": int(database.scalar(select(func.count()).select_from(db.BotRow)) or 0),
            "channels": int(database.scalar(select(func.count()).select_from(db.WhatsAppChannelRow)) or 0),
        },
        "operation": {"rate_limit": settings.rate_limit, "retention_days": settings.retention_days,
                      "overrides": sorted(runtime.overrides(settings)), "cors": settings.cors_list,
                      "log_format": settings.log_format, "token_hours": settings.token_hours,
                      "max_upload_mb": settings.max_upload_mb},
    }


def _doc_out(row: db.DocumentRow, p: Principal) -> sc.DocumentOut:
    out = sc.DocumentOut.model_validate(row, from_attributes=True)
    out.can_delete = p.is_admin or row.uploaded_by == p.username
    signature = providers.index_signature(get_settings())
    out.outdated = bool(row.status == "READY" and row.index_signature and row.index_signature != signature)
    return out


def _clean_filename(name: str) -> str:
    base = Path(name or "documento.pdf").name
    base = re.sub(r"[^\w.\- ()]+", "_", base, flags=re.UNICODE).strip() or "documento.pdf"
    return base[:255]


def default_base_id(database: Session) -> str:
    found = database.scalar(select(db.KnowledgeBaseRow.id).where(db.KnowledgeBaseRow.is_default.is_(True))
                            .order_by(db.KnowledgeBaseRow.created_at))
    return found or ensure_default_base(db.engine())


def get_base(database: Session, base_id: str) -> db.KnowledgeBaseRow:
    row = database.get(db.KnowledgeBaseRow, base_id)
    if row is None:
        raise ApiError(404, "NOT_FOUND", "Base de conhecimento não encontrada.")
    return row


def file_on_disk(row: db.DocumentRow) -> Path:
    return jobs.file_path(row.id, row.extension) if row.kind == "file" else jobs.pdf_path(row.id)


async def store_files(database: Session, files: list[UploadFile], base_id: str, p: Principal,
                      settings: Settings) -> list[db.DocumentRow]:
    if not files:
        raise ApiError(400, "NO_FILES", "Escolha ao menos um arquivo.")
    limit = settings.max_upload_mb * 1024 * 1024
    created: list[db.DocumentRow] = []
    written: list[Path] = []
    seen: set[str] = set()
    for f in files:
        name = _clean_filename(f.filename or "")
        extension = knowledge.extension_of(name)
        if extension not in knowledge.FILE_EXTENSIONS:
            accepted = ", ".join(f".{e}" for e in knowledge.FILE_EXTENSIONS)
            raise ApiError(415, "UNSUPPORTED", f"{name} não é de um formato aceito ({accepted}).")
        data = await f.read(limit + 1)
        if len(data) > limit:
            raise ApiError(413, "FILE_TOO_LARGE", f"{name} passa do limite de {settings.max_upload_mb} MB.")
        if not knowledge.looks_valid(data, extension):
            label = "um PDF válido" if extension == "pdf" else f"um arquivo .{extension} válido"
            raise ApiError(415, "NOT_A_PDF" if extension == "pdf" else "INVALID_FILE", f"{name} não é {label}.")
        digest = hashlib.sha256(data).hexdigest()
        existing = database.scalar(select(db.DocumentRow).where(db.DocumentRow.sha256 == digest,
                                                                db.DocumentRow.base_id == base_id))
        if existing is not None or digest in seen:
            title = existing.title if existing is not None else name
            raise ApiError(409, "DUPLICATE", f"{name} já está nesta base como \"{title}\".")
        seen.add(digest)
        kind = knowledge.kind_of(extension)
        row = db.DocumentRow(title=Path(name).stem[:200], filename=name, sha256=digest, size_bytes=len(data),
                             uploaded_by=p.username, status="PENDING", base_id=base_id, kind=kind, extension=extension)
        database.add(row)
        database.flush()
        path = file_on_disk(row)
        path.write_bytes(data)
        written.append(path)
        try:
            if kind == "pdf":
                meta = PdfReader(str(path)).metadata
                if meta and meta.title and meta.title.strip():
                    row.title = meta.title.strip()[:200]
            elif extension in ("docx", "md", "html", "htm", "epub", "pptx", "odt"):
                found = knowledge.read_file(path, extension).title
                if found:
                    row.title = found
        except Exception:
            pass
        created.append(row)
    try:
        database.commit()
    except Exception:
        database.rollback()
        for path in written:
            path.unlink(missing_ok=True)
        raise
    for row in created:
        jobs.enqueue(row.id)
    return created


@router.get("/documents", response_model=list[sc.DocumentOut])
def list_documents(p: Principal = Depends(current_user), database: Session = Depends(db.get_db)):
    rows = database.scalars(select(db.DocumentRow).order_by(db.DocumentRow.created_at.desc())).all()
    return [_doc_out(r, p) for r in rows]


@router.post("/documents", response_model=list[sc.DocumentOut], status_code=201)
async def upload(files: list[UploadFile] = File(...), base_id: str | None = Form(None),
                 p: Principal = Depends(current_user), settings: Settings = Depends(get_settings),
                 database: Session = Depends(db.get_db)):
    target = get_base(database, base_id).id if base_id else default_base_id(database)
    created = await store_files(database, files, target, p, settings)
    audit.record("document.upload", "base", target, {"files": [r.filename for r in created]}, actor=p.username)
    return [_doc_out(r, p) for r in created]


def _document(database: Session, document_id: str) -> db.DocumentRow:
    row = database.get(db.DocumentRow, document_id)
    if row is None:
        raise ApiError(404, "NOT_FOUND", "Documento não encontrado.")
    return row


@router.get("/documents/{document_id}", response_model=sc.DocumentOut)
def get_document(document_id: str, p: Principal = Depends(current_user), database: Session = Depends(db.get_db)):
    return _doc_out(_document(database, document_id), p)


@router.patch("/documents/{document_id}", response_model=sc.DocumentOut)
def rename_document(document_id: str, body: sc.DocumentPatch, p: Principal = Depends(current_user),
                    database: Session = Depends(db.get_db)):
    row = _document(database, document_id)
    if not (p.is_admin or row.uploaded_by == p.username):
        raise ApiError(403, "FORBIDDEN", "Só quem enviou o documento ou um administrador pode alterá-lo.")
    if body.base_id and body.base_id != row.base_id:
        target = get_base(database, body.base_id)
        clash = database.scalar(select(db.DocumentRow).where(db.DocumentRow.base_id == target.id,
                                                             db.DocumentRow.sha256 == row.sha256))
        if clash is not None:
            raise ApiError(409, "DUPLICATE", f"A base \"{target.name}\" já tem esse conteúdo como \"{clash.title}\".")
        row.base_id = target.id
        row.updated_at = db.utcnow()
        database.commit()
        audit.record("document.update", "document", row.id, {"base_id": target.id}, actor=p.username)
    if body.title is not None:
        title = " ".join(body.title.split())[:200]
        if title and title != row.title:
            row.title = title
            row.updated_at = db.utcnow()
            database.commit()
            audit.record("document.update", "document", row.id, {"title": title}, actor=p.username)
            if row.status == "READY":
                row.status = "PENDING"
                database.commit()
                jobs.enqueue(row.id)
    return _doc_out(row, p)


@router.get("/documents/{document_id}/file")
def document_file(document_id: str, p: Principal = Depends(current_user), database: Session = Depends(db.get_db)):
    row = _document(database, document_id)
    if row.kind == "note":
        return Response(row.content or "", media_type="text/plain; charset=utf-8")
    path = file_on_disk(row)
    if not path.exists():
        raise ApiError(404, "FILE_MISSING", "O arquivo original não está mais na pasta de uploads.")
    media = {"pdf": "application/pdf", "txt": "text/plain; charset=utf-8", "md": "text/markdown; charset=utf-8",
             "csv": "text/csv; charset=utf-8", "json": "application/json",
             "docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
             "epub": "application/epub+zip",
             "pptx": "application/vnd.openxmlformats-officedocument.presentationml.presentation",
             "xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
             "odt": "application/vnd.oasis.opendocument.text"}.get(row.extension, "application/octet-stream")
    inline = row.extension in ("pdf", "txt", "md", "csv", "json")
    return FileResponse(path, media_type=media, filename=row.filename,
                        content_disposition_type="inline" if inline else "attachment")


@router.post("/documents/{document_id}/reindex", response_model=sc.DocumentOut)
def reindex(document_id: str, p: Principal = Depends(current_user), database: Session = Depends(db.get_db)):
    row = _document(database, document_id)
    if not (p.is_admin or row.uploaded_by == p.username):
        raise ApiError(403, "FORBIDDEN", "Só quem enviou o documento ou um administrador pode reindexá-lo.")
    if row.kind != "note" and not file_on_disk(row).exists():
        raise ApiError(404, "FILE_MISSING", "O arquivo original não está mais na pasta de uploads.")
    row.status = "PENDING"
    row.error = None
    database.commit()
    jobs.enqueue(row.id)
    return _doc_out(row, p)


@router.delete("/documents/{document_id}", status_code=204)
def delete_document(document_id: str, p: Principal = Depends(current_user), settings: Settings = Depends(get_settings),
                    database: Session = Depends(db.get_db)):
    row = _document(database, document_id)
    if not (p.is_admin or row.uploaded_by == p.username):
        raise ApiError(403, "FORBIDDEN", "Só quem enviou o documento ou um administrador pode excluí-lo.")
    try:
        get_engine(settings).delete(row.id)
    except ProviderError as e:
        raise ApiError(503, "PROVIDER", str(e))
    path = file_on_disk(row) if row.kind != "note" else None
    info = {"title": row.title, "base_id": row.base_id}
    database.delete(row)
    database.commit()
    if path is not None:
        path.unlink(missing_ok=True)
    audit.record("document.delete", "document", document_id, info, actor=p.username)
    return Response(status_code=204)


@router.post("/documents/bulk", response_model=sc.BulkOut)
def bulk_documents(body: sc.BulkIn, p: Principal = Depends(current_user), settings: Settings = Depends(get_settings),
                   database: Session = Depends(db.get_db)):
    ids = list(dict.fromkeys(body.ids))
    target = None
    if body.action == "move":
        if not body.base_id:
            message = "Escolha a base de destino."
            raise ApiError(400, "NO_BASE", message, {"base_id": message})
        target = get_base(database, body.base_id)
    rows = {r.id: r for r in database.scalars(select(db.DocumentRow).where(db.DocumentRow.id.in_(ids))).all()}
    done: list[str] = []
    skipped: dict[str, str] = {}
    paths: list[Path] = []
    queue: list[str] = []
    for document_id in ids:
        row = rows.get(document_id)
        if row is None:
            skipped[document_id] = "Documento não encontrado."
            continue
        if not (p.is_admin or row.uploaded_by == p.username):
            skipped[document_id] = "Sem permissão para alterar este documento."
            continue
        if body.action == "reindex":
            if row.kind != "note" and not file_on_disk(row).exists():
                skipped[document_id] = "O arquivo original não está mais na pasta de uploads."
                continue
            row.status = "PENDING"
            row.error = None
            queue.append(row.id)
        elif body.action == "move":
            if row.base_id == target.id:
                done.append(row.id)
                continue
            clash = database.scalar(select(db.DocumentRow).where(db.DocumentRow.base_id == target.id,
                                                                 db.DocumentRow.sha256 == row.sha256))
            if clash is not None:
                skipped[document_id] = f"A base \"{target.name}\" já tem esse conteúdo como \"{clash.title}\"."
                continue
            row.base_id = target.id
            row.updated_at = db.utcnow()
        else:
            try:
                get_engine(settings).delete(row.id)
            except ProviderError as e:
                skipped[document_id] = str(e)
                continue
            if row.kind != "note":
                paths.append(file_on_disk(row))
            database.delete(row)
        done.append(document_id)
    database.commit()
    for path in paths:
        path.unlink(missing_ok=True)
    for document_id in queue:
        jobs.enqueue(document_id)
    if done:
        audit.record("document.bulk", "document", None, {"action": body.action, "ids": done, "base_id": body.base_id},
                     actor=p.username)
    return sc.BulkOut(done=done, skipped=skipped)


def source_kinds(database: Session, sources) -> dict[str, str]:
    ids = {s.document_id for s in sources if s.document_id}
    if not ids:
        return {}
    return dict(database.execute(select(db.DocumentRow.id, db.DocumentRow.kind).where(db.DocumentRow.id.in_(ids))).all())


def _source_out(s, kinds: dict[str, str] | None = None) -> sc.SourceOut:
    if isinstance(s, db.SourceRow):
        kind = s.document.kind if s.document is not None else "pdf"
    else:
        kind = (kinds or {}).get(s.document_id, "pdf")
    return sc.SourceOut(rank=s.rank, document_id=s.document_id or None, document_title=s.document_title, page=s.page,
                        similarity=s.similarity, rerank_score=s.rerank_score, excerpt=s.excerpt, kind=kind)


def source_out(s, kinds: dict[str, str] | None = None) -> sc.SourceOut:
    return _source_out(s, kinds)


def _message_out(m: db.MessageRow, username: str) -> sc.MessageOut:
    mine = next((f for f in m.feedback if f.owner == username), None)
    return sc.MessageOut(
        id=m.id, role=m.role, content=m.content, answered=m.answered, grounded=m.grounded, model=m.model,
        latency_ms=m.latency_ms, created_at=m.created_at, my_rating=mine.rating if mine else None,
        my_comment=mine.comment if mine else None,
        sources=[_source_out(s) for s in m.sources])


def _summary(c: db.ConversationRow) -> sc.ConversationSummary:
    return sc.ConversationSummary(id=c.id, title=c.title, created_at=c.created_at, updated_at=c.updated_at,
                                  document_ids=[d.id for d in c.documents], messages=len(c.messages), bot_id=c.bot_id,
                                  pinned=bool(c.pinned))


def _conversation(database: Session, conversation_id: str, p: Principal) -> db.ConversationRow:
    c = database.get(db.ConversationRow, conversation_id)
    if c is None or c.owner != p.username:
        raise ApiError(404, "NOT_FOUND", "Conversa não encontrada.")
    return c


def _documents(database: Session, ids: list[str]) -> list[db.DocumentRow]:
    if not ids:
        return []
    rows = database.scalars(select(db.DocumentRow).where(db.DocumentRow.id.in_(set(ids)))).all()
    if len(rows) != len(set(ids)):
        raise ApiError(400, "UNKNOWN_DOCUMENT", "Um dos documentos escolhidos não existe mais.")
    return list(rows)


@router.get("/conversations", response_model=list[sc.ConversationSummary])
def list_conversations(only: Literal["general", "bots"] | None = Query(None), bot_id: str | None = Query(None),
                       q: str = Query("", max_length=200), p: Principal = Depends(current_user),
                       database: Session = Depends(db.get_db)):
    query = select(db.ConversationRow).where(db.ConversationRow.owner == p.username)
    term = " ".join(q.split())
    if term:
        escaped = term.lower().replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
        pattern = f"%{escaped}%"
        matching = select(db.MessageRow.conversation_id).where(
            func.lower(db.MessageRow.content).like(pattern, escape="\\"))
        query = query.where(func.lower(db.ConversationRow.title).like(pattern, escape="\\")
                            | db.ConversationRow.id.in_(matching))
    if bot_id:
        query = query.where(db.ConversationRow.bot_id == bot_id)
    elif only == "general":
        query = query.where(db.ConversationRow.bot_id.is_(None))
    elif only == "bots":
        query = query.where(db.ConversationRow.bot_id.is_not(None))
    rows = database.scalars(query.order_by(db.ConversationRow.pinned.desc(), db.ConversationRow.updated_at.desc())).all()
    return [_summary(c) for c in rows]


@router.post("/conversations", response_model=sc.ConversationOut, status_code=201)
def create_conversation(body: sc.ConversationIn, p: Principal = Depends(current_user),
                        database: Session = Depends(db.get_db)):
    c = db.ConversationRow(owner=p.username, title=(body.title or "Nova conversa").strip()[:160] or "Nova conversa")
    if body.bot_id:
        if database.get(db.BotRow, body.bot_id) is None:
            raise ApiError(404, "NOT_FOUND", "Agente não encontrado.")
        c.bot_id = body.bot_id
    c.documents = _documents(database, body.document_ids)
    database.add(c)
    database.commit()
    return sc.ConversationOut(**_summary(c).model_dump(), items=[])


@router.get("/conversations/{conversation_id}", response_model=sc.ConversationOut)
def get_conversation(conversation_id: str, p: Principal = Depends(current_user),
                     database: Session = Depends(db.get_db)):
    c = _conversation(database, conversation_id, p)
    return sc.ConversationOut(**_summary(c).model_dump(), items=[_message_out(m, p.username) for m in c.messages])


@router.patch("/conversations/{conversation_id}", response_model=sc.ConversationSummary)
def update_conversation(conversation_id: str, body: sc.ConversationPatch, p: Principal = Depends(current_user),
                        database: Session = Depends(db.get_db)):
    c = _conversation(database, conversation_id, p)
    if body.title is not None:
        c.title = " ".join(body.title.split())[:160]
    if body.document_ids is not None:
        c.documents = _documents(database, body.document_ids)
    if body.pinned is not None:
        c.pinned = body.pinned
    if body.title is not None or body.document_ids is not None:
        c.updated_at = db.utcnow()
    database.commit()
    return _summary(c)


@router.delete("/conversations/{conversation_id}", status_code=204)
def delete_conversation(conversation_id: str, p: Principal = Depends(current_user),
                        database: Session = Depends(db.get_db)):
    database.delete(_conversation(database, conversation_id, p))
    database.commit()
    return Response(status_code=204)


def _slug(text: str) -> str:
    base = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii").lower()
    return re.sub(r"[^a-z0-9]+", "-", base).strip("-")[:60].strip("-") or "conversa"


def _when(value: datetime) -> str:
    return value.strftime("%d/%m/%Y %H:%M") + " (UTC)"


def _markdown(c: db.ConversationRow, exported: datetime) -> str:
    scope = ", ".join(d.title for d in c.documents) or "Todos os documentos"
    lines = [f"# {c.title}", "", f"- Data: {_when(c.created_at)}", f"- Escopo: {scope}",
             f"- Exportada em: {_when(exported)}", ""]
    for m in c.messages:
        if m.role == "user":
            lines += [f"## {' '.join(m.content.split())}", ""]
            continue
        lines += [m.content.strip(), ""]
        if m.sources:
            lines += ["**Fontes**", ""]
            lines += [f"- [{s.rank}] {s.document_title}, página {s.page}" for s in m.sources]
            lines.append("")
    return "\n".join(lines).rstrip() + "\n"


@router.get("/conversations/{conversation_id}/export")
def export_conversation(conversation_id: str, fmt: Literal["markdown", "json"] = Query("markdown", alias="format"),
                        p: Principal = Depends(current_user), database: Session = Depends(db.get_db)):
    c = _conversation(database, conversation_id, p)
    name = f"nexo-{_slug(c.title)}"
    exported = db.utcnow()
    if fmt == "json":
        out = sc.ConversationExport(**_summary(c).model_dump(), items=[_message_out(m, p.username) for m in c.messages],
                                    exported_at=exported)
        return Response(out.model_dump_json(indent=2), media_type="application/json",
                        headers={"Content-Disposition": f'attachment; filename="{name}.json"'})
    return Response(_markdown(c, exported), media_type="text/markdown; charset=utf-8",
                    headers={"Content-Disposition": f'attachment; filename="{name}.md"'})


def bot_profile(bot: db.BotRow) -> BotProfile:
    suggestions = tuple(line.strip() for line in (bot.suggestions or "").split("\n") if line.strip())
    return BotProfile(name=bot.name, instructions=bot.instructions, greeting=bot.greeting, fallback=bot.fallback,
                      topic=bot.base.name if bot.base is not None else None, suggestions=suggestions)


def base_scope(database: Session, base_id: str) -> list[str]:
    return list(database.scalars(select(db.DocumentRow.id).where(db.DocumentRow.base_id == base_id,
                                                                  db.DocumentRow.status == "READY")))


def bot_scope(database: Session, bot: db.BotRow, question: str) -> list[str]:
    scope = base_scope(database, bot.base_id)
    if not scope and not small_talk(question, bot.name):
        name = bot.base.name if bot.base is not None else "do agente"
        raise ApiError(409, "NO_DOCUMENTS", f"A base \"{name}\" ainda não tem conteúdo pronto. Adicione arquivos ou "
                                             "textos e aguarde a indexação.")
    return scope or ["__vazio__"]


def run_bot(database: Session, settings: Settings, bot: db.BotRow, question: str,
            history: list[tuple[str, str]], cache: bool = True) -> Answer:
    return _run(settings, question, history, bot_scope(database, bot, question), bot_profile(bot), cache)


def _run(settings: Settings, question: str, history: list[tuple[str, str]], scope: list[str],
         bot: BotProfile | None = None, cache: bool = True) -> Answer:
    try:
        return get_engine(settings).ask(question, history, scope or None, bot, cache)
    except ProviderError as e:
        raise ApiError(503, "PROVIDER", str(e))
    except Exception as e:
        log.exception("Falha ao responder")
        raise ApiError(502, "LLM_FAILURE", f"O modelo não respondeu: {e}")


def _source_rows(result: Answer) -> list[db.SourceRow]:
    return [db.SourceRow(document_id=s.document_id or None, document_title=s.document_title, chunk_id=s.chunk_id,
                         page=s.page, rank=s.rank, similarity=s.similarity, rerank_score=s.rerank_score,
                         excerpt=s.excerpt) for s in result.sources]


def _store_exchange(database: Session, c: db.ConversationRow, question: str,
                    result: Answer) -> tuple[db.MessageRow, db.MessageRow]:
    user_msg = db.MessageRow(conversation_id=c.id, role="user", content=question)
    database.add(user_msg)
    database.flush()
    answer = db.MessageRow(conversation_id=c.id, role="assistant", content=result.text, answered=result.answered,
                           grounded=result.grounded, model=result.model, latency_ms=result.latency_ms,
                           created_at=db.utcnow())
    answer.sources = _source_rows(result)
    database.add(answer)
    if c.title == "Nova conversa":
        c.title = (question[:77] + "…") if len(question) > 80 else question
    c.updated_at = db.utcnow()
    database.commit()
    database.refresh(c)
    return user_msg, answer


def _notify_unanswered(result: Answer, question: str, conversation_id: str | None, p: Principal) -> None:
    if not result.answered:
        webhooks.emit("question.unanswered",
                      {"question": question, "conversation_id": conversation_id, "username": p.username})


@router.post("/conversations/{conversation_id}/messages", response_model=sc.ExchangeOut)
def ask(conversation_id: str, body: sc.QuestionIn, p: Principal = Depends(question_quota),
        settings: Settings = Depends(get_settings), database: Session = Depends(db.get_db)):
    c = _conversation(database, conversation_id, p)
    question = body.content.strip()
    if not question:
        raise ApiError(400, "EMPTY", "Escreva uma pergunta.", {"content": "Escreva uma pergunta."})
    history = [(m.role, m.content) for m in c.messages]
    bot = database.get(db.BotRow, c.bot_id) if c.bot_id else None
    if bot is not None:
        result = run_bot(database, settings, bot, question, history)
    else:
        _require_ready(database, "perguntar")
        result = _run(settings, question, history, [d.id for d in c.documents])
    user_msg, answer = _store_exchange(database, c, question, result)
    _notify_unanswered(result, question, c.id, p)
    return sc.ExchangeOut(question=_message_out(user_msg, p.username), answer=_message_out(answer, p.username),
                          conversation=_summary(c))


def _sse(event: str, data: dict) -> str:
    return f"event: {event}\ndata: {json.dumps(data, ensure_ascii=False, default=str)}\n\n"


def _stream_answer(settings: Settings, conversation_id: str, p: Principal, question: str,
                   history: list[tuple[str, str]], scope: list[str], profile: BotProfile | None):
    yield _sse("status", {"stage": "searching"})
    result: Answer | None = None
    writing = False
    try:
        for item in get_engine(settings).ask_stream(question, history, scope or None, profile):
            if isinstance(item, Answer):
                result = item
                continue
            if not writing:
                writing = True
                yield _sse("status", {"stage": "writing"})
            yield _sse("delta", {"text": item})
    except ProviderError as e:
        yield _sse("error", {"code": "PROVIDER", "message": str(e)})
        return
    except Exception as e:
        log.exception("Falha ao responder")
        yield _sse("error", {"code": "LLM_FAILURE", "message": f"O modelo não respondeu: {e}"})
        return
    if result is None:
        yield _sse("error", {"code": "LLM_FAILURE", "message": "O modelo encerrou sem responder."})
        return
    with db.session() as s:
        c = s.get(db.ConversationRow, conversation_id)
        if c is None or c.owner != p.username:
            yield _sse("error", {"code": "NOT_FOUND", "message": "Conversa não encontrada."})
            return
        user_msg, answer = _store_exchange(s, c, question, result)
        payload = sc.ExchangeOut(question=_message_out(user_msg, p.username), answer=_message_out(answer, p.username),
                                 conversation=_summary(c)).model_dump(mode="json")
    _notify_unanswered(result, question, conversation_id, p)
    yield _sse("done", payload)


@router.post("/conversations/{conversation_id}/messages/stream")
def ask_stream(conversation_id: str, body: sc.QuestionIn, p: Principal = Depends(question_quota),
               settings: Settings = Depends(get_settings), database: Session = Depends(db.get_db)):
    c = _conversation(database, conversation_id, p)
    question = body.content.strip()
    if not question:
        raise ApiError(400, "EMPTY", "Escreva uma pergunta.", {"content": "Escreva uma pergunta."})
    history = [(m.role, m.content) for m in c.messages]
    bot = database.get(db.BotRow, c.bot_id) if c.bot_id else None
    if bot is not None:
        scope, profile = bot_scope(database, bot, question), bot_profile(bot)
    else:
        _require_ready(database, "perguntar")
        scope, profile = [d.id for d in c.documents], None
    return StreamingResponse(_stream_answer(settings, c.id, p, question, history, scope, profile),
                             media_type="text/event-stream",
                             headers={"Cache-Control": "no-store", "X-Accel-Buffering": "no"})


@router.post("/engine/warmup", response_model=sc.WarmupOut, status_code=202)
def warmup(p: Principal = Depends(current_user), settings: Settings = Depends(get_settings)):
    return sc.WarmupOut(started=get_engine(settings).warm())


@router.post("/messages/{message_id}/regenerate", response_model=sc.MessageOut)
def regenerate(message_id: str, p: Principal = Depends(question_quota), settings: Settings = Depends(get_settings),
               database: Session = Depends(db.get_db)):
    m = database.get(db.MessageRow, message_id)
    if m is None or m.role != "assistant" or m.conversation.owner != p.username:
        raise ApiError(404, "NOT_FOUND", "Resposta não encontrada.")
    c = m.conversation
    items = c.messages
    index = next((i for i, x in enumerate(items) if x.id == m.id), len(items))
    asked = next((i for i in range(index - 1, -1, -1) if items[i].role == "user"), None)
    if asked is None:
        raise ApiError(400, "NO_QUESTION", "Não há pergunta para refazer esta resposta.")
    question = items[asked].content
    history = [(x.role, x.content) for x in items[:asked]]
    bot = database.get(db.BotRow, c.bot_id) if c.bot_id else None
    if bot is not None:
        result = run_bot(database, settings, bot, question, history, cache=False)
    else:
        _require_ready(database, "perguntar")
        result = _run(settings, question, history, [d.id for d in c.documents], cache=False)
    m.content = result.text
    m.answered = result.answered
    m.grounded = result.grounded
    m.model = result.model
    m.latency_ms = result.latency_ms
    m.sources = _source_rows(result)
    m.feedback = []
    c.updated_at = db.utcnow()
    database.commit()
    database.refresh(m)
    _notify_unanswered(result, question, c.id, p)
    return _message_out(m, p.username)


@router.post("/ask", response_model=sc.AskOut)
def ask_direct(body: sc.AskIn, p: Principal = Depends(question_quota), settings: Settings = Depends(get_settings),
               database: Session = Depends(db.get_db)):
    c = _conversation(database, body.conversation_id, p) if body.conversation_id else None
    question = body.question.strip()
    if not question:
        raise ApiError(400, "EMPTY", "Escreva uma pergunta.", {"question": "Escreva uma pergunta."})
    history = [(m.role, m.content) for m in c.messages] if c else []
    bot_id = body.bot_id or (c.bot_id if c else None)
    bot = database.get(db.BotRow, bot_id) if bot_id else None
    if bot_id and bot is None:
        raise ApiError(404, "NOT_FOUND", "Agente não encontrado.")
    if bot is not None:
        result = run_bot(database, settings, bot, question, history)
    else:
        _require_ready(database, "perguntar")
        if body.document_ids:
            scope = [d.id for d in _documents(database, body.document_ids)]
        else:
            scope = [d.id for d in c.documents] if c else []
        result = _run(settings, question, history, scope)
    if c is None:
        kinds = source_kinds(database, result.sources)
        sources = [_source_out(s, kinds) for s in result.sources]
    else:
        _, answer = _store_exchange(database, c, question, result)
        sources = [_source_out(s) for s in answer.sources]
    _notify_unanswered(result, question, c.id if c else None, p)
    return sc.AskOut(answer=result.text, answered=result.answered, grounded=result.grounded, model=result.model,
                     latency_ms=result.latency_ms, conversation_id=c.id if c else None, sources=sources)


@router.post("/search", response_model=sc.SearchOut)
def search(body: sc.SearchIn, p: Principal = Depends(question_quota), settings: Settings = Depends(get_settings),
           database: Session = Depends(db.get_db)):
    query = body.query.strip()
    if not query:
        raise ApiError(400, "EMPTY", "Escreva o que buscar.", {"query": "Escreva o que buscar."})
    _require_ready(database, "buscar")
    scope = [d.id for d in _documents(database, body.document_ids)]
    if body.base_id:
        base = get_base(database, body.base_id)
        in_base = base_scope(database, base.id)
        if not in_base:
            raise ApiError(409, "NO_DOCUMENTS", f"A base \"{base.name}\" ainda não tem conteúdo pronto.")
        scope = [i for i in scope if i in in_base] if scope else in_base
        if not scope:
            return sc.SearchOut(query=query, took_ms=0, results=[])
    started = time.perf_counter()
    try:
        found = get_engine(settings).search(query, scope or None, rerank=body.rerank, limit=body.limit)
    except ProviderError as e:
        raise ApiError(503, "PROVIDER", str(e))
    except Exception as e:
        log.exception("Falha na busca")
        raise ApiError(502, "SEARCH_FAILURE", f"A busca falhou: {e}")
    took = int((time.perf_counter() - started) * 1000)
    kinds = source_kinds(database, found)
    return sc.SearchOut(query=query, took_ms=took, results=[_source_out(s, kinds) for s in found])


def _question_for(m: db.MessageRow) -> str:
    items = m.conversation.messages
    index = next((i for i, x in enumerate(items) if x.id == m.id), len(items))
    return next((x.content for x in reversed(items[:index]) if x.role == "user"), "")


@router.post("/messages/{message_id}/feedback", response_model=sc.MessageOut)
def feedback(message_id: str, body: sc.FeedbackIn, p: Principal = Depends(current_user),
             database: Session = Depends(db.get_db)):
    m = database.get(db.MessageRow, message_id)
    if m is None or m.role != "assistant" or m.conversation.owner != p.username:
        raise ApiError(404, "NOT_FOUND", "Resposta não encontrada.")
    current = next((f for f in m.feedback if f.owner == p.username), None)
    previous = current.rating if current is not None else None
    if body.rating == 0:
        if current is not None:
            database.delete(current)
    elif current is None:
        m.feedback.append(db.FeedbackRow(owner=p.username, rating=body.rating, comment=body.comment))
    else:
        current.rating = body.rating
        current.comment = body.comment
    database.commit()
    database.refresh(m)
    if body.rating == -1 and previous != -1:
        webhooks.emit("feedback.negative", {"message_id": m.id, "question": _question_for(m), "answer": m.content,
                                            "comment": body.comment, "username": p.username})
    return _message_out(m, p.username)


def _pairs(rows: list[db.MessageRow]) -> list[tuple[db.MessageRow, db.MessageRow | None]]:
    by_conversation: dict[str, list[db.MessageRow]] = defaultdict(list)
    for m in rows:
        by_conversation[m.conversation_id].append(m)
    pairs: list[tuple[db.MessageRow, db.MessageRow | None]] = []
    for items in by_conversation.values():
        items.sort(key=lambda m: (m.created_at, m.role != "user"))
        pending: db.MessageRow | None = None
        for m in items:
            if m.role == "user":
                if pending is not None:
                    pairs.append((pending, None))
                pending = m
            elif pending is not None:
                pairs.append((pending, m))
                pending = None
        if pending is not None:
            pairs.append((pending, None))
    return pairs


def _metric_pairs(database: Session, days: int, p: Principal, bot_id: str | None):
    first = db.utcnow().date() - timedelta(days=days - 1)
    query = (select(db.MessageRow).join(db.ConversationRow, db.MessageRow.conversation_id == db.ConversationRow.id)
             .where(db.MessageRow.created_at >= datetime.combine(first, datetime.min.time())))
    if not p.is_admin:
        query = query.where(db.ConversationRow.owner == p.username)
    pairs = _pairs(list(database.scalars(query).all()))
    ids = {q.conversation_id for q, _ in pairs}
    owners: dict[str, tuple[str | None, str]] = {}
    if ids:
        owners = {cid: (bid, owner) for cid, bid, owner in database.execute(
            select(db.ConversationRow.id, db.ConversationRow.bot_id, db.ConversationRow.owner)
            .where(db.ConversationRow.id.in_(ids))).all()}
    if bot_id == "geral":
        chosen = [qa for qa in pairs if owners.get(qa[0].conversation_id, (None, ""))[0] is None]
    elif bot_id:
        chosen = [qa for qa in pairs if owners.get(qa[0].conversation_id, (None, ""))[0] == bot_id]
    else:
        chosen = pairs
    return first, pairs, chosen, owners


def _bot_stats(database: Session, pairs, owners) -> list[sc.BotStat]:
    groups: dict[str | None, list] = defaultdict(list)
    for q, a in pairs:
        groups[owners.get(q.conversation_id, (None, ""))[0]].append((q, a))
    bots = {b.id: b for b in database.scalars(select(db.BotRow).where(db.BotRow.id.in_([k for k in groups if k]))).all()} \
        if any(groups) else {}
    out: list[sc.BotStat] = []
    for key, items in groups.items():
        answers = [a for _, a in items if a is not None]
        answered = sum(1 for a in answers if a.answered)
        latencies = [a.latency_ms for a in answers if a.latency_ms is not None]
        negative = sum(1 for a in answers if any(f.rating < 0 for f in a.feedback))
        bot = bots.get(key) if key else None
        out.append(sc.BotStat(bot_id=key, name=bot.name if bot else ("Conversas gerais" if key is None else "Agente excluído"),
                              color=bot.color if bot else None, questions=len(items), answered=answered,
                              answer_rate=round(answered / len(items), 4) if items else None, negative=negative,
                              avg_latency_ms=round(sum(latencies) / len(latencies)) if latencies else None))
    out.sort(key=lambda b: (-b.questions, b.name.lower()))
    return out


@router.get("/metrics", response_model=sc.MetricsOut)
def metrics(days: int = Query(30, ge=1, le=365), bot_id: str | None = Query(None, max_length=32),
            p: Principal = Depends(current_user), database: Session = Depends(db.get_db)):
    first, everything, pairs, owners = _metric_pairs(database, days, p, bot_id)
    answers = [a for _, a in pairs if a is not None]
    answered = sum(1 for a in answers if a.answered)
    missed = [(q, a) for q, a in pairs if a is not None and a.answered is False]
    latencies = sorted(a.latency_ms for a in answers if a.latency_ms is not None)
    votes = [f.rating for a in answers for f in a.feedback]

    per_day = Counter(q.created_at.date() for q, _ in pairs)
    missed_per_day = Counter(q.created_at.date() for q, _ in missed)
    daily = [sc.DailyCount(date=d.isoformat(), questions=per_day[d], unanswered=missed_per_day[d])
             for d in (first + timedelta(days=i) for i in range(days))]

    citations: Counter[str] = Counter()
    origin: dict[str, tuple[str | None, str]] = {}
    for a in answers:
        for s in a.sources:
            key = s.document_id or f"titulo:{s.document_title}"
            citations[key] += 1
            origin.setdefault(key, (s.document_id, s.document_title))
    top = sorted(citations.items(), key=lambda kv: (-kv[1], origin[kv[0]][1].lower()))[:6]
    ids = [origin[k][0] for k, _ in top if origin[k][0]]
    titles = dict(database.execute(select(db.DocumentRow.id, db.DocumentRow.title)
                                   .where(db.DocumentRow.id.in_(ids))).all()) if ids else {}
    top_documents = [sc.DocumentCitations(document_id=origin[k][0], title=titles.get(origin[k][0], origin[k][1]),
                                          citations=n) for k, n in top]

    missed.sort(key=lambda qa: qa[0].created_at, reverse=True)
    negative = [(q, a) for q, a in pairs if a is not None and any(f.rating < 0 for f in a.feedback)]
    negative.sort(key=lambda qa: qa[0].created_at, reverse=True)

    def _comment(a: db.MessageRow) -> str | None:
        notes = [f.comment.strip() for f in a.feedback if f.rating < 0 and f.comment and f.comment.strip()]
        return " · ".join(notes) or None

    return sc.MetricsOut(
        scope="all" if p.is_admin else "mine",
        period_days=days,
        questions=len(pairs),
        answered=answered,
        unanswered=len(missed),
        answer_rate=round(answered / len(pairs), 4) if pairs else None,
        avg_latency_ms=round(sum(latencies) / len(latencies)) if latencies else None,
        p95_latency_ms=latencies[math.ceil(0.95 * len(latencies)) - 1] if latencies else None,
        feedback=sc.FeedbackCount(up=sum(1 for v in votes if v > 0), down=sum(1 for v in votes if v < 0)),
        conversations=len({q.conversation_id for q, _ in pairs}),
        daily=daily,
        top_documents=top_documents,
        unanswered_recent=[sc.UnansweredItem(question=q.content, asked_at=q.created_at,
                                             conversation_id=q.conversation_id) for q, _ in missed[:10]],
        negative_recent=[sc.NegativeItem(question=q.content, answer=a.content, asked_at=q.created_at,
                                         conversation_id=q.conversation_id, message_id=a.id, comment=_comment(a),
                                         owner=owners.get(q.conversation_id, (None, None))[1])
                         for q, a in negative[:10]],
        by_bot=_bot_stats(database, everything, owners),
        bot_id=bot_id,
    )


@router.get("/metrics/export")
def metrics_export(days: int = Query(30, ge=1, le=365), bot_id: str | None = Query(None, max_length=32),
                   p: Principal = Depends(current_user), database: Session = Depends(db.get_db)):
    _, _, chosen, _ = _metric_pairs(database, days, p, bot_id)
    pairs = sorted(chosen, key=lambda qa: qa[0].created_at)
    out = io.StringIO()
    writer = csv.writer(out, delimiter=";", lineterminator="\r\n")
    writer.writerow(["data_utc", "usuario", "conversa", "agente", "pergunta", "respondida", "avaliacao", "latencia_ms",
                     "modelo", "fontes", "comentario"])
    bots = dict(database.execute(select(db.BotRow.id, db.BotRow.name)).all())
    for question, answer in pairs:
        conversation = question.conversation
        ratings = [f.rating for f in answer.feedback] if answer is not None else []
        rating = "" if not ratings else ("positiva" if sum(ratings) > 0 else "negativa" if sum(ratings) < 0 else "mista")
        comments = " · ".join(f.comment.strip() for f in answer.feedback if f.comment and f.comment.strip()) \
            if answer is not None else ""
        sources = "; ".join(f"{s.document_title} (p. {s.page})" for s in answer.sources) if answer is not None else ""
        answered = "" if answer is None or answer.answered is None else ("sim" if answer.answered else "não")
        writer.writerow([question.created_at.strftime("%Y-%m-%d %H:%M:%S"), conversation.owner, conversation.title,
                         bots.get(conversation.bot_id, "") if conversation.bot_id else "",
                         " ".join(question.content.split()), answered, rating,
                         answer.latency_ms if answer is not None and answer.latency_ms is not None else "",
                         answer.model if answer is not None and answer.model else "", sources, comments])
    name = f"nexo-perguntas-{db.utcnow().date().isoformat()}-{days}d.csv"
    return Response("\ufeff" + out.getvalue(), media_type="text/csv; charset=utf-8",
                    headers={"Content-Disposition": f'attachment; filename="{name}"'})


def _key_out(row: db.ApiKeyRow) -> sc.ApiKeyOut:
    out = sc.ApiKeyOut.model_validate(row, from_attributes=True)
    out.scope = row.scope or "full"
    out.expired = bool(row.expires_at and row.expires_at <= db.utcnow())
    return out


@router.get("/keys", response_model=list[sc.ApiKeyOut])
def list_keys(p: Principal = Depends(current_user), database: Session = Depends(db.get_db)):
    rows = database.scalars(select(db.ApiKeyRow).where(db.ApiKeyRow.owner == p.username)
                            .order_by(db.ApiKeyRow.created_at.desc())).all()
    return [_key_out(r) for r in rows]


@router.post("/keys", response_model=sc.ApiKeyCreated, status_code=201)
def create_key(body: sc.ApiKeyIn, p: Principal = Depends(current_user), database: Session = Depends(db.get_db)):
    name = " ".join(body.name.split())
    if not name:
        raise ApiError(400, "EMPTY", "Dê um nome à chave.", {"name": "Dê um nome à chave."})
    if p.key_scope not in (None, "full"):
        raise ApiError(403, "KEY_SCOPE", "Uma chave restrita não pode criar outras chaves.")
    key = new_api_key()
    expires = db.utcnow() + timedelta(days=body.expires_days) if body.expires_days else None
    row = db.ApiKeyRow(owner=p.username, name=name, prefix=key[:12], key_hash=hash_api_key(key), scope=body.scope,
                       expires_at=expires)
    database.add(row)
    database.commit()
    audit.record("key.create", "key", row.id, {"name": name, "scope": body.scope, "expires_at": expires}, actor=p.username)
    return sc.ApiKeyCreated(**_key_out(row).model_dump(), key=key)


@router.delete("/keys/{key_id}", status_code=204)
def delete_key(key_id: str, p: Principal = Depends(current_user), database: Session = Depends(db.get_db)):
    row = database.get(db.ApiKeyRow, key_id)
    if row is None or row.owner != p.username:
        raise ApiError(404, "NOT_FOUND", "Chave não encontrada.")
    name = row.name
    database.delete(row)
    database.commit()
    audit.record("key.delete", "key", key_id, {"name": name}, actor=p.username)
    return Response(status_code=204)


WEBHOOKS_ADMIN = "Só administradores podem gerenciar webhooks."


def _webhook_out(row: db.WebhookRow) -> sc.WebhookOut:
    return sc.WebhookOut(id=row.id, url=row.url, events=row.event_list, active=row.active, created_at=row.created_at,
                         last_status=row.last_status, last_error=row.last_error,
                         last_delivery_at=row.last_delivery_at)


def _webhook(database: Session, webhook_id: str, p: Principal) -> db.WebhookRow:
    _require_admin(p, WEBHOOKS_ADMIN)
    row = database.get(db.WebhookRow, webhook_id)
    if row is None:
        raise ApiError(404, "NOT_FOUND", "Webhook não encontrado.")
    return row


def _valid_url(url: str) -> bool:
    try:
        parsed = urlparse(url)
        return parsed.scheme in ("http", "https") and bool(parsed.hostname)
    except ValueError:
        return False


@router.get("/webhooks", response_model=list[sc.WebhookOut])
def list_webhooks(p: Principal = Depends(current_user), database: Session = Depends(db.get_db)):
    _require_admin(p, WEBHOOKS_ADMIN)
    rows = database.scalars(select(db.WebhookRow).order_by(db.WebhookRow.created_at.desc())).all()
    return [_webhook_out(r) for r in rows]


@router.post("/webhooks", response_model=sc.WebhookCreated, status_code=201)
def create_webhook(body: sc.WebhookIn, p: Principal = Depends(current_user), database: Session = Depends(db.get_db)):
    _require_admin(p, WEBHOOKS_ADMIN)
    url = body.url.strip()
    if not _valid_url(url):
        message = "Informe uma URL que comece com http:// ou https://."
        raise ApiError(400, "INVALID_URL", message, {"url": message})
    chosen = set(body.events)
    if not chosen or not chosen <= set(webhooks.EVENTS):
        message = "Escolha ao menos um evento válido."
        raise ApiError(400, "INVALID_EVENTS", message, {"events": message})
    secret = (body.secret or "").strip() or secrets.token_urlsafe(24)
    row = db.WebhookRow(url=url, events=",".join(e for e in webhooks.EVENTS if e in chosen), secret=secret,
                        active=True, created_by=p.username)
    database.add(row)
    database.commit()
    audit.record("webhook.create", "webhook", row.id, {"url": url, "events": row.event_list}, actor=p.username)
    return sc.WebhookCreated(**_webhook_out(row).model_dump(), secret=secret)


@router.patch("/webhooks/{webhook_id}", response_model=sc.WebhookOut)
def update_webhook(webhook_id: str, body: sc.WebhookPatch, p: Principal = Depends(current_user),
                   database: Session = Depends(db.get_db)):
    row = _webhook(database, webhook_id, p)
    row.active = body.active
    database.commit()
    audit.record("webhook.update", "webhook", row.id, {"active": body.active}, actor=p.username)
    return _webhook_out(row)


@router.delete("/webhooks/{webhook_id}", status_code=204)
def delete_webhook(webhook_id: str, p: Principal = Depends(current_user), database: Session = Depends(db.get_db)):
    row = _webhook(database, webhook_id, p)
    url = row.url
    database.delete(row)
    database.commit()
    audit.record("webhook.delete", "webhook", webhook_id, {"url": url}, actor=p.username)
    return Response(status_code=204)


@router.post("/webhooks/{webhook_id}/test", response_model=sc.WebhookTestOut)
def test_webhook(webhook_id: str, p: Principal = Depends(current_user), database: Session = Depends(db.get_db)):
    row = _webhook(database, webhook_id, p)
    database.commit()
    status, error = webhooks.deliver(row.id, "ping", {"webhook_id": row.id, "message": "Teste de entrega do Nexo."},
                                     retries=False)
    return sc.WebhookTestOut(status=status, error=error)


USERS_ADMIN = "Só administradores podem gerenciar contas."


@router.get("/users", response_model=list[sc.UserOut])
def list_users(p: Principal = Depends(current_user), users: UserStore = Depends(get_users)):
    _require_admin(p, USERS_ADMIN)
    return [sc.UserOut(**u.public()) for u in users.all()]


@router.post("/users", response_model=sc.UserOut, status_code=201)
def create_user(body: sc.UserCreateIn, p: Principal = Depends(current_user), users: UserStore = Depends(get_users)):
    _require_admin(p, USERS_ADMIN)
    try:
        user = users.create(body.name, body.username, body.password, body.role)
    except UserError as e:
        raise _user_error(e)
    audit.record("user.create", "user", user.username, {"role": user.role}, actor=p.username)
    return sc.UserOut(**user.public())


@router.put("/users/{username}/password", response_model=sc.UserOut)
def reset_user_password(username: str, body: sc.PasswordResetIn, p: Principal = Depends(current_user),
                        users: UserStore = Depends(get_users)):
    _require_admin(p, USERS_ADMIN)
    key = username.strip().lower()
    if key == p.username:
        message = "Para trocar a sua senha, use o formulário Senha, com a senha atual."
        raise ApiError(400, "SELF", message, {"password": message})
    try:
        user = users.reset_password(key, body.password)
    except UserError as e:
        if e.field == "username":
            raise ApiError(404, "NOT_FOUND", e.message)
        raise ApiError(400, e.code, e.message, {"password": e.message})
    users.unlock(key)
    audit.record("user.password", "user", key, actor=p.username)
    return sc.UserOut(**user.public())


@router.patch("/users/{username}", response_model=sc.UserOut)
def set_role(username: str, body: sc.RolePatch, p: Principal = Depends(current_user),
             users: UserStore = Depends(get_users)):
    _require_admin(p, USERS_ADMIN)
    key = username.strip().lower()
    if key == p.username and body.role != "admin":
        if users.admins() <= 1:
            message = "É preciso manter ao menos um administrador."
            raise ApiError(400, "LAST_ADMIN", message, {"role": message})
        message = "Você não pode rebaixar a própria conta."
        raise ApiError(400, "SELF", message, {"role": message})
    try:
        user = users.set_role(key, body.role)
    except UserError as e:
        raise _user_error(e)
    audit.record("user.role", "user", key, {"role": body.role}, actor=p.username)
    return sc.UserOut(**user.public())


@router.delete("/users/{username}", status_code=204)
def delete_user(username: str, p: Principal = Depends(current_user), users: UserStore = Depends(get_users),
                database: Session = Depends(db.get_db)):
    _require_admin(p, USERS_ADMIN)
    key = username.strip().lower()
    if key == p.username:
        raise ApiError(400, "SELF", "Você não pode excluir a própria conta.")
    try:
        users.delete(key)
    except UserError as e:
        raise _user_error(e)
    database.execute(delete(db.ApiKeyRow).where(db.ApiKeyRow.owner == key))
    for c in database.scalars(select(db.ConversationRow).where(db.ConversationRow.owner == key)).all():
        database.delete(c)
    database.commit()
    audit.record("user.delete", "user", key, actor=p.username)
    return Response(status_code=204)
