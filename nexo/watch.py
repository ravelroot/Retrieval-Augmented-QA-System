from __future__ import annotations

import hashlib
import json
import logging
import os
import tempfile
import threading
import time
from dataclasses import dataclass, field
from pathlib import Path

from pypdf import PdfReader
from sqlalchemy import func, select

from nexo import db, jobs, knowledge
from nexo.config import Settings

log = logging.getLogger("nexo.pasta")

STATE = "pasta.json"
SETTLE_SECONDS = 3.0
INTERVAL = 10.0
ROOT_BASE = "Meus documentos"
OWNER = "pasta"
README = "LEIA-ME.txt"
README_TEXT = """Pasta do Nexo

Coloque aqui os arquivos que o Nexo deve usar para responder (PDF, Word, PowerPoint, Excel, EPUB, ODT, TXT, MD, CSV,
JSON e HTML). Em poucos segundos eles entram na base e o assistente já responde com eles.

- Arquivos soltos nesta pasta vão para a base "Meus documentos".
- Cada subpasta vira uma base com o mesmo nome e ganha um assistente próprio.
- Alterou um arquivo? O Nexo lê de novo sozinho.
- Apagou um arquivo daqui? Ele sai da base também.
"""
SKIP_PREFIXES = ("~$", ".", "_")


@dataclass
class ScanResult:
    added: list[str] = field(default_factory=list)
    updated: list[str] = field(default_factory=list)
    removed: list[str] = field(default_factory=list)
    bases: list[str] = field(default_factory=list)
    skipped: list[str] = field(default_factory=list)

    @property
    def changed(self) -> bool:
        return bool(self.added or self.updated or self.removed)


def _title(path: Path, extension: str, name: str) -> str:
    try:
        if extension == "pdf":
            meta = PdfReader(str(path)).metadata
            if meta and meta.title and meta.title.strip():
                return meta.title.strip()[:200]
        elif extension in ("docx", "md", "html", "htm", "epub", "pptx", "odt"):
            found = knowledge.read_file(path, extension).title
            if found:
                return found[:200]
    except Exception:
        pass
    stem = Path(name).stem
    return stem.replace("_", " ").replace("-", " ").strip()[:200] or name[:200]


def ensure_agent(database, base: db.KnowledgeBaseRow, who: str) -> db.BotRow | None:
    found = database.scalar(select(db.BotRow).where(db.BotRow.base_id == base.id).order_by(db.BotRow.created_at))
    if found is not None:
        return None
    name = f"Assistente {base.name}"[:80]
    bot = db.BotRow(name=name, base_id=base.id, color=base.color or "#000000",
                    description=f"Tira dúvidas usando só os documentos da base {base.name}."[:300],
                    instructions="Responda de forma simples, curta e cordial, como numa conversa. Em procedimentos, use "
                                 "passos numerados.",
                    greeting=f"Olá! Pode perguntar o que precisar sobre {base.name}, do seu jeito, que eu procuro a "
                             "resposta nos documentos."[:500],
                    created_by=who)
    database.add(bot)
    database.flush()
    log.info("Assistente criado para a base %s.", base.name)
    return bot


class FolderSync:
    def __init__(self, settings: Settings, interval: float = INTERVAL):
        self.s = settings
        self.interval = interval
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None
        self._lock = threading.Lock()
        self.last: ScanResult | None = None
        self.last_at: float | None = None
        self.error: str | None = None

    @property
    def root(self) -> Path | None:
        return self.s.watch_path

    @property
    def state_file(self) -> Path:
        return self.s.data_dir / STATE

    def start(self) -> bool:
        if self.root is None or self._thread is not None:
            return False
        self._thread = threading.Thread(target=self._loop, name="nexo-pasta", daemon=True)
        self._thread.start()
        log.info("Pasta do Nexo em %s", self.root)
        return True

    def stop(self) -> None:
        self._stop.set()

    def _loop(self) -> None:
        while not self._stop.is_set():
            try:
                self.scan()
                self.error = None
            except Exception as e:
                self.error = str(e)[:300]
                log.warning("Falha ao ler a pasta do Nexo: %s", e)
            self._stop.wait(self.interval)

    def prepare(self) -> Path | None:
        root = self.root
        if root is None:
            return None
        root.mkdir(parents=True, exist_ok=True)
        readme = root / README
        if not readme.exists():
            try:
                readme.write_text(README_TEXT, encoding="utf-8")
            except OSError:
                pass
        return root

    def _read_state(self) -> dict:
        try:
            data = json.loads(self.state_file.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return {}
        if not isinstance(data, dict) or data.get("pasta") != str(self.root):
            return {}
        return data.get("arquivos", {})

    def _write_state(self, files: dict) -> None:
        self.state_file.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=self.state_file.parent, prefix=".pasta-", suffix=".json")
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump({"versao": 1, "pasta": str(self.root), "arquivos": files}, f, ensure_ascii=False, indent=2)
        os.replace(tmp, self.state_file)

    def _files(self, root: Path) -> dict[str, Path]:
        found: dict[str, Path] = {}
        inside = root.resolve()
        for path in root.rglob("*"):
            relative = path.relative_to(root)
            if any(part.startswith(SKIP_PREFIXES) for part in relative.parts):
                continue
            if len(relative.parts) > 2 or path.is_symlink() or not path.is_file() or path.name == README:
                continue
            try:
                if not path.resolve().is_relative_to(inside):
                    continue
            except OSError:
                continue
            if knowledge.extension_of(path.name) not in knowledge.FILE_EXTENSIONS:
                continue
            found[relative.as_posix()] = path
        return found

    def _base(self, database, folder: str | None) -> db.KnowledgeBaseRow:
        name = (folder or ROOT_BASE).strip()[:120] or ROOT_BASE
        base = database.scalar(select(db.KnowledgeBaseRow).where(func.lower(db.KnowledgeBaseRow.name) == name.lower()))
        if base is None:
            base = db.KnowledgeBaseRow(name=name, description=f"Arquivos da pasta {name} do Nexo.", color="#000000",
                                       is_default=False, created_by=OWNER)
            database.add(base)
            database.flush()
        return base

    def scan(self) -> ScanResult:
        with self._lock:
            result = self._scan()
        self.last = result
        self.last_at = time.time()
        return result

    def _scan(self) -> ScanResult:
        result = ScanResult()
        root = self.prepare()
        if root is None:
            return result
        known = self._read_state()
        present = self._files(root)
        limit = self.s.max_upload_mb * 1024 * 1024
        now = time.time()
        queue: list[str] = []
        changed = False
        with db.session() as database:
            for relative, path in sorted(present.items()):
                try:
                    stat = path.stat()
                except OSError:
                    continue
                if now - stat.st_mtime < SETTLE_SECONDS:
                    continue
                entry = known.get(relative)
                if entry and entry.get("mtime") == stat.st_mtime and entry.get("size") == stat.st_size:
                    continue
                if stat.st_size > limit:
                    result.skipped.append(relative)
                    continue
                try:
                    data = path.read_bytes()
                except OSError:
                    continue
                extension = knowledge.extension_of(path.name)
                if not knowledge.looks_valid(data, extension):
                    result.skipped.append(relative)
                    continue
                digest = hashlib.sha256(data).hexdigest()
                folder = relative.split("/", 1)[0] if "/" in relative else None
                base = self._base(database, folder)
                row = database.get(db.DocumentRow, entry["id"]) if entry else None
                if row is not None and row.sha256 == digest:
                    known[relative] = {"id": row.id, "mtime": stat.st_mtime, "size": stat.st_size}
                    changed = True
                    continue
                if row is None:
                    row = database.scalar(select(db.DocumentRow).where(db.DocumentRow.base_id == base.id,
                                                                       db.DocumentRow.sha256 == digest))
                    if row is None:
                        row = db.DocumentRow(title=path.stem[:200], filename=path.name[:255], sha256=digest,
                                             size_bytes=len(data), uploaded_by=OWNER, status="PENDING", base_id=base.id,
                                             kind=knowledge.kind_of(extension), extension=extension)
                        database.add(row)
                        database.flush()
                        result.added.append(relative)
                    else:
                        known[relative] = {"id": row.id, "mtime": stat.st_mtime, "size": stat.st_size}
                        changed = True
                        continue
                else:
                    row.sha256 = digest
                    row.size_bytes = len(data)
                    row.status = "PENDING"
                    row.error = None
                    row.updated_at = db.utcnow()
                    result.updated.append(relative)
                target = jobs.stored_file(row)
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(data)
                row.title = _title(target, extension, path.name)
                if ensure_agent(database, base, OWNER) is not None:
                    result.bases.append(base.name)
                database.commit()
                known[relative] = {"id": row.id, "mtime": stat.st_mtime, "size": stat.st_size}
                queue.append(row.id)
                changed = True
            for relative in [r for r in known if r not in present]:
                entry = known.pop(relative)
                changed = True
                row = database.get(db.DocumentRow, entry.get("id"))
                if row is None or row.uploaded_by != OWNER:
                    continue
                stored = jobs.stored_file(row)
                document_id = row.id
                database.delete(row)
                database.commit()
                stored.unlink(missing_ok=True)
                from nexo.rag.engine import get_engine
                try:
                    get_engine(self.s).delete(document_id)
                except Exception as e:
                    log.warning("Não foi possível apagar os trechos de %s: %s", relative, e)
                result.removed.append(relative)
        if changed:
            self._write_state(known)
        for document_id in queue:
            jobs.enqueue(document_id)
        if result.changed:
            log.info("Pasta do Nexo: %d novo(s), %d atualizado(s), %d removido(s).", len(result.added), len(result.updated),
                     len(result.removed))
        return result

    def status(self) -> dict:
        root = self.root
        files = 0
        if root is not None and root.is_dir():
            try:
                files = len(self._files(root))
            except OSError:
                files = 0
        return {"enabled": root is not None, "path": str(root) if root else None, "files": files,
                "last_scan": self.last_at, "error": self.error}


_sync: FolderSync | None = None
_sync_lock = threading.Lock()


def folder_sync(settings: Settings) -> FolderSync:
    global _sync
    with _sync_lock:
        if _sync is None or _sync.s is not settings:
            _sync = FolderSync(settings)
        return _sync


def reset() -> None:
    global _sync
    with _sync_lock:
        if _sync is not None:
            _sync.stop()
        _sync = None
