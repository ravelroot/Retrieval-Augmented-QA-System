from __future__ import annotations

import heapq
import math
import re
import threading
from collections import Counter
from dataclasses import dataclass, field
from functools import lru_cache
from operator import itemgetter

from rapidfuzz import process
from rapidfuzz.distance import OSA

from nexo.rag import language

K1 = 1.2
B = 0.75
MIN_WORD = 3
WORD = re.compile(r"[^\W\d_][\w#+]*")
SENTENCE_START = frozenset(".!?:;•-–—(\"“'»*")
PROPER_SHARE = 0.6
PROPER_MIN = 3
PHONETIC_RULES = (
    (re.compile(r"[sc]h"), "x"), (re.compile(r"lh"), "li"), (re.compile(r"nh"), "ni"), (re.compile(r"ph"), "f"),
    (re.compile(r"qu(?=[ei])"), "k"), (re.compile(r"gu(?=[ei])"), "g"), (re.compile(r"qu"), "ku"),
    (re.compile(r"xc(?=[ei])"), "s"), (re.compile(r"sc(?=[ei])"), "s"), (re.compile(r"c(?=[ei])"), "s"),
    (re.compile(r"c"), "k"), (re.compile(r"q"), "k"), (re.compile(r"g(?=[ei])"), "j"), (re.compile(r"z"), "s"),
    (re.compile(r"w"), "v"), (re.compile(r"y"), "i"), (re.compile(r"h"), ""), (re.compile(r"(?<=[aeiou])s(?=[aeiou])"), "z"),
    (re.compile(r"l$"), "u"), (re.compile(r"o$"), "u"), (re.compile(r"e$"), "i"), (re.compile(r"am$"), "ao"),
    (re.compile(r"n$"), "m"), (re.compile(r"(.)\1+"), r"\1"),
)


@lru_cache(maxsize=100_000)
def _term(word: str) -> str | None:
    terms = language.index_terms(word)
    return terms[0] if terms else None


def casing(text: str) -> tuple[Counter, Counter]:
    capital: Counter = Counter()
    middle: Counter = Counter()
    for line in text.splitlines():
        for match in WORD.finditer(line):
            before = line[:match.start()].rstrip()
            if not before or before[-1] in SENTENCE_START:
                continue
            word = match.group(0)
            term = _term(word)
            if term is None:
                continue
            middle[term] += 1
            if word[0].isupper():
                capital[term] += 1
    return capital, middle


def phonetic(word: str) -> str:
    key = language.fold(word)
    for pattern, replacement in PHONETIC_RULES:
        key = pattern.sub(replacement, key)
    return key


@dataclass
class _Chunk:
    source: str
    length: int
    terms: tuple[str, ...]
    words: Counter
    section: str | None
    capital: Counter = field(default_factory=Counter)
    middle: Counter = field(default_factory=Counter)


class LexicalIndex:
    def __init__(self):
        self._lock = threading.RLock()
        self._postings: dict[str, dict[str, int]] = {}
        self._chunks: dict[str, _Chunk] = {}
        self._sources: dict[str, list[str]] = {}
        self._words: Counter = Counter()
        self._capital: Counter = Counter()
        self._middle: Counter = Counter()
        self._total = 0
        self._vocab: list[str] | None = None
        self._phonetic: dict[str, str] | None = None
        self._corrections: dict[str, str | None] = {}
        self.ready = False

    def clear(self) -> None:
        with self._lock:
            self._postings.clear()
            self._chunks.clear()
            self._sources.clear()
            self._words.clear()
            self._capital.clear()
            self._middle.clear()
            self._total = 0
            self._changed()

    def _changed(self) -> None:
        self._vocab = None
        self._phonetic = None
        self._corrections = {}

    def __len__(self) -> int:
        return len(self._chunks)

    def add(self, chunk_id: str, source_id: str, text: str, context: str = "", section: str | None = None) -> None:
        full = f"{context}\n{text}" if context else text
        terms = language.index_terms(full)
        words = Counter(w for w in language.raw_tokens(full) if not w[0].isdigit() and len(w) >= MIN_WORD)
        tf = Counter(terms)
        capital, middle = casing(full)
        with self._lock:
            if chunk_id in self._chunks:
                self._drop(chunk_id)
            for term, count in tf.items():
                self._postings.setdefault(term, {})[chunk_id] = count
            self._chunks[chunk_id] = _Chunk(source_id, max(len(terms), 1), tuple(tf), words, section, capital, middle)
            self._sources.setdefault(source_id, []).append(chunk_id)
            self._words.update(words)
            self._capital.update(capital)
            self._middle.update(middle)
            self._total += max(len(terms), 1)
            self._changed()

    def _drop(self, chunk_id: str) -> None:
        chunk = self._chunks.pop(chunk_id, None)
        if chunk is None:
            return
        for term in chunk.terms:
            posting = self._postings.get(term)
            if posting is not None:
                posting.pop(chunk_id, None)
                if not posting:
                    del self._postings[term]
        self._words.subtract(chunk.words)
        for word in [w for w in chunk.words if self._words[w] <= 0]:
            del self._words[word]
        for counts, removed in ((self._capital, chunk.capital), (self._middle, chunk.middle)):
            counts.subtract(removed)
            for term in [t for t in removed if counts[t] <= 0]:
                del counts[term]
        self._total -= chunk.length
        ids = self._sources.get(chunk.source)
        if ids is not None:
            try:
                ids.remove(chunk_id)
            except ValueError:
                pass
            if not ids:
                del self._sources[chunk.source]

    def remove_source(self, source_id: str) -> None:
        with self._lock:
            for chunk_id in list(self._sources.get(source_id, [])):
                self._drop(chunk_id)
            self._sources.pop(source_id, None)
            self._changed()

    def source_of(self, chunk_id: str) -> str | None:
        chunk = self._chunks.get(chunk_id)
        return chunk.source if chunk else None

    def section_chunks(self, source_id: str | None, section: str | None) -> list[str]:
        if not source_id or not section:
            return []
        with self._lock:
            return [chunk_id for chunk_id in self._sources.get(source_id, []) if self._chunks[chunk_id].section == section]

    def section_of(self, chunk_id: str) -> str | None:
        chunk = self._chunks.get(chunk_id)
        return chunk.section if chunk else None

    def idf(self, term: str) -> float:
        n = max(len(self._chunks), 1)
        df = len(self._postings.get(term, ()))
        return math.log(1.0 + (n - df + 0.5) / (df + 0.5))

    def present(self, chunk_id: str, term: str) -> bool:
        posting = self._postings.get(term)
        return posting is not None and chunk_id in posting

    def proper(self, term: str) -> bool:
        middle = self._middle.get(term, 0)
        return middle >= PROPER_MIN and self._capital.get(term, 0) >= PROPER_SHARE * middle

    def known(self, word: str) -> bool:
        return word in self._words or language.stem(word) in self._postings

    def search(self, weights: dict[str, float], scope: set[str] | None, limit: int) -> list[tuple[str, float]]:
        with self._lock:
            if not self._chunks or not weights:
                return []
            avgdl = self._total / max(len(self._chunks), 1)
            scores: dict[str, float] = {}
            for term, weight in weights.items():
                posting = self._postings.get(term)
                if not posting:
                    continue
                idf = self.idf(term)
                for chunk_id, tf in posting.items():
                    chunk = self._chunks[chunk_id]
                    if scope is not None and chunk.source not in scope:
                        continue
                    norm = tf * (K1 + 1) / (tf + K1 * (1 - B + B * chunk.length / avgdl))
                    scores[chunk_id] = scores.get(chunk_id, 0.0) + weight * idf * norm
            return heapq.nlargest(limit, scores.items(), key=itemgetter(1))

    def coverage(self, chunk_id: str, interpretation: language.Interpretation) -> float:
        with self._lock:
            return language.coverage(interpretation.groups, lambda term: self.present(chunk_id, term), self.idf)

    def _vocabulary(self) -> list[str]:
        if self._vocab is None:
            self._vocab = [w for w, c in self._words.items() if c > 0 and len(w) >= MIN_WORD]
        return self._vocab

    def _phonetic_index(self) -> dict[str, str]:
        if self._phonetic is None:
            index: dict[str, tuple[int, str]] = {}
            for word, count in self._words.items():
                if count <= 0 or len(word) < 5:
                    continue
                key = phonetic(word)
                if key not in index or count > index[key][0]:
                    index[key] = (count, word)
            self._phonetic = {k: v[1] for k, v in index.items()}
        return self._phonetic

    def correct(self, word: str) -> str | None:
        with self._lock:
            if word in self._corrections:
                return self._corrections[word]
            best = self._closest(word)
            self._corrections[word] = best
            return best

    def _closest(self, word: str) -> str | None:
        if len(word) < 5 or not self._words:
            return None
        limit = 1 if len(word) <= 7 else 2 if len(word) <= 11 else 3
        options = []
        for candidate, distance, _ in process.extract(word, self._vocabulary(), scorer=OSA.distance,
                                                      score_cutoff=limit, limit=12):
            if abs(len(candidate) - len(word)) > limit:
                continue
            if (len(word) <= 5 or distance >= 2) and candidate[0] != word[0]:
                continue
            penalty = 0 if candidate[0] == word[0] else 1
            options.append((distance + penalty * 0.5, -self._words[candidate], candidate))
        if options:
            return min(options)[2]
        if len(word) >= 5:
            return self._phonetic_index().get(phonetic(word))
        return None

    def topics(self, scope: set[str] | None, weights: dict[str, float] | None = None, limit: int = 4) -> list[str]:
        with self._lock:
            ranked: dict[str, float] = {}
            order: dict[str, int] = {}
            for source, ids in self._sources.items():
                if scope is not None and source not in scope:
                    continue
                for chunk_id in ids:
                    section = self._chunks[chunk_id].section
                    if not section or len(section) > 70:
                        continue
                    order.setdefault(section, len(order))
                    if weights:
                        score = sum(w * self.idf(t) for t, w in weights.items() if self.present(chunk_id, t))
                        ranked[section] = max(ranked.get(section, 0.0), score)
            names = sorted(order, key=lambda s: (-ranked.get(s, 0.0), order[s]))
            out: list[str] = []
            seen: set[str] = set()
            for name in names:
                key = language.fold(re.sub(r"^\d+(\.\d+)*[.)]?\s*", "", name))
                if key in seen:
                    continue
                seen.add(key)
                out.append(re.sub(r"^\d+(\.\d+)*[.)]?\s*", "", name).rstrip("?:").strip())
                if len(out) == limit:
                    break
            return out
