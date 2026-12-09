from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

LEVELS = ("simples", "intermediaria", "complexa", "conversa", "fora")
NAMES = {"simples": "Simples", "intermediaria": "Intermediárias", "complexa": "Complexas", "conversa": "Conversa",
         "fora": "Fora do assunto"}
BASES = {"rx200": ROOT / "exemplos" / "base-de-teste", "fibramax": ROOT / "exemplos" / "avaliacao" / "fibramax",
         "escola": ROOT / "exemplos" / "avaliacao" / "escola", "rh": ROOT / "exemplos" / "avaliacao" / "rh",
         "programacao": ROOT / "exemplos" / "guia-de-programacao"}


def load(path: Path) -> list[dict]:
    items = []
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip():
            continue
        item = json.loads(line)
        if "pergunta" not in item or "nivel" not in item or item["nivel"] not in LEVELS:
            raise SystemExit(f"Linha {n}: use os campos 'pergunta' e 'nivel' ({', '.join(LEVELS)}).")
        items.append(item)
    return items


def parse_bases(values: list[str]) -> dict[str, Path]:
    if not values:
        return dict(BASES)
    out = {}
    for value in values:
        name, _, folder = value.partition("=")
        if not folder:
            raise SystemExit(f"Use --base nome=pasta (recebido: {value}).")
        out[name.strip()] = Path(folder).expanduser().resolve()
    return out


def ingest(engine, bases: dict[str, Path]) -> dict[str, dict[str, str]]:
    from nexo import knowledge
    ids: dict[str, dict[str, str]] = {}
    for base, folder in bases.items():
        if not folder.is_dir():
            raise SystemExit(f"A pasta da base {base} não existe: {folder}")
        for f in sorted(folder.iterdir()):
            extension = knowledge.extension_of(f.name)
            if not f.is_file() or extension not in knowledge.FILE_EXTENSIONS or f.name.upper().startswith("LEIA-ME"):
                continue
            document_id = f"{base}-{f.stem}"[:60]
            if extension == "pdf":
                engine.ingest(document_id, f.stem, f.name, f)
            else:
                read = knowledge.read_file(f, extension)
                engine.ingest_parts(document_id, read.title or f.stem, f.name, read.parts)
            ids.setdefault(base, {})[f.name] = document_id
    return ids


def fold(text: str) -> str:
    from nexo.rag.language import fold as base
    return base(text)


def check(item: dict, answer) -> bool:
    if item["nivel"] == "fora":
        return not answer.answered
    text = fold(answer.text)
    if any(fold(term) in text for term in item.get("nao_contem", [])):
        return False
    return answer.answered and all(any(fold(alt) in text for alt in group.split("|")) for group in item.get("contem", []))


def run(items: list[dict], bases: dict[str, Path], verbose: bool) -> dict:
    from nexo.config import Settings
    from nexo.rag.engine import RagEngine
    from nexo.rag import local_ai
    settings = Settings()
    engine = RagEngine(settings)
    if settings.uses_local_ai:
        status = local_ai.manager(settings).refresh()
        print(f"IA local: {status['detail']}")
    started = time.perf_counter()
    ids = ingest(engine, bases)
    print(f"Bases indexadas em {time.perf_counter() - started:.1f} s: {', '.join(ids)}\n")
    report: dict = {"levels": {}, "failures": [], "times_ms": []}
    for item in items:
        base = item.get("base") or next(iter(ids))
        scope = list(ids.get(base, {}).values())
        history: list[tuple[str, str]] = []
        for previous in item.get("historico", []):
            earlier = engine.ask(previous, history, scope, cache=False)
            history += [("user", previous), ("assistant", earlier.text)]
        moment = time.perf_counter()
        answer = engine.ask(item["pergunta"], history, scope, cache=False)
        elapsed = (time.perf_counter() - moment) * 1000
        report["times_ms"].append(elapsed)
        ok = check(item, answer)
        level = report["levels"].setdefault(item["nivel"], {"total": 0, "ok": 0})
        level["total"] += 1
        level["ok"] += ok
        if not ok:
            report["failures"].append({"nivel": item["nivel"], "pergunta": item["pergunta"], "resposta": answer.text,
                                       "esperado": item.get("contem", []), "proibido": item.get("nao_contem", [])})
        if verbose:
            mark = "ok   " if ok else "FALHA"
            print(f"[{mark}] ({item['nivel']}) {item['pergunta']}\n        {answer.text[:300]}\n        {elapsed:.0f} ms · "
                  f"{answer.model}\n")
    report["model"] = engine.model_name()
    return report


def show(report: dict) -> int:
    total = sum(v["total"] for v in report["levels"].values())
    right = sum(v["ok"] for v in report["levels"].values())
    print(f"{'Nível':<18}{'Perguntas':>10}{'Certas':>10}")
    for level in LEVELS:
        if level in report["levels"]:
            v = report["levels"][level]
            print(f"{NAMES[level]:<18}{v['total']:>10}{v['ok'] / v['total']:>10.0%}")
    times = sorted(report["times_ms"]) or [0.0]
    median = times[len(times) // 2]
    print(f"\nTotal: {right}/{total} ({right / max(total, 1):.0%}) · tempo mediano {median:.0f} ms · máximo {times[-1]:.0f} ms"
          f" · respostas por {report['model']}")
    if report["failures"]:
        print("\nPerguntas para revisar:")
        for f in report["failures"]:
            print(f"- ({f['nivel']}) {f['pergunta']}\n  resposta: {f['resposta'][:200]}\n  esperado: {f['esperado']}")
    return 0 if right == total else 1


def main() -> None:
    parser = argparse.ArgumentParser(description="Testa os chatbots do Nexo com perguntas simples, intermediárias, "
                                                 "complexas, de conversa e fora do assunto.")
    parser.add_argument("--perguntas", type=Path, default=ROOT / "exemplos" / "avaliacao" / "perguntas.jsonl",
                        help="JSONL com pergunta, nivel, base, contem e, se quiser, historico")
    parser.add_argument("--base", action="append", default=[], metavar="NOME=PASTA",
                        help="base usada nas perguntas e a pasta com os arquivos (pode repetir)")
    parser.add_argument("--rapido", action="store_true", help="sem modelos: busca por palavras e respostas diretas")
    parser.add_argument("--detalhes", action="store_true", help="mostra cada pergunta e resposta")
    parser.add_argument("--saida", type=Path, help="grava o relatório em JSON")
    args = parser.parse_args()
    os.environ.setdefault("ANONYMIZED_TELEMETRY", "False")
    os.environ["NEXO_DATA_DIR"] = tempfile.mkdtemp(prefix="nexo-teste-")
    if args.rapido:
        os.environ.update({"NEXO_EMBED_PROVIDER": "hash", "NEXO_RERANKER": "none", "NEXO_LLM_PROVIDER": "extrativo"})
    items = load(args.perguntas)
    report = run(items, parse_bases(args.base), args.detalhes)
    if args.saida:
        args.saida.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    sys.exit(show(report))


if __name__ == "__main__":
    main()
