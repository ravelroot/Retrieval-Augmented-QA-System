from __future__ import annotations

import logging
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from sqlalchemy import select

from nexo import db, knowledge, webhooks
from nexo.config import get_settings
from nexo.rag.engine import IngestionError, get_engine
from nexo.rag.providers import ProviderError

log = logging.getLogger("nexo.jobs")
_executor = ThreadPoolExecutor(max_workers=1, thread_name_prefix="nexo-ingest")


def pdf_path(document_id: str) -> Path:
    return get_settings().uploads_dir / f"{document_id}.pdf"


def file_path(document_id: str, extension: str) -> Path:
    return get_settings().uploads_dir / f"{document_id}.{extension or 'pdf'}"


def stored_file(row: db.DocumentRow) -> Path:
    return file_path(row.id, row.extension) if row.kind == "file" else pdf_path(row.id)


def enqueue(document_id: str, keep_ready: bool = False) -> None:
    _executor.submit(process, document_id, keep_ready)


def process(document_id: str, keep_ready: bool = False) -> None:
    settings = get_settings()
    with db.session() as s:
        row = s.get(db.DocumentRow, document_id)
        if row is None:
            return
        refreshing = keep_ready and row.status == "READY"
        if not refreshing:
            row.status = "PROCESSING"
            row.error = None
            s.commit()
        title, filename, kind, extension, content = row.title, row.filename, row.kind, row.extension, row.content
    engine = get_engine(settings)
    try:
        if kind == "note":
            parts = knowledge.split_parts(f"{title}\n\n{content or ''}")
            chunks = engine.ingest_parts(document_id, title, filename, parts)
            pages = len(parts)
        elif kind == "file":
            read = knowledge.read_file(file_path(document_id, extension), extension)
            chunks = engine.ingest_parts(document_id, title, filename, read.parts)
            pages = len(read.parts)
        else:
            pages, chunks, _ = engine.ingest(document_id, title, filename, pdf_path(document_id))
    except (IngestionError, ProviderError, knowledge.ReadError) as e:
        if refreshing:
            log.warning("Não foi possível atualizar o índice de %s: %s", document_id, e)
            return
        _fail(document_id, str(e))
        return
    except Exception as e:
        log.exception("Falha ao indexar %s", document_id)
        if refreshing:
            return
        _fail(document_id, f"Falha ao indexar: {e}")
        return
    with db.session() as s:
        row = s.get(db.DocumentRow, document_id)
        if row is None:
            get_engine(settings).delete(document_id)
            return
        row.status = "READY"
        row.pages = pages
        row.chunks = chunks
        row.indexed_at = db.utcnow()
        row.index_signature = engine.signature()
        s.commit()
        data = {"id": row.id, "title": row.title, "pages": row.pages, "chunks": row.chunks, "base_id": row.base_id,
                "kind": row.kind}
    webhooks.emit("document.ready", data)


def _fail(document_id: str, message: str) -> None:
    with db.session() as s:
        row = s.get(db.DocumentRow, document_id)
        if row is None:
            return
        row.status = "FAILED"
        row.error = message[:2000]
        s.commit()
        data = {"id": row.id, "title": row.title, "error": row.error}
    webhooks.emit("document.failed", data)


def resume_pending() -> int:
    with db.session() as s:
        ids = list(s.scalars(select(db.DocumentRow.id).where(db.DocumentRow.status.in_(["PENDING", "PROCESSING"]))))
    for i in ids:
        enqueue(i)
    return len(ids)


def requeue(ids: list[str]) -> int:
    if not ids:
        return 0
    with db.session() as s:
        rows = s.scalars(select(db.DocumentRow).where(db.DocumentRow.id.in_(ids))).all()
        queued = []
        for row in rows:
            if row.kind != "note" and not stored_file(row).exists():
                continue
            row.status = "PENDING"
            row.error = None
            queued.append(row.id)
        s.commit()
    for document_id in queued:
        enqueue(document_id)
    return len(queued)


def stamp_unsigned(signature: str) -> int:
    with db.session() as s:
        rows = s.scalars(select(db.DocumentRow).where(db.DocumentRow.status == "READY",
                                                      db.DocumentRow.index_signature.is_(None))).all()
        for row in rows:
            row.index_signature = signature
        s.commit()
        return len(rows)


def shutdown() -> None:
    _executor.shutdown(wait=False, cancel_futures=True)


def wait_idle(timeout: float = 60.0) -> None:
    _executor.submit(lambda: None).result(timeout=timeout)
