from __future__ import annotations

import logging
import re
import secrets
import threading
import time
import uuid
from collections import Counter
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, RedirectResponse
from fastapi.routing import APIRoute

from nexo import __version__, context, db, jobs, maintenance, sample, watch
from nexo.api.agents import router as agents_router
from nexo.api.deps import ApiError, get_users
from nexo.api.openai_compat import router as openai_router
from nexo.api.routes import router
from nexo.api.system import router as system_router
from nexo.api.whatsapp import router as whatsapp_router
from nexo.api.widgets import router as widgets_router
from nexo.config import get_settings
from nexo.rag import local_ai
from nexo.rag.engine import get_engine

WEB_DIR = Path(__file__).resolve().parents[2] / "frontend" / "dist"
log = logging.getLogger("nexo")
access = logging.getLogger("nexo.access")
REQUEST_ID_RE = re.compile(r"^[A-Za-z0-9._-]{8,64}$")
WINDOW_COOKIE = "nexo_janela"
ONLY_IN_APP = ('<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><title>Nexo</title></head>'
               '<body style="font-family:system-ui,sans-serif;display:grid;place-items:center;height:90vh;margin:0">'
               '<p>O painel do Nexo abre só pelo aplicativo instalado no computador.</p></body></html>')
NO_BUILD = ('<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><title>Nexo</title></head>'
            '<body style="font-family:system-ui,sans-serif;display:grid;place-items:center;height:90vh;margin:0">'
            '<p>A interface não foi compilada. Rode npm run build na pasta frontend.</p></body></html>')

TAGS = (
    ("/api/auth", "Contas e sessão"),
    ("/api/users", "Contas e sessão"),
    ("/api/bases", "Bases de conhecimento"),
    ("/api/documents", "Documentos"),
    ("/api/formats", "Documentos"),
    ("/api/bots", "Agentes"),
    ("/api/conversations", "Conversas"),
    ("/api/messages", "Conversas"),
    ("/api/ask", "Perguntas e busca"),
    ("/api/search", "Perguntas e busca"),
    ("/api/metrics", "Painel de qualidade"),
    ("/api/keys", "Integrações"),
    ("/api/webhooks", "Integrações"),
    ("/api/whatsapp", "WhatsApp"),
    ("/api/system", "Sistema e manutenção"),
    ("/api/audit", "Sistema e manutenção"),
    ("/api/health", "Saúde"),
    ("/api/widgets", "Widget para sites"),
    ("/api/public", "Widget para sites"),
)

OPENAI_TYPES = {400: "invalid_request_error", 401: "authentication_error", 403: "permission_error", 404: "invalid_request_error",
                409: "invalid_request_error", 422: "invalid_request_error", 429: "rate_limit_error"}

DESCRIPTION = ("API do Nexo: agentes de IA que respondem só com a própria base de conhecimento, citando a página. "
               "Autentique com `Authorization: Bearer <token>` ou com uma chave de API em `X-API-Key`.")


class Stats:
    def __init__(self):
        self.started = time.time()
        self.requests: Counter[str] = Counter()
        self.duration_ms = 0.0
        self._lock = threading.Lock()

    def add(self, status: int, ms: float) -> None:
        with self._lock:
            self.requests[f"{status // 100}xx"] += 1
            self.duration_ms += ms


def _tag(path: str) -> str | None:
    return next((tag for prefix, tag in TAGS if path == prefix or path.startswith(prefix + "/")), None)


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    db.engine()
    get_users()
    rebuilt = maintenance.sync_vector_space(settings, enqueue=False)
    if rebuilt:
        log.warning("O modelo de embeddings mudou: %d documento(s) voltaram para a fila de indexação.", rebuilt)
    stamped = jobs.stamp_unsigned(get_engine(settings).signature())
    if stamped:
        log.info("Configuração de índice registrada em %d documento(s).", stamped)
    refreshed = maintenance.refresh_outdated(settings)
    if refreshed:
        log.info("Atualizando o índice de %d documento(s) para a busca nova.", refreshed)
    pending = jobs.resume_pending()
    if pending:
        log.info("Retomando a indexação de %d documento(s).", pending)
    for nome in sample.ensure_ready(settings, get_users()):
        log.info("Base pronta %s criada; a indexação segue em segundo plano.", nome)
    if settings.uses_local_ai:
        local_ai.manager(settings).refresh(background=True)
    folder = watch.folder_sync(settings)
    folder.start()
    retention = maintenance.Retention(settings)
    retention.start()
    backups = maintenance.AutoBackup(settings)
    app.state.auto_backup = backups
    backups.start()
    try:
        yield
    finally:
        retention.stop()
        backups.stop()
        folder.stop()


def _same(a: str, b: str) -> bool:
    return secrets.compare_digest(a.encode("utf-8"), b.encode("utf-8"))


def create_app(janela_chave: str | None = None) -> FastAPI:
    settings = get_settings()
    app = FastAPI(title="Nexo", version=__version__, description=DESCRIPTION, lifespan=lifespan, docs_url="/api/docs",
                  openapi_url="/api/openapi.json", redoc_url=None)
    app.state.stats = Stats()

    @app.exception_handler(ApiError)
    async def api_error(request: Request, e: ApiError):
        if request.url.path.startswith("/v1/"):
            kind = OPENAI_TYPES.get(e.status, "api_error")
            return JSONResponse({"error": {"message": e.message, "type": kind, "code": e.code.lower(), "param": None}},
                                status_code=e.status, headers=e.headers or None)
        return JSONResponse({"code": e.code, "message": e.message, "fields": e.fields}, status_code=e.status,
                            headers=e.headers or None)

    @app.exception_handler(RequestValidationError)
    async def invalid(request: Request, e: RequestValidationError):
        if request.url.path.startswith("/v1/"):
            first = e.errors()[0] if e.errors() else {}
            param = ".".join(str(x) for x in first.get("loc", []) if x != "body") or None
            return JSONResponse({"error": {"message": f"Campo inválido: {param or 'corpo'}.", "type": "invalid_request_error",
                                           "code": "invalid_value", "param": param}}, status_code=400)
        fields = {}
        for err in e.errors():
            loc = [str(x) for x in err.get("loc", []) if x not in ("body", "query", "path")]
            fields.setdefault(".".join(loc) or "body", "Valor inválido.")
        return JSONResponse({"code": "VALIDATION", "message": "Revise os campos destacados.", "fields": fields},
                            status_code=422)

    @app.middleware("http")
    async def headers(request: Request, call_next):
        incoming = request.headers.get("x-request-id", "")
        request_id = incoming if REQUEST_ID_RE.match(incoming) else uuid.uuid4().hex
        request.state.request_id = request_id
        forwarded = request.headers.get("x-forwarded-for", "").split(",")[0].strip()
        ip = forwarded or (request.client.host if request.client else None)
        id_token = context.request_id.set(request_id)
        ip_token = context.client_ip.set(ip)
        started = time.perf_counter()
        status = 500
        try:
            response = await call_next(request)
            status = response.status_code
        finally:
            ms = (time.perf_counter() - started) * 1000
            app.state.stats.add(status, ms)
            if request.url.path.startswith("/api/"):
                access.info("%s %s %s %.0f ms", request.method, request.url.path, status, ms,
                            extra={"request_id": request_id, "method": request.method, "path": request.url.path,
                                   "status": status, "duration_ms": round(ms, 1), "ip": ip})
            context.request_id.reset(id_token)
            context.client_ip.reset(ip_token)
        response.headers["X-Request-ID"] = request_id
        response.headers.setdefault("Permissions-Policy", "camera=(), microphone=(), geolocation=(), payment=()")
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("Referrer-Policy", "no-referrer")
        response.headers.setdefault("X-Frame-Options", "DENY")
        if request.url.path.startswith("/api/") and not request.url.path.endswith("/file"):
            response.headers.setdefault("Cache-Control", "no-store")
        return response

    if settings.cors_list:
        app.add_middleware(CORSMiddleware, allow_origins=settings.cors_list, allow_credentials=False,
                           allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
                           allow_headers=["Authorization", "Content-Type", "X-API-Key", "X-Request-ID"],
                           expose_headers=["X-Request-ID", "Retry-After", "Content-Disposition"], max_age=600)

    for part in (router, agents_router, whatsapp_router, system_router, widgets_router, openai_router):
        for route in part.routes:
            if isinstance(route, APIRoute) and not route.tags:
                tag = _tag(route.path)
                if tag:
                    route.tags = [tag]
        app.include_router(part)

    if janela_chave:
        @app.get("/janela", include_in_schema=False)
        async def window_entry(chave: str = ""):
            if not _same(chave, janela_chave):
                return HTMLResponse(ONLY_IN_APP, status_code=403)
            response = RedirectResponse("/", status_code=303)
            response.set_cookie(WINDOW_COOKIE, janela_chave, httponly=True, samesite="strict", path="/")
            return response

        @app.get("/{path:path}", include_in_schema=False)
        async def spa(request: Request, path: str):
            if path.startswith(("api/", "v1/")):
                return JSONResponse({"code": "NOT_FOUND", "message": "Rota não encontrada.", "fields": {}},
                                    status_code=404)
            if not _same(request.cookies.get(WINDOW_COOKIE, ""), janela_chave):
                return HTMLResponse(ONLY_IN_APP, status_code=403)
            if not (WEB_DIR / "index.html").is_file():
                return HTMLResponse(NO_BUILD, status_code=503)
            target = (WEB_DIR / path).resolve()
            if path and target.is_file() and WEB_DIR in target.parents:
                return FileResponse(target)
            return FileResponse(WEB_DIR / "index.html", headers={"Cache-Control": "no-store"})

    return app

