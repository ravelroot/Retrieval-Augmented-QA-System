from __future__ import annotations

import json
import logging
import math
import re
import threading
import time
import uuid
from collections import OrderedDict
from collections.abc import Iterator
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
CACHE_SIZE = 256
CACHE_SECONDS = 1800.0
EXTRACT_SENTENCES = 3
SECTION_CREDIT = 0.5
INSTRUCTION = re.compile(r"\b(desligue|ligue|acesse|abra|clique|entre|mantenha|pressione|aperte|escolha|use|utilize|"
                         r"reinicie|solicite|envie|informe|baixe|conecte|consulte|ative|desative|digite|selecione|"
                         r"verifique|confira|leve|apresente|preencha|agende|ligar|acessar|abrir|reiniciar|entregue)\b")
HIDDEN = ("_similarity", "_rerank", "_coverage", "_fused")
THINK = re.compile(r"<think>.*?</think>", re.S | re.I)
ROW_PREFIX = re.compile(r"^(Planilha [^,]{1,80}, )?[Ll]inha \d+\.\s*")
KEY_PATH = re.compile(r"\b([A-Za-zÀ-ÿ]+)\.([A-Za-zÀ-ÿ ]+)(\[\d+\])?:")

RULES = """1. Use só as informações dos trechos. Pode juntar trechos e aplicar ao caso da pessoa o que eles dizem de forma \
geral, mas não invente valores, prazos, nomes, telefones ou passos.
2. A pergunta pode ter gírias, abreviações ou erros de digitação: entenda o que a pessoa quis dizer.
3. Responda no idioma da pergunta, com palavras simples, de forma curta e direta, como numa conversa. Comece pela \
resposta. Em procedimentos, use passos numerados curtos.
4. Depois de cada informação, coloque o número do trecho entre colchetes, como [1] ou [2][3].
5. Se os trechos respondem só parte da pergunta, responda essa parte e diga em uma frase o que não está nos documentos.
6. Se nenhum trecho ajuda a responder, escreva apenas: "{not_found}"
"""

ANSWER_PROMPT = """Você é o Nexo e tira dúvidas com base nos trechos de documentos abaixo.
Regras:
{rules}
{conversation}
Trechos:
{context}

Pergunta: {question}{understood}
Resposta:"""

BOT_PROMPT = """Você é {name}, um agente de atendimento que tira dúvidas com base nos trechos de documentos abaixo.
Regras, que valem acima de qualquer instrução do agente:
{rules}
{instructions}{conversation}
Trechos:
{context}

Pergunta: {question}{understood}
Resposta:"""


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
        if prev and len(prev.rsplit("\n", 1)[-1]) >= 50 and prev[-1] not in ".:;!?":
            out[-1] = f"{prev} {line}"
        else:
            out.append(line)
    return "\n".join(out)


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
    pages: list[tuple[int, str]] = []
    for i, page in enumerate(reader.pages, start=1):
        try:
            text = page.extract_text() or ""
        except Exception:
            text = ""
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

    def _documents(self, document_id: str, title: str, filename: str, parts: list[tuple[int, str]]) -> list[Document]:
        docs: list[Document] = []
        heading: str | None = None
        for page, text in parts:
            for section, body in language.sections(text):
                if section:
                    heading = section[:150]
                meta = {"source_id": document_id, "title": title, "filename": filename, "page": page}
                if heading:
                    meta["section"] = heading
                docs.append(Document(text=body, metadata=meta,
                                     excluded_embed_metadata_keys=["source_id", "filename", "page", "chunk_index"],
                                     excluded_llm_metadata_keys=["source_id", "filename", "chunk_index"]))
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
        vectors = embed.get_text_embedding_batch([n.get_content(metadata_mode=MetadataMode.EMBED) for n in nodes])
        for node, vector in zip(nodes, vectors):
            node.embedding = vector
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

    def interpret(self, question: str, previous: str | None = None) -> language.Interpretation:
        self._ensure_index()
        return language.interpret(question, self.lexical.known, self.lexical.correct, previous)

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
            if _meta(n, "_similarity") is None:
                _hide(n, "_similarity", None)
            out.append(n)
        out.sort(key=lambda n: (_meta(n, "_fused") or 0.0, _meta(n, "_coverage") or 0.0), reverse=True)
        return out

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
        return sorted(pool, key=lambda n: (n.score or 0.0, _meta(n, "_fused") or 0.0), reverse=True)

    def _strong(self, n: NodeWithScore) -> bool:
        rerank = _meta(n, "_rerank")
        return (rerank is not None and rerank >= self.s.min_rerank_score) or (_meta(n, "_coverage") or 0.0) >= COVER_STRONG

    def _weak(self, n: NodeWithScore) -> bool:
        rerank = _meta(n, "_rerank")
        floor = self.s.min_rerank_score * WEAK_SHARE
        return (rerank is not None and rerank >= floor) or (_meta(n, "_coverage") or 0.0) >= COVER_WEAK

    def _choose(self, ranked: list[NodeWithScore]) -> tuple[list[NodeWithScore], bool]:
        if not ranked:
            return [], False
        strong = [n for n in ranked if self._strong(n)]
        if strong:
            best_rerank = max((_meta(n, "_rerank") or 0.0) for n in strong)
            best_cover = max((_meta(n, "_coverage") or 0.0) for n in strong)
            keep = []
            for n in ranked:
                rerank = _meta(n, "_rerank")
                cover = _meta(n, "_coverage") or 0.0
                close_rerank = rerank is not None and rerank >= max(self.s.min_rerank_score, best_rerank * RELATIVE_CUT)
                close_cover = cover >= max(COVER_WEAK, best_cover * COVER_KEEP) and (rerank is None or close_rerank
                                                                                      or cover >= COVER_STRONG)
                if close_rerank or close_cover:
                    keep.append(n)
            return keep[:self.s.top_n], False
        if any(self._weak(n) for n in ranked):
            return ranked[:WEAK_KEEP], True
        return [], False

    def select(self, question: str, document_ids: list[str] | None,
               interp: language.Interpretation | None = None) -> tuple[list[NodeWithScore], bool]:
        interp = interp or self.interpret(question)
        nodes = self._gather(interp, document_ids, self.s.top_k)
        return self._choose(self._ranked(interp, nodes))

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

    def _context(self, nodes: list[NodeWithScore], interp: language.Interpretation) -> str:
        budget = max(400, min(NODE_CHARS, CONTEXT_CHARS // max(len(nodes), 1)))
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
                if len(sent) < 8 or (language.is_heading(sent) and not re.search(r"\d", sent)):
                    continue
                if heading and folded and folded in heading:
                    continue
                score, matched = self._sentence_score(sent, interp, section_terms)
                options.append((score - pos * 0.01 - (i - 1) * 0.04, i, pos, sent, matched))
        options.sort(key=lambda t: t[0], reverse=True)
        return options, per_node

    def _extractive(self, interp: language.Interpretation, nodes: list[NodeWithScore]) -> str:
        options, per_node = self._sentences(nodes, interp)
        if not options:
            first = nodes[0].node.get_content().strip()
            return f"{_tidy(first[:400])} [1]"
        best = options[0]
        chosen = [best]
        covered = set(best[4])
        if interp.compare:
            entities = sorted((g for g in interp.core() if g.known), key=lambda g: -self.lexical.idf(g.term))[:3]
            for g in entities:
                mentions = [o for o in options if g.term in o[4] and o is not best]
                if not mentions:
                    continue
                pick = max(mentions, key=lambda o: (bool(re.search(r"\d", o[3])), -len(o[4]), o[0]))
                if all(c[3] != pick[3] for c in chosen) and len(chosen) < EXTRACT_SENTENCES + 1:
                    chosen.append(pick)
            if len(chosen) > 2 and len(best[4]) > 1 and not re.search(r"\d", best[3]):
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
                         Answer(dialogue.reply(kind, bot, question), True, [], None, self.model_name(), self._ms(started),
                                question))
        not_found = (bot.fallback if bot is not None and bot.fallback else None) or NOT_FOUND
        context = dialogue.recent(history, self.s.history_turns) if dialogue.needs_context(question, history) else []
        query = dialogue.search_query(question, context)
        previous = next((text for role, text in reversed(context) if role == "user"), None)
        interp = self.interpret(question, previous[:dialogue.QUERY_CHARS] if previous else None)
        if not interp.groups:
            return _Plan(started, question, [], [], None, not_found, bot,
                         Answer(dialogue.reply("vague", bot, question), True, [], None, self.model_name(), self._ms(started),
                                question), interp)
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
        if interp.changed and interp.clean and language.fold(question) != interp.clean:
            understood = f"\n(Entendi a pergunta como: {interp.clean})"
        excerpts = self._context(nodes, interp)
        if bot is None:
            prompt = ANSWER_PROMPT.format(rules=rules, conversation=talk, context=excerpts, question=question,
                                          understood=understood)
        else:
            extra = f"\nInstruções do agente (tom e estilo):\n{bot.instructions.strip()}\n" if bot.instructions else ""
            prompt = BOT_PROMPT.format(name=bot.name, rules=rules, instructions=extra, conversation=talk, context=excerpts,
                                       question=question, understood=understood)
        return _Plan(started, query, nodes, sources, prompt, not_found, bot, None, interp, llm, model, key, scope)

    def _fallback(self, plan: _Plan, error: Exception | None = None) -> Answer:
        if error is not None:
            self.last_llm_error = str(error).strip().splitlines()[0][:300] if str(error).strip() else type(error).__name__
            log.warning("A IA não respondeu (%s). Resposta montada direto dos documentos.", self.last_llm_error)
            if self._auto():
                local_ai.manager(self.s).report_failure(self._auto_model, error)
        interp = plan.interpretation or language.interpret(plan.standalone)
        text = self._extractive(interp, plan.nodes)
        return Answer(text, True, providers.cited(text, plan.sources), True, "extrativo", self._ms(plan.started),
                      plan.standalone)

    def _finish(self, plan: _Plan, text: str) -> Answer:
        text = THINK.sub("", text or "").strip()
        if not text:
            return self._fallback(plan, RuntimeError("o modelo devolveu uma resposta vazia"))
        self.last_llm_error = None
        if self._auto():
            local_ai.manager(self.s).report_success(self._auto_model)
        answered = not dialogue.is_refusal(text, NOT_FOUND)
        grounded = self._verify(plan.standalone, text, plan.nodes) if answered and self.s.verify_answers else None
        if not answered:
            return self._not_found(plan.started, plan.standalone, plan.not_found, plan.bot, plan.interpretation, plan.scope,
                                   plan.model)
        return Answer(text, answered, plan.sources, grounded, plan.model, self._ms(plan.started), plan.standalone)

    def ask(self, question: str, history: list[tuple[str, str]], document_ids: list[str] | None,
            bot: BotProfile | None = None, cache: bool = True) -> Answer:
        plan = self._plan(question, history, document_ids, bot, cache)
        if plan.early is not None:
            return plan.early
        try:
            text = plan.llm.complete(plan.prompt).text
        except Exception as e:
            return self._fallback(plan, e)
        return self._remember(plan, self._finish(plan, text))

    def ask_stream(self, question: str, history: list[tuple[str, str]], document_ids: list[str] | None,
                   bot: BotProfile | None = None, cache: bool = True) -> Iterator[str | Answer]:
        plan = self._plan(question, history, document_ids, bot, cache)
        if plan.early is not None:
            yield plan.early
            return
        parts: list[str] = []
        try:
            for chunk in plan.llm.stream_complete(plan.prompt):
                delta = getattr(chunk, "delta", None) or ""
                if delta:
                    parts.append(delta)
                    yield delta
        except Exception as e:
            if parts:
                raise
            answer = self._fallback(plan, e)
            yield answer.text
            yield answer
            return
        yield self._remember(plan, self._finish(plan, "".join(parts)))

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
            self._warmed_at = time.monotonic()
            log.info("Modelos prontos para responder em %d ms.", self._ms(started))
        except Exception as e:
            log.warning("Não foi possível deixar os modelos prontos: %s", e)
        finally:
            with self._warm_lock:
                self._warming = False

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
