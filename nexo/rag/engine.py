from __future__ import annotations

import hashlib
import json
import logging
import math
import re
import threading
import time
import uuid
from collections import OrderedDict
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass, field, replace
from pathlib import Path

from llama_index.core import Document, VectorStoreIndex
from llama_index.core.node_parser import SentenceSplitter
from llama_index.core.schema import MetadataMode, NodeWithScore, QueryBundle, TextNode
from llama_index.core.vector_stores.types import FilterOperator, MetadataFilter, MetadataFilters
from pypdf import PdfReader

from nexo.config import Settings
from nexo.rag import dialogue, language, local_ai, providers
from nexo.rag.dialogue import BotProfile, is_salutation, small_talk
from nexo.rag.lexical import LexicalIndex

__all__ = ["Answer", "BotProfile", "IngestionError", "NOT_FOUND", "RagEngine", "Source", "get_engine", "is_salutation",
           "reset_engine", "small_talk"]

log = logging.getLogger("nexo.rag")

SENTENCE = re.compile(r".+?(?:[.!?…]+[\"'”’»)\]]*(?:\s+|$)|$)", re.S)


def split_sentences(text: str) -> list[str]:
    return SENTENCE.findall(text)


NOT_FOUND = "Não encontrei essa informação nos documentos selecionados."

LLM_FIELDS = {"ollama_url", "ollama_keep_alive", "ollama_context", "openai_base_url", "openai_api_key"}
RERANK_FIELDS = {"reranker", "rerank_model", "cohere_model", "cohere_api_key"}
EMBED_FIELDS = {"embed_provider", "embed_model", "embed_query_prefix", "embed_text_prefix"}

RELATIVE_CUT = 0.2
WEAK_SHARE = 0.1
WEAK_KEEP = 2
WARM_EVERY = 120.0
FUSION_K = 60
RERANK_POOL = 10
COVER_STRONG = 0.55
COVER_WEAK = 0.3
COVER_TRUST = 0.85
COVER_KEEP = 0.6
CONTEXT_CHARS = 2600
NODE_CHARS = 1000
COMPLETE_CONTEXT_CHARS = 5200
COMPLETE_NODE_CHARS = 1600
COMPLETE_EXTRA_NODES = 2
REASONING_LABEL = " · raciocínio"
CHECKED_LABEL = "extrativo · conferido"
CONVERSATION_LABEL = "conversa"
CHARS_PER_TOKEN = 3.6
DEADLINE_SHARE = 0.9
DEADLINE_MARGIN = 1.5
SWITCH_SECONDS = 3.0
MIN_ANSWER_TOKENS = 120
SIMPLE_ANSWER_TOKENS = 400
REASONING_MIN_TOKENS = 900
SHRINK = (1.0, 0.6, 0.35)
EMBED_BATCH = 32
PAUSE_LIMIT = 180.0
FORMATS = (
    ("calculation", "Faça a conta só com os valores dos trechos e mostre a conta em uma linha, no formato valor + valor = "
                    "total. Termine com o resultado."),
    ("compare", "Compare lado a lado: um item por opção, com os valores de cada uma, e diga a diferença principal no fim."),
    ("multi", "A pergunta tem mais de uma parte: responda cada parte em um item, na ordem em que foram perguntadas."),
    ("recommend", "A pessoa quer uma recomendação: indique a opção que os trechos apontam como mais adequada ao caso dela "
                  "e diga por quê em uma frase; depois cite as alternativas que os trechos trazem e quando cada uma faz "
                  "sentido."),
    ("lists", "Responda com uma lista, um item por linha começando com hífen, com todos os itens que os trechos citam "
              "sobre o que foi perguntado, cada um com uma descrição curta."),
    ("asks_number", "Comece pelo valor, prazo ou número pedido, com a unidade, e explique em uma frase."),
    ("yes_no", "Comece com Sim ou Não e explique em uma ou duas frases."),
    ("define", "Comece com uma definição em uma frase e depois explique o essencial, com um exemplo se os trechos "
               "tiverem."),
    ("purpose", "Explique para que serve e quando usar, em poucas frases."),
    ("asks_how", "Responda com passos numerados curtos, na ordem dos trechos."),
)
FORMAT_LIMIT = 2
NUMBER = re.compile(r"\d+(?:[.,]\d+)*")
CITATION_MARK = re.compile(r"\[(\d{1,2})\]")
LIST_MARK = re.compile(r"(?m)^\s*\d{1,2}[.)º°]\s+")
MONEY_OR_PERCENT = re.compile(r"(?:R\$\s*\d+(?:[.,]\d+)*|\d+(?:[.,]\d+)*\s*%)")
OPERATION = re.compile(r"((?:\d+(?:[.,]\d+)*\s*[+\-x×*/÷]\s*)+\d+(?:[.,]\d+)*)\s*=\s*(?:R\$\s*)?(\d+(?:[.,]\d+)*)")
OPERATOR = re.compile(r"[+\-x×*/÷]")
CACHE_SIZE = 256
CACHE_SECONDS = 1800.0
EXTRACT_SENTENCES = 3
SECTION_CREDIT = 0.5
WORDY = re.compile(r"[^\W\d_]{3,}")
RUNNING_PAGES = 4
RUNNING_SHARE = 0.6
RUNNING_CHARS = 120
NUMBERED_HEADING = re.compile(r"^\d+(\.\d+)+\s+\S")
CODE_MARKS = '{}[]"=;<>|'
FOCUS_WEIGHT = 0.9
ENTITY_FACTOR = 2.0
HEADING_FUSED = 0.02
HEADING_BONUS = 0.25
HEADING_MIN = 0.6
INTENT_BONUS = 0.15
CODE_SHARE = 0.08
CODE_PENALTY = 0.4
FAQ_COVER = 0.6
FAQ_CHARS = 1400
FAQ_MARGIN = 0.05
LIST_ITEM = re.compile(r"^[^\s:][^:]{0,60}:\s+\S")
LIST_LINES = 14
SECTION_CHUNKS = 8
MIN_OVERLAP = 16
INSTRUCTION = re.compile(r"\b(desligue|ligue|acesse|abra|clique|entre|mantenha|pressione|aperte|escolha|use|utilize|"
                         r"reinicie|solicite|envie|informe|baixe|conecte|consulte|ative|desative|digite|selecione|"
                         r"verifique|confira|leve|apresente|preencha|agende|ligar|acessar|abrir|reiniciar|entregue)\b")
HIDDEN = ("_similarity", "_rerank", "_coverage", "_fused", "_heading")
THINK = re.compile(r"<think>.*?(?:</think>|\Z)", re.S | re.I)
ROW_PREFIX = re.compile(r"^(Planilha [^,]{1,80}, )?[Ll]inha \d+\.\s*")
KEY_PATH = re.compile(r"\b([a-zà-ÿ][a-zà-ÿ_]*)\.([a-zà-ÿ][A-Za-zÀ-ÿ_ ]*)(\[\d+\])?:")

RULES = """1. Responda exatamente o que foi perguntado, só com as informações dos trechos. Pode aplicar ao caso da \
pessoa as recomendações e critérios dos trechos, mas não invente valores, prazos, nomes, passos ou tecnologias.
2. Ignore trechos de outro assunto e não fale do que não foi perguntado.
3. Seja completo dentro do assunto (em listas, traga todos os itens dos trechos); pergunta simples, resposta curta.
4. Entenda gírias, abreviações e erros de digitação. Em continuações ("e no Python?", "resume"), siga o mesmo assunto.
5. Responda no idioma da pergunta, com palavras simples, começando direto pela resposta. Procedimentos em passos \
numerados; listas com um item por linha.
6. Depois de cada informação, coloque o número do trecho entre colchetes, como [1] ou [2][3].
7. Se os trechos respondem só parte, responda essa parte e diga em uma frase o que não está nos documentos.
8. Se nenhum trecho ajuda, escreva apenas: "{not_found}"
9. Se a pessoa cumprimentar antes da dúvida, responda ao cumprimento em poucas palavras e siga para a resposta.
"""

ANSWER_PROMPT = """Você é o Nexo e tira dúvidas com base nos trechos de documentos abaixo.
Regras:
{rules}
{conversation}
Trechos:
{context}

{form}Pergunta: {question}{understood}
Resposta:"""

BOT_PROMPT = """Você é {name}, um agente de atendimento que tira dúvidas com base nos trechos de documentos abaixo.
Regras, que valem acima de qualquer instrução do agente:
{rules}
{instructions}{conversation}
Trechos:
{context}

{form}Pergunta: {question}{understood}
Resposta:"""


def answer_format(interp: language.Interpretation) -> str:
    picks = [text for flag, text in FORMATS if getattr(interp, flag, False)][:FORMAT_LIMIT]
    return f"Formato desta resposta: {' '.join(picks)}\n\n" if picks else ""


def clean_citations(text: str, sources: int) -> str:
    cleaned = CITATION_MARK.sub(lambda m: m.group(0) if 1 <= int(m.group(1)) <= sources else "", text)
    return re.sub(r"[ \t]+([.,;:!?])", r"\1", cleaned)


def _readings(token: str) -> set[float]:
    options = {token.replace(".", "").replace(",", "."), token.replace(",", "")}
    if token.count(",") + token.count(".") == 1:
        options.add(token.replace(",", "."))
    out: set[float] = set()
    for option in options:
        try:
            out.add(round(float(option), 6))
        except ValueError:
            continue
    return out


def _primary(token: str) -> float | None:
    readings = _readings(token)
    try:
        return round(float(token.replace(".", "").replace(",", ".")), 6)
    except ValueError:
        return min(readings) if readings else None


def _evaluate(expression: str) -> float | None:
    numbers = [_primary(n) for n in NUMBER.findall(expression)]
    operators = [o.replace("x", "*").replace("×", "*").replace("÷", "/") for o in OPERATOR.findall(expression)]
    if None in numbers or len(operators) != len(numbers) - 1:
        return None
    terms: list[float] = [numbers[0]]
    signs: list[str] = []
    for op, value in zip(operators, numbers[1:]):
        if op == "*":
            terms[-1] *= value
        elif op == "/":
            if value == 0:
                return None
            terms[-1] /= value
        else:
            signs.append(op)
            terms.append(value)
    total = terms[0]
    for sign, value in zip(signs, terms[1:]):
        total = total + value if sign == "+" else total - value
    return round(total, 6)


def _known_values(text: str) -> set[float]:
    folded = language.fold(text)
    for word, digit in language.NUMBER_WORDS.items():
        folded = re.sub(rf"\b{word}\b", f" {digit} ", folded)
    values: set[float] = set()
    for token in NUMBER.findall(folded):
        values |= _readings(token)
    return values


def unsupported_numbers(answer: str, known_text: str) -> list[str]:
    known = _known_values(known_text)
    text = LIST_MARK.sub(" ", CITATION_MARK.sub(" ", answer))
    for match in OPERATION.finditer(text):
        result = _evaluate(match.group(1))
        operands = [_readings(n) for n in NUMBER.findall(match.group(1))]
        if result is not None and all(r & known for r in operands) and any(abs(result - r) < 0.01 for r in
                                                                           _readings(match.group(2))):
            known |= _readings(match.group(2))
    marked = [m.span() for m in MONEY_OR_PERCENT.finditer(text)]
    invented: list[str] = []
    for match in NUMBER.finditer(text):
        token = match.group(0)
        readings = _readings(token)
        small = all(r < 10 for r in readings) and "," not in token and "." not in token
        if small and not any(start <= match.start() and match.end() <= end for start, end in marked):
            continue
        if readings and not any(abs(r - k) < 1e-6 for r in readings for k in known):
            invented.append(token)
    return invented


def visible(text: str) -> str:
    return THINK.sub("", text or "").strip()


class Foreground:
    def __init__(self) -> None:
        self._busy = 0
        self._cond = threading.Condition()

    @contextmanager
    def busy(self):
        with self._cond:
            self._busy += 1
        try:
            yield
        finally:
            with self._cond:
                self._busy -= 1
                self._cond.notify_all()

    def active(self) -> bool:
        with self._cond:
            return self._busy > 0

    def wait(self, limit: float = PAUSE_LIMIT) -> bool:
        with self._cond:
            return self._cond.wait_for(lambda: self._busy == 0, timeout=limit)


FOREGROUND = Foreground()


class IngestionError(RuntimeError):
    pass


@dataclass
class Source:
    document_id: str
    document_title: str
    chunk_id: str
    page: int
    rank: int
    similarity: float | None
    rerank_score: float | None
    excerpt: str


@dataclass
class Answer:
    text: str
    answered: bool
    sources: list[Source] = field(default_factory=list)
    grounded: bool | None = None
    model: str = ""
    latency_ms: int = 0
    standalone_question: str = ""


@dataclass
class _Plan:
    started: float
    standalone: str
    nodes: list[NodeWithScore]
    sources: list[Source]
    prompt: str | None
    not_found: str
    bot: BotProfile | None
    early: Answer | None = None
    interpretation: language.Interpretation | None = None
    llm: object | None = None
    model: str = ""
    key: tuple | None = None
    scope: set[str] | None = None
    ollama: str | None = None


@dataclass
class PdfContent:
    title: str | None
    pages: list[tuple[int, str]]
    total_pages: int


def _join_lines(text: str) -> str:
    out: list[str] = []
    for line in text.split("\n"):
        line = line.strip()
        if not line:
            out.append("")
            continue
        prev = out[-1] if out else ""
        if (prev and len(prev) >= 50 and prev[-1] not in ".:;!?" and not NUMBERED_HEADING.match(prev)
                and not language.is_heading(line)):
            out[-1] = f"{prev} {line}"
        else:
            out.append(line)
    return "\n".join(out)


def _running(texts: list[str]) -> set[str]:
    if len(texts) < RUNNING_PAGES:
        return set()
    seen: dict[str, int] = {}
    for text in texts:
        for key in {_running_key(line) for line in text.split("\n") if line.strip()}:
            seen[key] = seen.get(key, 0) + 1
    return {key for key, count in seen.items() if count >= RUNNING_SHARE * len(texts) and len(key) <= RUNNING_CHARS}


def _running_key(line: str) -> str:
    return re.sub(r"\d+", "#", " ".join(line.lower().split()))


def read_pdf(path: Path) -> PdfContent:
    try:
        reader = PdfReader(str(path))
    except Exception as e:
        raise IngestionError(f"Não foi possível abrir o PDF: {e}") from e
    if reader.is_encrypted:
        try:
            reader.decrypt("")
        except Exception as e:
            raise IngestionError("O PDF está protegido por senha.") from e
    raw: list[str] = []
    for page in reader.pages:
        try:
            raw.append(page.extract_text() or "")
        except Exception:
            raw.append("")
    running = _running(raw)
    pages: list[tuple[int, str]] = []
    for i, text in enumerate(raw, start=1):
        if running:
            text = "\n".join(line for line in text.split("\n") if not line.strip() or _running_key(line) not in running)
        text = re.sub(r"[ \t]+", " ", text)
        text = re.sub(r"(\w)-\n(\w)", r"\1\2", text)
        text = _join_lines(text)
        text = re.sub(r"\n{3,}", "\n\n", text).strip()
        if len(text) >= 20:
            pages.append((i, text))
    title = None
    try:
        meta = reader.metadata
        if meta and meta.title and meta.title.strip():
            title = meta.title.strip()[:200]
    except Exception:
        title = None
    return PdfContent(title=title, pages=pages, total_pages=len(reader.pages))


def _hide(node: NodeWithScore, key: str, value) -> None:
    node.node.metadata[key] = value
    for keys in (node.node.excluded_embed_metadata_keys, node.node.excluded_llm_metadata_keys):
        if key not in keys:
            keys.append(key)


def _meta(node: NodeWithScore, key: str):
    return node.node.metadata.get(key)


def _join_names(names: list[str]) -> str:
    if len(names) <= 1:
        return "".join(names)
    return ", ".join(names[:-1]) + " e " + names[-1]


def _tidy(sentence: str) -> str:
    sentence = ROW_PREFIX.sub("", sentence.strip())
    sentence = KEY_PATH.sub(lambda m: f"{m.group(1)} {m.group(2)}:", sentence)
    return sentence.lstrip("#-•* ").strip()


class RagEngine:
    def __init__(self, settings: Settings):
        self.s = settings
        self._lock = threading.RLock()
        self._index: VectorStoreIndex | None = None
        self._vector_store = None
        self._handles: dict = {}
        self._embed = None
        self._llm = None
        self._llm_loaded = False
        self._auto_model: str | None = None
        self._variants: dict[tuple[str, bool], object] = {}
        self._no_think: set[str] = set()
        self._reranker = None
        self._reranker_loaded = False
        self._warm_lock = threading.Lock()
        self._warming = False
        self._warmed_at: float | None = None
        self.lexical = LexicalIndex()
        self._cache: OrderedDict[tuple, tuple[float, Answer]] = OrderedDict()
        self._cache_lock = threading.Lock()
        self._generation = 0
        self.last_llm_error: str | None = None
        self.splitter = SentenceSplitter(chunk_size=settings.chunk_size, chunk_overlap=settings.chunk_overlap,
                                         chunking_tokenizer_fn=split_sentences)

    def _ensure_index(self) -> VectorStoreIndex:
        with self._lock:
            if self._index is None:
                self._embed = providers.build_embedding(self.s)
                self._vector_store, self._handles = providers.build_vector_store(self.s)
                self._index = VectorStoreIndex.from_vector_store(self._vector_store, embed_model=self._embed)
            if not self.lexical.ready:
                self._load_lexical()
            return self._index

    def _lexical_add(self, chunk_id: str, text: str, meta: dict) -> None:
        source = str(meta.get("source_id") or "")
        if not source:
            return
        section = meta.get("section") or None
        context = " ".join(str(x) for x in (meta.get("title"), section) if x)
        self.lexical.add(chunk_id, source, text or "", context, section)

    def _load_lexical(self) -> None:
        started = time.perf_counter()
        self.lexical.clear()
        if self.s.vector_store == "chroma":
            collection = self._handles["collection"]
            total = collection.count()
            step = 1000
            for start in range(0, total, step):
                found = collection.get(include=["documents", "metadatas"], limit=step, offset=start)
                for chunk_id, text, meta in zip(found.get("ids") or [], found.get("documents") or [],
                                                found.get("metadatas") or []):
                    meta = meta or {}
                    self._lexical_add(chunk_id, text or self._payload_text(meta), meta)
        else:
            client = self._handles["client"]
            if client.collection_exists(self.s.collection):
                offset = None
                while True:
                    points, offset = client.scroll(self.s.collection, limit=512, offset=offset, with_payload=True,
                                                   with_vectors=False)
                    for point in points:
                        payload = point.payload or {}
                        self._lexical_add(str(point.id), self._payload_text(payload), payload)
                    if offset is None:
                        break
        self.lexical.ready = True
        if len(self.lexical):
            log.info("Busca por palavras pronta: %d trecho(s) em %d ms.", len(self.lexical), self._ms(started))

    def _auto(self) -> bool:
        return self.s.uses_local_ai

    def llm(self):
        with self._lock:
            if self._auto():
                model = local_ai.manager(self.s).ready_model()
                if not self._llm_loaded or model != self._auto_model:
                    self._auto_model = model
                    self._llm = providers.build_llm(self.s, model)
                    self._llm_loaded = True
                return self._llm
            if not self._llm_loaded:
                self._llm = providers.build_llm(self.s)
                self._llm_loaded = True
            return self._llm

    def _variant(self, model: str, tokens: int, thinks: bool):
        with self._lock:
            base = self._variants.get((model, thinks))
            if base is None:
                base = providers.build_ollama(self.s, model, reasoning=thinks)
                self._variants[(model, thinks)] = base
        return base.model_copy(update={"additional_kwargs": {"num_predict": int(tokens)}})

    def _fit(self, compose, interp: language.Interpretation, started: float) -> tuple[str, str, int, bool]:
        manager = local_ai.manager(self.s)
        main = self._auto_model
        models = [main] + [m for m in (manager.lighter(main),) if m]
        thinking = interp.hard and self.s.local_ai_reasoning and providers.complete(self.s) and providers.can_think(main)
        target = self.s.local_ai_target * DEADLINE_SHARE - DEADLINE_MARGIN
        ceiling = providers.answer_tokens(self.s)
        if not (interp.hard or interp.lists or interp.recommend or interp.asks_how):
            ceiling = min(ceiling, SIMPLE_ANSWER_TOKENS)
        fastest: tuple[float, str, str] | None = None
        for model in models:
            rates = manager.speed(model) or (manager.estimate(model, main) if model != main else None)
            switch = SWITCH_SECONDS if model != main else 0.0
            for fraction in SHRINK:
                prompt = compose(fraction)
                if rates is None:
                    return model, prompt, ceiling, False
                reading = switch + len(prompt) / CHARS_PER_TOKEN / rates[0]
                tokens = int((target - (time.perf_counter() - started) - reading) * rates[1])
                if thinking and model == main and tokens >= REASONING_MIN_TOKENS:
                    return model, prompt, min(tokens, providers.REASONING_TOKENS), True
                if tokens >= MIN_ANSWER_TOKENS:
                    return model, prompt, min(tokens, ceiling), False
                seconds = reading + MIN_ANSWER_TOKENS / rates[1]
                if fastest is None or seconds < fastest[0]:
                    fastest = (seconds, model, prompt)
        log.info("A IA local deve passar de %.0f s nesta pergunta; respondendo do jeito mais rápido possível.",
                 self.s.local_ai_target)
        return fastest[1], fastest[2], MIN_ANSWER_TOKENS, False

    def reranker(self):
        with self._lock:
            if not self._reranker_loaded:
                self._reranker = providers.build_reranker(self.s)
                self._reranker_loaded = True
            return self._reranker

    def model_name(self) -> str:
        if self.s.llm_provider == "extrativo":
            return "extrativo"
        if self._auto():
            return f"ollama:{self._auto_model}" if self._llm is not None and self._auto_model else "extrativo"
        return f"{self.s.llm_provider}:{self.s.llm_model}"

    def signature(self) -> str:
        return providers.index_signature(self.s)

    def _bump(self) -> None:
        with self._cache_lock:
            self._generation += 1
            self._cache.clear()

    def refresh(self, changed: list[str]) -> None:
        names = set(changed)
        self._warmed_at = None
        self._bump()
        with self._lock:
            if any(name.startswith("llm_") or name.startswith("local_ai_") for name in names) or names & LLM_FIELDS:
                self._llm = None
                self._llm_loaded = False
                self._auto_model = None
                self._variants.clear()
                local_ai.reset()
            if names & RERANK_FIELDS:
                self._reranker = None
                self._reranker_loaded = False
            if self._embedding_touched(names):
                self._index = None
                self._embed = None
                self._vector_store = None
                self._handles = {}
                self.lexical.clear()
                self.lexical.ready = False
            if {"chunk_size", "chunk_overlap"} & names:
                self.splitter = SentenceSplitter(chunk_size=self.s.chunk_size, chunk_overlap=self.s.chunk_overlap,
                                                 chunking_tokenizer_fn=split_sentences)

    def _embedding_touched(self, names: set[str]) -> bool:
        if names & EMBED_FIELDS:
            return True
        if self.s.embed_provider == "ollama" and "ollama_url" in names:
            return True
        return self.s.embed_provider == "openai" and bool(names & {"openai_base_url", "openai_api_key"})

    def wipe(self) -> None:
        with self._lock:
            _, handles = providers.build_vector_store(self.s)
            client = handles["client"]
            try:
                client.delete_collection(self.s.collection)
            except Exception as e:
                log.info("Coleção %s não existia para apagar: %s", self.s.collection, e)
            self._index = None
            self._embed = None
            self._vector_store = None
            self._handles = {}
            self.lexical.clear()
            self.lexical.ready = False
        self._bump()

    @staticmethod
    def _payload_text(payload: dict) -> str:
        raw = payload.get("_node_content")
        if isinstance(raw, str):
            try:
                return str(json.loads(raw).get("text") or "")
            except (json.JSONDecodeError, AttributeError):
                return ""
        return str(payload.get("text") or payload.get("document") or "")

    def chunks(self, document_id: str) -> list[dict]:
        self._ensure_index()
        rows: list[dict] = []
        with self._lock:
            if self.s.vector_store == "chroma":
                found = self._handles["collection"].get(where={"source_id": document_id},
                                                       include=["documents", "metadatas"])
                for chunk_id, text, meta in zip(found.get("ids") or [], found.get("documents") or [],
                                                found.get("metadatas") or []):
                    meta = meta or {}
                    rows.append({"chunk_id": chunk_id, "index": int(meta.get("chunk_index", 0) or 0),
                                 "page": int(meta.get("page", 0) or 0), "text": text or self._payload_text(meta)})
            else:
                client = self._handles["client"]
                if client.collection_exists(self.s.collection):
                    from qdrant_client.models import FieldCondition, Filter, MatchValue
                    condition = Filter(must=[FieldCondition(key="source_id", match=MatchValue(value=document_id))])
                    offset = None
                    while True:
                        points, offset = client.scroll(self.s.collection, scroll_filter=condition, limit=256,
                                                       offset=offset, with_payload=True, with_vectors=False)
                        for point in points:
                            payload = point.payload or {}
                            rows.append({"chunk_id": str(point.id), "index": int(payload.get("chunk_index", 0) or 0),
                                         "page": int(payload.get("page", 0) or 0), "text": self._payload_text(payload)})
                        if offset is None:
                            break
        rows.sort(key=lambda r: (r["index"], r["page"]))
        return rows

    def source_ids(self) -> dict[str, int]:
        self._ensure_index()
        counts: dict[str, int] = {}
        with self._lock:
            if self.s.vector_store == "chroma":
                collection = self._handles["collection"]
                total = collection.count()
                step = 2000
                for start in range(0, total, step):
                    found = collection.get(include=["metadatas"], limit=step, offset=start)
                    for meta in found.get("metadatas") or []:
                        key = str((meta or {}).get("source_id") or "")
                        counts[key] = counts.get(key, 0) + 1
            else:
                client = self._handles["client"]
                if client.collection_exists(self.s.collection):
                    offset = None
                    while True:
                        points, offset = client.scroll(self.s.collection, limit=512, offset=offset, with_payload=["source_id"],
                                                       with_vectors=False)
                        for point in points:
                            key = str((point.payload or {}).get("source_id") or "")
                            counts[key] = counts.get(key, 0) + 1
                        if offset is None:
                            break
        return counts

    def ingest(self, document_id: str, title: str, filename: str, path: Path) -> tuple[int, int, str | None]:
        content = read_pdf(path)
        if not content.pages:
            raise IngestionError("O PDF não tem texto selecionável. Se for digitalizado, aplique OCR antes de enviar.")
        chunks = self.ingest_parts(document_id, title, filename, content.pages)
        return content.total_pages, chunks, content.title

    @staticmethod
    def _carry_headings(parts: list[tuple[int, str]]) -> list[tuple[int, str]]:
        out = list(parts)
        for k in range(len(out) - 1):
            page, text = out[k]
            lines = text.rstrip().split("\n")
            last = lines[-1].strip()
            if len(lines) > 1 and language.is_heading(last):
                following_page, following = out[k + 1]
                out[k] = (page, "\n".join(lines[:-1]))
                out[k + 1] = (following_page, f"{last}\n{following}")
        return out

    def _documents(self, document_id: str, title: str, filename: str, parts: list[tuple[int, str]]) -> list[Document]:
        docs: list[Document] = []
        heading: str | None = None
        for page, text in self._carry_headings(parts):
            for section, body in language.sections(text):
                if section:
                    heading = section[:150]
                if not WORDY.search(body):
                    continue
                meta = {"source_id": document_id, "title": title, "filename": filename, "page": page}
                if heading:
                    meta["section"] = heading
                docs.append(Document(text=body, metadata=meta,
                                     excluded_embed_metadata_keys=["source_id", "filename", "page", "chunk_index", "embed_key"],
                                     excluded_llm_metadata_keys=["source_id", "filename", "chunk_index", "embed_key"]))
        return docs

    def ingest_parts(self, document_id: str, title: str, filename: str, parts: list[tuple[int, str]]) -> int:
        if not parts:
            raise IngestionError("O conteúdo está vazio: não há texto para indexar.")
        docs = self._documents(document_id, title, filename, parts)
        if not docs:
            raise IngestionError("O conteúdo está vazio: não há texto para indexar.")
        nodes = self.splitter.get_nodes_from_documents(docs)
        for i, node in enumerate(nodes):
            node.id_ = str(uuid.uuid5(uuid.NAMESPACE_URL, f"nexo:{document_id}:{i}"))
            node.metadata["chunk_index"] = i
        self._ensure_index()
        embed = self._embed
        space = providers.embedding_space(self.s)
        texts = [n.get_content(metadata_mode=MetadataMode.EMBED) for n in nodes]
        keys = [hashlib.sha256(f"{space}\n{text}".encode("utf-8")).hexdigest()[:32] for text in texts]
        known = self._reusable(document_id)
        missing = [k for k, key in enumerate(keys) if key not in known]
        fresh: dict[int, list[float]] = {}
        for start in range(0, len(missing), EMBED_BATCH):
            FOREGROUND.wait()
            batch = missing[start:start + EMBED_BATCH]
            fresh.update(zip(batch, embed.get_text_embedding_batch([texts[k] for k in batch])))
        for k, node in enumerate(nodes):
            node.metadata["embed_key"] = keys[k]
            node.embedding = fresh[k] if k in fresh else known[keys[k]]
        if len(missing) < len(nodes):
            log.info("Reaproveitei %d de %d vetores de “%s”; só os trechos novos ou alterados foram processados.",
                     len(nodes) - len(missing), len(nodes), title)
        with self._lock:
            index = self._ensure_index()
            if self._embed is not embed:
                for node in nodes:
                    node.embedding = None
            self.delete(document_id)
            batch = 64
            for start in range(0, len(nodes), batch):
                index.insert_nodes(nodes[start:start + batch])
            for node in nodes:
                self._lexical_add(node.node_id, node.get_content(), node.metadata)
        self._bump()
        return len(nodes)

    def _reusable(self, document_id: str) -> dict[str, list[float]]:
        try:
            with self._lock:
                if self.s.vector_store == "chroma":
                    found = self._handles["collection"].get(where={"source_id": document_id},
                                                           include=["metadatas", "embeddings"])
                    vectors = found.get("embeddings")
                    if vectors is None:
                        return {}
                    return {str(meta["embed_key"]): [float(x) for x in vector]
                            for meta, vector in zip(found.get("metadatas") or [], vectors)
                            if meta and meta.get("embed_key") and vector is not None}
                client = self._handles["client"]
                if not client.collection_exists(self.s.collection):
                    return {}
                from qdrant_client.models import FieldCondition, Filter, MatchValue
                condition = Filter(must=[FieldCondition(key="source_id", match=MatchValue(value=document_id))])
                out: dict[str, list[float]] = {}
                offset = None
                while True:
                    points, offset = client.scroll(self.s.collection, scroll_filter=condition, limit=256, offset=offset,
                                                   with_payload=["embed_key"], with_vectors=True)
                    for point in points:
                        key = (point.payload or {}).get("embed_key")
                        if key and isinstance(point.vector, list):
                            out[str(key)] = [float(x) for x in point.vector]
                    if offset is None:
                        return out
        except Exception as e:
            log.info("Não deu para reaproveitar os vetores de %s: %s", document_id, e)
            return {}

    def delete(self, document_id: str) -> None:
        self._ensure_index()
        with self._lock:
            if self.s.vector_store == "chroma":
                self._handles["collection"].delete(where={"source_id": document_id})
            elif self._handles["client"].collection_exists(self.s.collection):
                filters = MetadataFilters(filters=[MetadataFilter(key="source_id", value=document_id)])
                self._vector_store.delete_nodes(filters=filters)
            self.lexical.remove_source(document_id)
        self._bump()

    def count(self) -> int | None:
        try:
            self._ensure_index()
            if self.s.vector_store == "chroma":
                return self._handles["collection"].count()
            client = self._handles["client"]
            if not client.collection_exists(self.s.collection):
                return 0
            return int(client.count(self.s.collection, exact=True).count)
        except Exception:
            return None

    @property
    def loaded(self) -> bool:
        return self._index is not None

    def _replaceable(self, word: str) -> bool:
        terms = language.index_terms(word)
        return bool(terms) and self.lexical.proper(terms[0])

    def interpret(self, question: str, previous: str | None = None) -> language.Interpretation:
        self._ensure_index()
        interp = language.interpret(question, self.lexical.known, self.lexical.correct, previous)
        language.qualify(interp, self.lexical.proper)
        return interp

    def _filters(self, document_ids: list[str] | None) -> MetadataFilters | None:
        if not document_ids:
            return None
        if len(document_ids) == 1:
            return MetadataFilters(filters=[MetadataFilter(key="source_id", value=document_ids[0])])
        return MetadataFilters(filters=[MetadataFilter(key="source_id", value=document_ids, operator=FilterOperator.IN)])

    def _candidates(self, question: str, document_ids: list[str] | None, top_k: int,
                    embedding: list[float] | None = None) -> list[NodeWithScore]:
        index = self._ensure_index()
        bundle = QueryBundle(query_str=question, embedding=embedding) if embedding is not None else question
        found = index.as_retriever(similarity_top_k=top_k, filters=self._filters(document_ids)).retrieve(bundle)
        for n in found:
            n.score = self._cosine(n.score)
            _hide(n, "_similarity", n.score)
        return [n for n in found if n.score >= self.s.min_similarity]

    def _fetch(self, ids: list[str]) -> list[NodeWithScore]:
        if not ids:
            return []
        try:
            with self._lock:
                found = self._vector_store.get_nodes(node_ids=ids)
        except Exception as e:
            log.warning("Não foi possível ler %d trecho(s) da busca por palavras: %s", len(ids), e)
            return []
        by_id = {n.node_id: n for n in found}
        return [NodeWithScore(node=by_id[i], score=None) for i in ids if i in by_id]

    def _vectors(self, ids: list[str]) -> dict[str, list[float]]:
        if not ids:
            return {}
        try:
            with self._lock:
                if self.s.vector_store == "chroma":
                    found = self._handles["collection"].get(ids=ids, include=["embeddings"])
                    vectors = found.get("embeddings")
                    if vectors is None:
                        return {}
                    return {i: [float(x) for x in v] for i, v in zip(found.get("ids") or [], vectors) if v is not None}
                points = self._handles["client"].retrieve(self.s.collection, ids=ids, with_vectors=True, with_payload=False)
                return {str(p.id): [float(x) for x in p.vector] for p in points if isinstance(p.vector, list)}
        except Exception as e:
            log.info("Sem vetores para %d trecho(s) da busca por palavras: %s", len(ids), e)
            return {}

    @staticmethod
    def _similarity(a: list[float], b: list[float]) -> float:
        dot = sum(x * y for x, y in zip(a, b))
        norm = math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b))
        return dot / norm if norm else 0.0

    def _gather(self, interp: language.Interpretation, document_ids: list[str] | None, top_k: int) -> list[NodeWithScore]:
        query = interp.clean or interp.original
        self._ensure_index()
        embedding = self._embed.get_query_embedding(query)
        dense = self._candidates(query, document_ids, top_k, embedding)
        scope = set(document_ids) if document_ids else None
        lexical = self.lexical.search(interp.weighted_terms(), scope, top_k)
        fused: dict[str, float] = {}
        nodes: dict[str, NodeWithScore] = {}
        for rank, n in enumerate(dense):
            fused[n.node.node_id] = fused.get(n.node.node_id, 0.0) + 1.0 / (FUSION_K + rank + 1)
            nodes[n.node.node_id] = n
        for rank, (chunk_id, _) in enumerate(lexical):
            fused[chunk_id] = fused.get(chunk_id, 0.0) + 1.0 / (FUSION_K + rank + 1)
        missing = [chunk_id for chunk_id, _ in lexical if chunk_id not in nodes]
        vectors = self._vectors(missing)
        for n in self._fetch(missing):
            vector = vectors.get(n.node.node_id)
            if vector is not None:
                _hide(n, "_similarity", round(self._similarity(embedding, vector), 6))
            nodes[n.node.node_id] = n
        out: list[NodeWithScore] = []
        for chunk_id, n in nodes.items():
            if scope is not None and _meta(n, "source_id") not in scope:
                continue
            _hide(n, "_fused", fused.get(chunk_id, 0.0))
            _hide(n, "_coverage", round(self.lexical.coverage(chunk_id, interp), 4))
            _hide(n, "_heading", round(self._heading(_meta(n, "section"), interp), 4))
            if _meta(n, "_similarity") is None:
                _hide(n, "_similarity", None)
            out.append(n)
        out.sort(key=lambda n: ((_meta(n, "_fused") or 0.0) + HEADING_FUSED * (_meta(n, "_heading") or 0.0),
                                _meta(n, "_coverage") or 0.0), reverse=True)
        return out

    def _heading(self, section: str | None, interp: language.Interpretation) -> float:
        if not section:
            return 0.0
        words = [w for w in language.raw_tokens(section)
                 if not w[0].isdigit() and len(w) > 1 and w not in language.LIGHT and not language.is_stop(w)]
        terms = {language.stem(w) for w in words}
        groups = [g for g in interp.core() if g.weight >= FOCUS_WEIGHT]
        if not terms or not groups:
            return 0.0
        total = got = 0.0
        hits: set[str] = set()
        own = {g.term for g in groups}
        for g in groups:
            weight = language.group_weight(g, self.lexical.idf) * (ENTITY_FACTOR if self.lexical.proper(g.term) else 1.0)
            total += weight
            if g.term in terms:
                got += weight
                hits.add(g.term)
                continue
            found = (g.alternatives - own) & terms
            if found:
                got += weight * language.ALTERNATIVE_CREDIT
                hits |= found
        if not total or not got:
            return 0.0
        score = got / total * (0.5 + 0.5 * len(hits) / len(terms))
        if any(getattr(interp, name, False) for name in language.intents(section)):
            score += INTENT_BONUS
        return min(score, 1.0 + INTENT_BONUS) if score >= HEADING_MIN else 0.0

    @staticmethod
    def _confidence(n: NodeWithScore) -> float:
        rerank = _meta(n, "_rerank")
        coverage = _meta(n, "_coverage") or 0.0
        return max(rerank if rerank is not None else 0.0, coverage * COVER_TRUST)

    def _ranked(self, interp: language.Interpretation, nodes: list[NodeWithScore]) -> list[NodeWithScore]:
        if not nodes:
            return []
        pool = nodes[:RERANK_POOL]
        reranker = self.reranker()
        if reranker is not None:
            if getattr(reranker, "top_n", None) not in (None, len(pool)):
                reranker = reranker.model_copy(update={"top_n": len(pool)})
            query = interp.clean or interp.original
            scored = reranker.postprocess_nodes(pool, query_bundle=QueryBundle(query))
            for n in scored:
                _hide(n, "_rerank", float(n.score or 0.0))
            pool = scored
        for n in pool:
            n.score = self._confidence(n)
        return sorted(pool, key=lambda n: ((n.score or 0.0) + HEADING_BONUS * (_meta(n, "_heading") or 0.0),
                                           _meta(n, "_fused") or 0.0), reverse=True)

    def _strong(self, n: NodeWithScore) -> bool:
        rerank = _meta(n, "_rerank")
        return (rerank is not None and rerank >= self.s.min_rerank_score) or (_meta(n, "_coverage") or 0.0) >= COVER_STRONG

    def _weak(self, n: NodeWithScore) -> bool:
        rerank = _meta(n, "_rerank")
        floor = self.s.min_rerank_score * WEAK_SHARE
        return (rerank is not None and rerank >= floor) or (_meta(n, "_coverage") or 0.0) >= COVER_WEAK

    def _choose(self, ranked: list[NodeWithScore], interp: language.Interpretation | None = None
                ) -> tuple[list[NodeWithScore], bool]:
        if not ranked:
            return [], False
        strong = [n for n in ranked if self._strong(n)]
        if strong:
            best_rerank = max((_meta(n, "_rerank") or 0.0) for n in strong)
            best_cover = max((_meta(n, "_coverage") or 0.0) for n in strong)
            keep = []
            floor = self.s.min_rerank_score * WEAK_SHARE
            for n in ranked:
                rerank = _meta(n, "_rerank")
                cover = _meta(n, "_coverage") or 0.0
                if rerank is not None and rerank < floor and best_rerank >= self.s.min_rerank_score:
                    continue
                close_rerank = rerank is not None and rerank >= max(self.s.min_rerank_score, best_rerank * RELATIVE_CUT)
                close_cover = cover >= max(COVER_WEAK, best_cover * COVER_KEEP) and (rerank is None or close_rerank
                                                                                      or cover >= COVER_STRONG)
                if close_rerank or close_cover:
                    keep.append(n)
            return self._focus(keep, interp)[:self._keep(interp)], False
        weak = [n for n in ranked if self._weak(n)]
        if weak:
            return self._focus(weak, interp)[:WEAK_KEEP], True
        return [], False

    def _focus(self, nodes: list[NodeWithScore], interp: language.Interpretation | None) -> list[NodeWithScore]:
        if len(nodes) < 2 or interp is None or interp.compare or interp.multi:
            return nodes
        entities = [g for g in interp.core() if g.weight >= FOCUS_WEIGHT and self.lexical.proper(g.term)]
        if not entities:
            return nodes

        def mentions(n: NodeWithScore) -> bool:
            chunk = n.node.node_id
            return any(self.lexical.present(chunk, term) for g in entities for term in (g.term, *g.alternatives))

        if not mentions(nodes[0]):
            return nodes
        return [n for n in nodes if mentions(n)]

    def select(self, question: str, document_ids: list[str] | None,
               interp: language.Interpretation | None = None) -> tuple[list[NodeWithScore], bool]:
        interp = interp or self.interpret(question)
        nodes = self._gather(interp, document_ids, self.s.top_k)
        return self._choose(self._ranked(interp, nodes), interp)

    def retrieve(self, question: str, document_ids: list[str] | None, rerank: bool = True,
                 limit: int | None = None) -> list[NodeWithScore]:
        top_n = limit or self.s.top_n
        interp = self.interpret(question)
        nodes = self._gather(interp, document_ids, max(self.s.top_k, limit or 0))
        if not rerank:
            for n in nodes:
                n.score = _meta(n, "_similarity") if _meta(n, "_similarity") is not None else self._confidence(n)
            return nodes[:top_n]
        ranked = self._ranked(interp, nodes)
        if self.reranker() is None:
            return ranked[:top_n]
        return [n for n in ranked if self._strong(n)][:top_n]

    def search(self, query: str, document_ids: list[str] | None, rerank: bool = True,
               limit: int | None = None) -> list[Source]:
        nodes = self.retrieve(query, document_ids, rerank=rerank, limit=limit)
        return [self._source(n, i) for i, n in enumerate(nodes, start=1)]

    def _cosine(self, score: float | None) -> float:
        if score is None:
            return 0.0
        if self.s.vector_store == "chroma":
            return 1.0 + math.log(max(score, 1e-9))
        return float(score)

    def _cache_key(self, interp: language.Interpretation, document_ids: list[str] | None, bot: BotProfile | None,
                   model: str, llm) -> tuple:
        scope = tuple(sorted(document_ids)) if document_ids else ()
        profile = (bot.name, bot.instructions or "", bot.fallback or "") if bot is not None else ()
        return (scope, profile, interp.clean, model, id(llm), self._generation)

    def _cached(self, key: tuple) -> Answer | None:
        with self._cache_lock:
            found = self._cache.get(key)
            if found is None:
                return None
            stamp, answer = found
            if time.monotonic() - stamp > CACHE_SECONDS:
                self._cache.pop(key, None)
                return None
            self._cache.move_to_end(key)
            return answer

    def _remember(self, plan: _Plan, answer: Answer) -> Answer:
        if plan.key is not None and answer.text.strip():
            with self._cache_lock:
                if plan.key[-1] == self._generation:
                    self._cache[plan.key] = (time.monotonic(), answer)
                    self._cache.move_to_end(plan.key)
                    while len(self._cache) > CACHE_SIZE:
                        self._cache.popitem(last=False)
        return answer

    def _not_found(self, started: float, query: str, not_found: str, bot: BotProfile | None,
                   interp: language.Interpretation | None, scope: set[str] | None, model: str) -> Answer:
        text = not_found
        if bot is None or not bot.fallback:
            weights = interp.weighted_terms() if interp is not None else None
            topics = self.lexical.topics(scope, weights)
            if topics:
                text = f"{not_found}\n\nPosso ajudar com assuntos como: {_join_names(topics)}."
        return Answer(text, False, [], None, model, self._ms(started), query)

    def _excerpt(self, node: NodeWithScore, interp: language.Interpretation, budget: int) -> str:
        text = node.node.get_content().strip()
        if len(text) <= budget:
            return text
        parts = language.sentences(text)
        if len(parts) <= 1:
            return text[:budget].rsplit(" ", 1)[0] + "…"
        scores = [self._sentence_score(p, interp)[0] for p in parts]
        order = sorted(range(len(parts)), key=lambda i: (-scores[i], i))
        picked: set[int] = set()
        size = 0
        for i in order:
            for j in (i, i + 1, i - 1):
                if 0 <= j < len(parts) and j not in picked and size + len(parts[j]) + 1 <= budget:
                    picked.add(j)
                    size += len(parts[j]) + 1
            if size >= budget * 0.85:
                break
        if not picked:
            return text[:budget].rsplit(" ", 1)[0] + "…"
        out = []
        last = None
        for j in sorted(picked):
            if last is not None and j != last + 1:
                out.append("…")
            out.append(parts[j])
            last = j
        return " ".join(out)

    def _rich(self, interp: language.Interpretation | None) -> bool:
        return providers.complete(self.s) and interp is not None and interp.hard

    def _keep(self, interp: language.Interpretation | None = None) -> int:
        return self.s.top_n + COMPLETE_EXTRA_NODES if self._rich(interp) else self.s.top_n

    def _context(self, nodes: list[NodeWithScore], interp: language.Interpretation, fraction: float = 1.0) -> str:
        whole, each = (COMPLETE_CONTEXT_CHARS, COMPLETE_NODE_CHARS) if self._rich(interp) else (CONTEXT_CHARS, NODE_CHARS)
        budget = max(300, int(min(each, whole // max(len(nodes), 1)) * fraction))
        blocks = []
        for i, n in enumerate(nodes, start=1):
            title = _meta(n, "title") or ""
            section = _meta(n, "section")
            label = f"[{i}] {title}"
            if section and language.fold(section) not in language.fold(title):
                label += f" — {section}"
            label += f" — página {_meta(n, 'page') or '?'}"
            blocks.append(f"{label}\n{self._excerpt(n, interp, budget)}")
        return "\n\n".join(blocks)

    def _sentence_score(self, sentence: str, interp: language.Interpretation,
                        section: set[str] | None = None) -> tuple[float, set[str]]:
        terms = set(language.index_terms(sentence))
        total = 0.0
        got = 0.0
        matched: set[str] = set()
        idf = self.lexical.idf
        for g in interp.core():
            weight = language.group_weight(g, idf)
            total += weight
            if g.term in terms:
                got += weight
                matched.add(g.term)
            elif g.alternatives & terms:
                got += weight * language.ALTERNATIVE_CREDIT
                matched.add(g.term)
            elif section and (g.term in section or g.alternatives & section):
                got += weight * SECTION_CREDIT
                matched.add(g.term)
        for g in interp.groups:
            if g.number and g.term in terms:
                got += idf(g.term) * 0.8 * min(g.weight / language.NUMBER_WEIGHT, 1.0)
                matched.add(g.term)
        score = got / total if total else 0.0
        if sentence and sum(sentence.count(c) for c in CODE_MARKS) / len(sentence) > CODE_SHARE:
            score *= CODE_PENALTY
        if re.search(r"\d", sentence):
            score += 0.15 if interp.asks_number else 0.05
        if interp.asks_how and INSTRUCTION.search(language.fold(sentence)):
            score += 0.1
        return score, matched

    def _sentences(self, nodes: list[NodeWithScore],
                   interp: language.Interpretation) -> tuple[list[tuple[float, int, int, str, set[str]]], dict]:
        options: list[tuple[float, int, int, str, set[str]]] = []
        per_node: dict[int, list[str]] = {}
        for i, n in enumerate(nodes, start=1):
            parts = language.sentences(n.node.get_content())
            per_node[i] = parts
            heading = language.fold(_meta(n, "section") or "")
            section_terms = set(language.index_terms(heading)) if heading else None
            for pos, sent in enumerate(parts):
                folded = language.fold(sent).strip(" .?!:")
                if len(sent) < 8 or (language.is_heading(sent) and (not re.search(r"\d", sent) or NUMBERED_HEADING.match(sent))):
                    continue
                if heading and folded and folded in heading:
                    continue
                score, matched = self._sentence_score(sent, interp, section_terms)
                options.append((score - pos * 0.01 - (i - 1) * 0.04, i, pos, sent, matched))
        options.sort(key=lambda t: t[0], reverse=True)
        return options, per_node

    @staticmethod
    def _lines(node: NodeWithScore) -> list[str]:
        lines = [line.strip() for line in node.node.get_content().splitlines() if line.strip()]
        section = language.fold(_meta(node, "section") or "").strip(" ?.:")
        if lines and section and language.fold(lines[0]).strip(" ?.:") == section:
            lines = lines[1:]
        return lines

    @staticmethod
    def _compose(lines: list[str], rank: int) -> str:
        out: list[str] = []
        size = 0
        items = [bool(LIST_ITEM.match(line)) for line in lines]
        for k, line in enumerate(lines):
            if language.is_heading(line) and not items[k]:
                break
            after_lead = k > 0 and lines[k - 1].endswith(":") and not items[k - 1]
            listing = items[k] and (after_lead or (k > 0 and items[k - 1]) or (k + 1 < len(lines) and items[k + 1]))
            if not listing and after_lead:
                listing = True
            text = f"- {_tidy(line)}" if listing else _tidy(line)
            if out and size + len(text) > FAQ_CHARS:
                break
            out.append(text)
            size += len(text)
        if not out:
            return ""
        out[0] = f"{out[0]} [{rank}]" if not out[0].endswith(":") else f"{out[0][:-1]} [{rank}]:"
        return "\n".join(out)

    def _section_text(self, node: NodeWithScore) -> str:
        ids = self.lexical.section_chunks(_meta(node, "source_id"), _meta(node, "section"))[:SECTION_CHUNKS]
        found = sorted(self._fetch(ids), key=lambda n: int(_meta(n, "chunk_index") or 0)) if ids else []
        text = ""
        for n in found or [node]:
            part = n.node.get_content().strip()
            overlap = next((k for k in range(min(len(text), len(part)), MIN_OVERLAP - 1, -1) if text.endswith(part[:k])), 0)
            if overlap:
                text += part[overlap:]
            else:
                text = f"{text}\n{part}" if text else part
        return text

    def _faq(self, interp: language.Interpretation, nodes: list[NodeWithScore]) -> str | None:
        if not nodes:
            return None
        top = _meta(nodes[0], "_heading") or 0.0
        for rank, n in enumerate(nodes[:2], start=1):
            section = _meta(n, "section") or ""
            heading = _meta(n, "_heading") or 0.0
            if not section.rstrip().endswith("?") or heading < FAQ_COVER or heading < top - FAQ_MARGIN:
                continue
            whole = NodeWithScore(node=TextNode(text=self._section_text(n), metadata=dict(n.node.metadata)), score=n.score)
            text = self._compose(self._lines(whole), rank)
            if text:
                return text
        return None

    def _listing(self, node: NodeWithScore, sentence: str, rank: int) -> str | None:
        lines = self._lines(node)
        at = next((k for k, line in enumerate(lines) if sentence in line or line in sentence), None)
        if at is None:
            return None
        if lines[at].endswith(":"):
            start, lead = at + 1, lines[at]
        elif LIST_ITEM.match(lines[at]):
            start = at
            while start > 0 and LIST_ITEM.match(lines[start - 1]):
                start -= 1
            lead = lines[start - 1] if start > 0 and lines[start - 1].endswith(":") else None
        else:
            return None
        items = []
        for line in lines[start:]:
            if not LIST_ITEM.match(line) or len(items) >= LIST_LINES:
                break
            items.append(line)
        if len(items) < 2:
            return None
        body = "\n".join(f"- {_tidy(item)}" for item in items)
        if lead:
            return f"{_tidy(lead)[:-1]} [{rank}]:\n{body}"
        return f"{body} [{rank}]"

    def _extractive(self, interp: language.Interpretation, nodes: list[NodeWithScore]) -> str:
        faq = None if interp.compare or interp.multi or interp.calculation else self._faq(interp, nodes)
        if faq:
            return faq
        options, per_node = self._sentences(nodes, interp)
        if not options:
            first = nodes[0].node.get_content().strip()
            return f"{_tidy(first[:400])} [1]"
        best = options[0]
        if (interp.lists or best[3].rstrip().endswith(":")) and not interp.compare:
            listing = self._listing(nodes[best[1] - 1], best[3], best[1])
            if listing:
                return listing
        chosen = [best]
        covered = set(best[4])
        if interp.compare:
            entities = sorted((g for g in interp.core() if g.known and g.weight >= FOCUS_WEIGHT),
                              key=lambda g: -self.lexical.idf(g.term))[:3]
            literal = {o[3]: set(language.index_terms(o[3])) for o in options}

            def specific(o: tuple) -> tuple:
                return bool(re.search(r"\d", o[3])), -sum(e.term in literal[o[3]] for e in entities), o[0]

            for g in entities:
                mentions = [o for o in options if o is not best and g.term in literal[o[3]]]
                if not mentions:
                    continue
                pick = max(mentions, key=specific)
                if all(c[3] != pick[3] for c in chosen) and len(chosen) < EXTRACT_SENTENCES + 1:
                    chosen.append(pick)
            others = chosen[1:]
            if (len(chosen) > 2 and not re.search(r"\d", best[3])
                    and all(any(g.term in literal[c[3]] for c in others) for g in entities if g.term in literal[best[3]])):
                chosen.remove(best)
        for option in options[1:]:
            if len(chosen) >= EXTRACT_SENTENCES:
                break
            if option[0] >= best[0] * 0.45 and option[4] - covered and all(c[3] != option[3] for c in chosen):
                chosen.append(option)
                covered |= option[4]
        parts = per_node[best[1]]
        follow = 2 if interp.asks_how else 1
        for pos in [best[2] - 1, *range(best[2] + 1, min(best[2] + 1 + follow, len(parts)))]:
            if len(chosen) >= EXTRACT_SENTENCES + 1 or pos < 0:
                continue
            sent = parts[pos]
            if language.is_heading(sent) or any(c[3] == sent for c in chosen):
                continue
            score, matched = self._sentence_score(sent, interp)
            if interp.asks_how or (matched and score >= best[0] * 0.4):
                chosen.append((score, best[1], pos, sent, matched))
        first = chosen[0]
        chosen.sort(key=lambda t: (t[1] != first[1], t[1], t[2]))
        seen: set[str] = set()
        lines: list[str] = []
        for _, i, _, sent, _ in chosen:
            clean = _tidy(sent)
            key = language.fold(clean)
            if not clean or key in seen:
                continue
            seen.add(key)
            lines.append(f"{clean} [{i}]")
        return " ".join(lines)

    def _plan(self, question: str, history: list[tuple[str, str]], document_ids: list[str] | None,
              bot: BotProfile | None, cache: bool = True) -> _Plan:
        started = time.perf_counter()
        kind = small_talk(question, bot.name if bot is not None else None)
        if kind:
            return _Plan(started, question, [], [], None, NOT_FOUND, bot,
                         Answer(dialogue.reply(kind, bot, question, history), True, [], None, CONVERSATION_LABEL,
                                self._ms(started), question))
        not_found = (bot.fallback if bot is not None and bot.fallback else None) or NOT_FOUND
        context = dialogue.recent(history, self.s.history_turns) if dialogue.needs_context(question, history) else []
        previous = next((text for role, text in reversed(context) if role == "user"), None)
        carried = dialogue.carry(question, previous, self._replaceable)
        if carried:
            query = carried
            interp = self.interpret(carried)
        else:
            query = dialogue.search_query(question, context)
            interp = self.interpret(question, previous[:dialogue.QUERY_CHARS] if previous else None)
        if not interp.groups:
            return _Plan(started, question, [], [], None, not_found, bot,
                         Answer(dialogue.reply("vague", bot, question, history), True, [], None, CONVERSATION_LABEL,
                                self._ms(started), question), interp)
        scope = set(document_ids) if document_ids else None
        llm = self.llm()
        model = self.model_name()
        key = None if context or not cache else self._cache_key(interp, document_ids, bot, model, llm)
        if key is not None:
            hit = self._cached(key)
            if hit is not None:
                return _Plan(started, query, [], [], None, not_found, bot,
                             replace(hit, latency_ms=self._ms(started)), interp, llm, model)
        nodes, weak = self.select(query, document_ids, interp)
        sources = [self._source(n, i) for i, n in enumerate(nodes, start=1)]
        if not nodes or (weak and llm is None):
            answer = self._not_found(started, query, not_found, bot, interp, scope, model)
            plan = _Plan(started, query, [], [], None, not_found, bot, answer, interp, llm, model, key, scope)
            self._remember(plan, answer)
            return plan
        if llm is None:
            text = self._extractive(interp, nodes)
            answer = Answer(text, True, providers.cited(text, sources), True, model, self._ms(started), query)
            plan = _Plan(started, query, nodes, sources, None, not_found, bot, answer, interp, llm, model, key, scope)
            self._remember(plan, answer)
            return plan
        rules = RULES.format(not_found=NOT_FOUND).strip()
        talk = dialogue.conversation(context)
        understood = ""
        if carried:
            understood = f"\n(Entendi a pergunta como: {carried})"
        elif interp.changed and interp.clean and language.fold(question) != interp.clean:
            understood = f"\n(Entendi a pergunta como: {interp.clean})"
        form = answer_format(interp)
        extra = f"\nInstruções do agente (tom e estilo):\n{bot.instructions.strip()}\n" if bot and bot.instructions else ""

        def compose(fraction: float) -> str:
            excerpts = self._context(nodes, interp, fraction)
            if bot is None:
                return ANSWER_PROMPT.format(rules=rules, conversation=talk, context=excerpts, question=question,
                                            understood=understood, form=form)
            return BOT_PROMPT.format(name=bot.name, rules=rules, instructions=extra, conversation=talk, context=excerpts,
                                     question=question, understood=understood, form=form)

        if not self._auto() or not self._auto_model:
            return _Plan(started, query, nodes, sources, compose(1.0), not_found, bot, None, interp, llm, model, key, scope)
        chosen, prompt, tokens, thinks = self._fit(compose, interp, started)
        label = f"ollama:{chosen}" + (REASONING_LABEL if thinks else "")
        return _Plan(started, query, nodes, sources, prompt, not_found, bot, None, interp, self._variant(chosen, tokens, thinks),
                     label, key, scope, chosen)

    def _fallback(self, plan: _Plan, error: Exception | None = None) -> Answer:
        if error is not None:
            self.last_llm_error = str(error).strip().splitlines()[0][:300] if str(error).strip() else type(error).__name__
            log.warning("A IA não respondeu (%s). Resposta montada direto dos documentos.", self.last_llm_error)
            if self._auto():
                local_ai.manager(self.s).report_failure(plan.ollama or self._auto_model, error)
        interp = plan.interpretation or language.interpret(plan.standalone)
        text = self._extractive(interp, plan.nodes)
        return Answer(text, True, providers.cited(text, plan.sources), True, "extrativo", self._ms(plan.started),
                      plan.standalone)

    def _finish(self, plan: _Plan, text: str) -> Answer:
        text = visible(text)
        if not text:
            return self._fallback(plan, RuntimeError("o modelo devolveu uma resposta vazia"))
        self.last_llm_error = None
        if self._auto():
            local_ai.manager(self.s).report_success(plan.ollama or self._auto_model)
        answered = not dialogue.is_refusal(text, NOT_FOUND)
        if answered:
            text = clean_citations(text, len(plan.sources))
            known = "\n".join([plan.prompt or "", *(n.node.get_content() for n in plan.nodes)])
            invented = unsupported_numbers(text, known)
            if invented:
                log.info("A resposta trouxe valores que não estão nos trechos (%s). Resposta montada direto dos documentos.",
                         ", ".join(invented[:5]))
                checked = self._fallback(plan)
                return replace(checked, model=CHECKED_LABEL)
        grounded = self._verify(plan.standalone, text, plan.nodes) if answered and self.s.verify_answers else None
        if not answered:
            return self._not_found(plan.started, plan.standalone, plan.not_found, plan.bot, plan.interpretation, plan.scope,
                                   plan.model)
        return Answer(text, answered, plan.sources, grounded, plan.model, self._ms(plan.started), plan.standalone)

    def ask(self, question: str, history: list[tuple[str, str]], document_ids: list[str] | None,
            bot: BotProfile | None = None, cache: bool = True) -> Answer:
        with FOREGROUND.busy():
            return self._ask(question, history, document_ids, bot, cache)

    def _ask(self, question: str, history: list[tuple[str, str]], document_ids: list[str] | None,
             bot: BotProfile | None, cache: bool) -> Answer:
        plan = self._plan(question, history, document_ids, bot, cache)
        if plan.early is not None:
            return plan.early
        if plan.ollama:
            result = None
            for item in self._stream_plan(plan):
                if isinstance(item, Answer):
                    result = item
            return result if result is not None else self._fallback(plan)
        try:
            text = plan.llm.complete(plan.prompt).text
        except Exception as e:
            return self._fallback(plan, e)
        return self._remember(plan, self._finish(plan, text))

    def ask_stream(self, question: str, history: list[tuple[str, str]], document_ids: list[str] | None,
                   bot: BotProfile | None = None, cache: bool = True) -> Iterator[str | Answer]:
        with FOREGROUND.busy():
            plan = self._plan(question, history, document_ids, bot, cache)
            if plan.early is not None:
                yield plan.early
                return
            yield from self._stream_plan(plan)

    def _chunks(self, plan: _Plan, direct: bool) -> Iterator[tuple[str, int, object]]:
        if direct:
            yield from providers.stream_without_thinking(plan.llm, plan.prompt)
            return
        for chunk in plan.llm.stream_complete(plan.prompt):
            extra = getattr(chunk, "additional_kwargs", None) or {}
            yield getattr(chunk, "delta", None) or "", len(extra.get("thinking_delta") or ""), getattr(chunk, "raw", None)

    def _consume(self, plan: _Plan, direct: bool):
        parts: list[str] = []
        raw = None
        thought = 0
        asked = time.perf_counter()
        first: float | None = None
        try:
            for delta, thinking, raw in self._chunks(plan, direct):
                if first is None:
                    first = time.perf_counter()
                thought += thinking
                if delta:
                    parts.append(delta)
                    yield delta
        except Exception as e:
            if parts:
                raise
            return e
        return "".join(parts), thought, raw, asked, first

    def _stream_plan(self, plan: _Plan) -> Iterator[str | Answer]:
        quiet = REASONING_LABEL not in (plan.model or "")
        direct = bool(plan.ollama) and quiet and (plan.ollama in self._no_think or providers.raw_no_think(plan.ollama))
        result = yield from self._consume(plan, direct)
        if direct and (isinstance(result, Exception) or not visible(result[0])):
            log.warning("O modelo %s não respondeu com o pensamento desligado no prompt (%s); tentando do jeito padrão.",
                        plan.ollama, result if isinstance(result, Exception) else "resposta vazia")
            result = yield from self._consume(plan, False)
        elif not isinstance(result, Exception) and quiet and plan.ollama and not direct:
            text, thought = result[0], result[1]
            if thought or "<think>" in text:
                self._no_think.add(plan.ollama)
            if (thought or text.lstrip().startswith("<think>")) and not visible(text):
                log.warning("O modelo %s pensou (%d caracteres) mesmo com o raciocínio desligado e não respondeu; "
                            "repetindo com o pensamento desligado no próprio prompt.", plan.ollama, thought)
                result = yield from self._consume(plan, True)
        if isinstance(result, Exception):
            answer = self._fallback(plan, result)
            yield answer.text
            yield answer
            return
        text, thought, raw, asked, first = result
        if thought and quiet:
            log.warning("O modelo %s pensou (%d caracteres) mesmo com o raciocínio desligado.", plan.ollama, thought)
        self._learn(plan, raw, asked, first, text)
        yield self._remember(plan, self._finish(plan, text))

    def _learn(self, plan: _Plan, raw, asked: float, first: float | None, text: str) -> None:
        if not plan.ollama:
            return
        manager = local_ai.manager(self.s)
        measured = providers.stats(raw) if raw is not None else None
        if measured:
            log.info("IA local %s: leu %d tokens em %.1f s e escreveu %d em %.1f s; resposta em %.1f s.", plan.ollama,
                     measured[0], measured[1], measured[2], measured[3], time.perf_counter() - plan.started)
            manager.record(plan.ollama, *measured)
            return
        if first is None:
            return
        manager.record(plan.ollama, len(plan.prompt or "") / CHARS_PER_TOKEN, first - asked, len(text) / CHARS_PER_TOKEN,
                       time.perf_counter() - first)

    def warm(self) -> bool:
        with self._warm_lock:
            if self._warming or self._recently_warmed():
                return False
            self._warming = True
        threading.Thread(target=self._warm_up, name="nexo-aquecimento", daemon=True).start()
        return True

    def _recently_warmed(self) -> bool:
        return self._warmed_at is not None and time.monotonic() - self._warmed_at < WARM_EVERY

    def _warm_up(self) -> None:
        started = time.perf_counter()
        try:
            with FOREGROUND.busy():
                self._prepare()
            self._warmed_at = time.monotonic()
            log.info("Modelos prontos para responder em %d ms.", self._ms(started))
        except Exception as e:
            log.warning("Não foi possível deixar os modelos prontos: %s", e)
        finally:
            with self._warm_lock:
                self._warming = False

    def _prepare(self) -> None:
        self._ensure_index()
        if self.s.embed_provider in ("huggingface", "ollama"):
            self._embed.get_query_embedding("aquecimento")
        reranker = self.reranker()
        if isinstance(reranker, providers.CrossEncoderRerank):
            reranker.postprocess_nodes([NodeWithScore(node=TextNode(text="aquecimento"), score=1.0)],
                                       query_bundle=QueryBundle("aquecimento"))
        if self._auto():
            local_ai.manager(self.s).refresh()
        providers.preload(self.llm(), self.s)
        if self._auto() and self._auto_model:
            measured = providers.measure(self._llm)
            if measured:
                local_ai.manager(self.s).record(self._auto_model, *measured)

    def _verify(self, question: str, answer: str, nodes: list[NodeWithScore]) -> bool | None:
        try:
            from llama_index.core.evaluation import FaithfulnessEvaluator
            result = FaithfulnessEvaluator(llm=self.llm()).evaluate(
                query=question, response=answer, contexts=[n.node.get_content() for n in nodes])
            return bool(result.passing)
        except Exception as e:
            log.warning("Falha na verificação da resposta: %s", e)
            return None

    @staticmethod
    def _source(n: NodeWithScore, rank: int) -> Source:
        meta = n.node.metadata
        similarity = meta.get("_similarity")
        rerank = meta.get("_rerank")
        text = n.node.get_content().strip()
        return Source(document_id=meta.get("source_id", ""), document_title=meta.get("title", ""),
                      chunk_id=n.node.node_id, page=int(meta.get("page", 0)), rank=rank,
                      similarity=round(float(similarity), 4) if similarity is not None else None,
                      rerank_score=round(float(rerank), 4) if rerank is not None else None,
                      excerpt=text[:1200])

    @staticmethod
    def _ms(started: float) -> int:
        return int((time.perf_counter() - started) * 1000)


_engine: RagEngine | None = None
_engine_lock = threading.Lock()


def get_engine(settings: Settings) -> RagEngine:
    global _engine
    with _engine_lock:
        if _engine is None:
            _engine = RagEngine(settings)
        return _engine


def reset_engine() -> None:
    global _engine
    with _engine_lock:
        _engine = None
