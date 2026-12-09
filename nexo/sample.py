from __future__ import annotations

import hashlib
import logging
from dataclasses import dataclass, field
from pathlib import Path

from pypdf import PdfReader
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from nexo import db, jobs, knowledge, onboarding
from nexo.config import Settings

log = logging.getLogger("nexo.sample")

EXEMPLOS = Path(__file__).resolve().parents[1] / "exemplos"
SAMPLE_DIR = EXEMPLOS / "base-de-teste"
BASE_NAME = "Base de teste"
BASE_DESCRIPTION = "Arquivos fictícios do Roteador RX-200 em PDF, Markdown, HTML, CSV, JSON e TXT, para testar o Nexo."
BOT_NAME = "Agente de teste"
FILES = ("manual-roteador-rx200.pdf", "garantia.md", "perguntas-frequentes.html", "planos-de-suporte.csv",
         "horario-de-atendimento.txt", "especificacoes.json")
TITLES = {"planos-de-suporte.csv": "Planos de suporte", "horario-de-atendimento.txt": "Horário de atendimento",
          "especificacoes.json": "Especificações do RX-200"}
SUGGESTIONS = ("Como restaurar as configurações de fábrica?", "Quanto tempo dura a garantia?",
               "Quantos aparelhos posso conectar ao mesmo tempo?", "O suporte atende aos sábados?")
TESTE = "teste"
PROGRAMACAO = "programacao"
AUTOMATIC = (PROGRAMACAO,)


@dataclass(frozen=True)
class Preset:
    key: str
    folder: Path
    files: tuple[str, ...]
    base_name: str
    base_description: str
    color: str
    bot_name: str
    bot_description: str
    instructions: str
    greeting: str
    fallback: str
    suggestions: tuple[str, ...]
    titles: dict[str, str] = field(default_factory=dict)


PRESETS = {
    TESTE: Preset(
        key=TESTE, folder=SAMPLE_DIR, files=FILES, base_name=BASE_NAME, base_description=BASE_DESCRIPTION,
        color="#2b4c5a", bot_name=BOT_NAME,
        bot_description="Responde dúvidas sobre o Roteador RX-200 usando só a Base de teste.",
        instructions="Responda de forma curta e cordial, em passos quando for um procedimento.",
        greeting="Olá! Sou o agente de teste do Nexo. Pergunte sobre o Roteador RX-200: instalação, garantia, "
                 "planos de suporte ou horários.",
        fallback="Não encontrei isso na Base de teste. Experimente uma das perguntas sugeridas.",
        suggestions=SUGGESTIONS, titles=TITLES),
    PROGRAMACAO: Preset(
        key=PROGRAMACAO, folder=EXEMPLOS / "guia-de-programacao", files=("Guia-de-Programacao.pdf",),
        base_name="Programação",
        base_description="Guia de Programação do Nexo: linguagens, frameworks, POO, UML, bancos de dados, APIs, "
                         "nuvem, AWS, Docker, Kubernetes, Terraform, testes e segurança.",
        color="#3d3a8c", bot_name="Agente de Programação",
        bot_description="Tira dúvidas de programação, arquitetura, nuvem e DevOps com base no Guia de Programação.",
        instructions="Responda como um engenheiro de software sênior: direto, técnico e em português do Brasil. "
                     "Quando ajudar, mostre um exemplo curto de código ou comando e explique as diferenças entre as "
                     "opções. Use só o que está no guia e diga quando ele não cobrir o assunto.",
        greeting="Olá! Sou o agente de programação do Nexo. Pergunte sobre linguagens, frameworks, orientação a "
                 "objetos, UML, bancos de dados, APIs, nuvem, AWS, Docker, Kubernetes, Terraform, testes ou segurança.",
        fallback="Não encontrei isso no Guia de Programação. Tente com outras palavras ou pergunte sobre outro tema.",
        suggestions=("Qual a diferença entre API REST e RESTful?", "Como funciona o ownership do Rust?",
                     "Para que serve o terraform plan?", "Quais são os pilares do AWS Well-Architected?"),
        titles={"Guia-de-Programacao.pdf": "Guia de Programação"}),
}


class SampleError(RuntimeError):
    pass


@dataclass
class SampleResult:
    base: db.KnowledgeBaseRow
    bot: db.BotRow
    added: list[str] = field(default_factory=list)
    existed: bool = False


def preset(key: str) -> Preset:
    found = PRESETS.get(key)
    if found is None:
        raise SampleError(f"Base pronta desconhecida: {key}. Use {', '.join(PRESETS)}.")
    return found


def _title(path: Path, extension: str, titles: dict[str, str]) -> str:
    if path.name in titles:
        return titles[path.name]
    try:
        if extension == "pdf":
            meta = PdfReader(str(path)).metadata
            if meta and meta.title and meta.title.strip():
                return meta.title.strip()[:200]
        else:
            found = knowledge.read_file(path, extension).title
            if found:
                return found[:200]
    except Exception:
        pass
    return path.stem[:200]


def create(database: Session, username: str, enqueue: bool = True, key: str = TESTE) -> SampleResult:
    chosen = preset(key)
    missing = [name for name in chosen.files if not (chosen.folder / name).is_file()]
    if missing:
        raise SampleError(f"Os arquivos de exemplo não estão em exemplos/{chosen.folder.name} ({', '.join(missing)}).")
    base = database.scalar(select(db.KnowledgeBaseRow).where(
        func.lower(db.KnowledgeBaseRow.name) == chosen.base_name.lower()))
    existed = base is not None
    if base is None:
        base = db.KnowledgeBaseRow(name=chosen.base_name, description=chosen.base_description, color=chosen.color,
                                   is_default=False, created_by=username)
        database.add(base)
        database.flush()
    added: list[db.DocumentRow] = []
    written: list[Path] = []
    for name in chosen.files:
        source = chosen.folder / name
        data = source.read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        if database.scalar(select(db.DocumentRow.id).where(db.DocumentRow.base_id == base.id, db.DocumentRow.sha256 == digest)):
            continue
        extension = knowledge.extension_of(name)
        row = db.DocumentRow(title=_title(source, extension, chosen.titles), filename=name, sha256=digest,
                             size_bytes=len(data), uploaded_by=username, status="PENDING", base_id=base.id,
                             kind=knowledge.kind_of(extension), extension=extension)
        database.add(row)
        database.flush()
        target = jobs.stored_file(row)
        target.write_bytes(data)
        written.append(target)
        added.append(row)
    bot = database.scalar(select(db.BotRow).where(db.BotRow.name == chosen.bot_name, db.BotRow.base_id == base.id))
    if bot is None:
        bot = db.BotRow(name=chosen.bot_name, base_id=base.id, color=chosen.color, description=chosen.bot_description,
                        instructions=chosen.instructions, greeting=chosen.greeting, fallback=chosen.fallback,
                        suggestions="\n".join(chosen.suggestions), created_by=username)
        database.add(bot)
    try:
        database.commit()
    except Exception:
        database.rollback()
        for path in written:
            path.unlink(missing_ok=True)
        raise
    database.refresh(bot)
    if enqueue:
        for row in added:
            jobs.enqueue(row.id)
    return SampleResult(base=base, bot=bot, added=[r.id for r in added], existed=existed)


def _owner(users) -> str:
    admins = [u.username for u in users.all() if u.role == "admin"]
    return admins[0] if admins else "admin"


def refresh(key: str) -> list[str]:
    chosen = preset(key)
    updated: list[str] = []
    with db.session() as s:
        base = s.scalar(select(db.KnowledgeBaseRow).where(func.lower(db.KnowledgeBaseRow.name) == chosen.base_name.lower()))
        if base is None:
            return []
        for name in chosen.files:
            source = chosen.folder / name
            if not source.is_file():
                continue
            data = source.read_bytes()
            digest = hashlib.sha256(data).hexdigest()
            row = s.scalar(select(db.DocumentRow).where(db.DocumentRow.base_id == base.id, db.DocumentRow.filename == name))
            if row is None or row.sha256 == digest or row.status in ("PENDING", "PROCESSING"):
                continue
            if s.scalar(select(db.DocumentRow.id).where(db.DocumentRow.base_id == base.id, db.DocumentRow.sha256 == digest)):
                continue
            jobs.stored_file(row).write_bytes(data)
            row.sha256 = digest
            row.size_bytes = len(data)
            row.status = "PENDING"
            row.error = None
            updated.append(row.id)
        s.commit()
    for document_id in updated:
        jobs.enqueue(document_id)
    return updated


def ensure_ready(settings: Settings, users) -> list[str]:
    if not settings.ready_bases:
        return []
    done = onboarding.ready_bases(settings)
    created: list[str] = []
    for key in AUTOMATIC:
        if key in done:
            try:
                if refresh(key):
                    log.info("Base pronta %s atualizada com a versão nova dos arquivos.", PRESETS[key].base_name)
            except Exception as e:
                log.warning("Não foi possível atualizar a base pronta %s: %s", PRESETS[key].base_name, e)
            continue
        chosen = PRESETS[key]
        if not all((chosen.folder / name).is_file() for name in chosen.files):
            continue
        try:
            with db.session() as s:
                result = create(s, _owner(users), enqueue=True, key=key)
        except Exception as e:
            log.warning("Não foi possível criar a base pronta %s: %s", chosen.base_name, e)
            continue
        onboarding.mark_ready_base(settings, key)
        if result.added:
            created.append(chosen.base_name)
    return created
