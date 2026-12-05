from __future__ import annotations

import os
import time
from pathlib import Path

import pytest
from sqlalchemy import select

from nexo import db, jobs, watch
from tests.conftest import FIXTURES, login


@pytest.fixture()
def pasta(client, tmp_path, monkeypatch):
    from nexo.config import get_settings
    settings = get_settings()
    root = tmp_path / "Nexo"
    settings.watch_dir = str(root)
    monkeypatch.setattr(watch, "SETTLE_SECONDS", 0.0)
    watch.reset()
    yield root
    watch.reset()
    settings.watch_dir = "auto"


def scan(settings=None):
    from nexo.config import get_settings
    result = watch.folder_sync(settings or get_settings()).scan()
    jobs.wait_idle()
    return result


def old(path: Path) -> None:
    stamp = time.time() - 60
    os.utime(path, (stamp, stamp))


def test_auto_folder_is_off_outside_the_app(monkeypatch):
    from nexo.config import Settings
    monkeypatch.delenv("NEXO_JANELA", raising=False)
    assert Settings(watch_dir="auto").watch_path is None
    assert Settings(watch_dir="").watch_path is None
    assert Settings(watch_dir="desligado").watch_path is None
    monkeypatch.setenv("NEXO_JANELA", "1")
    assert Settings(watch_dir="auto").watch_path.name == "Nexo"


def test_files_in_the_folder_become_answers(client, pasta):
    headers = login(client)
    scan()
    assert (pasta / watch.README).is_file()
    (pasta / "manual.pdf").write_bytes((FIXTURES / "manual-exemplo.pdf").read_bytes())
    sub = pasta / "Financeiro"
    sub.mkdir()
    (sub / "boletos.txt").write_text("Segunda via do boleto\n\nA segunda via sai no aplicativo, menu Faturas.", encoding="utf-8")
    (sub / "~$rascunho.docx").write_bytes(b"PK")
    (pasta / "notas.xyz").write_text("ignorado", encoding="utf-8")
    for f in (pasta / "manual.pdf", sub / "boletos.txt"):
        old(f)
    result = scan()
    assert sorted(result.added) == ["Financeiro/boletos.txt", "manual.pdf"]
    with db.session() as s:
        bases = {b.name: b for b in s.scalars(select(db.KnowledgeBaseRow))}
        assert {"Meus documentos", "Financeiro"} <= set(bases)
        bots = {b.name for b in s.scalars(select(db.BotRow))}
        assert {"Assistente Meus documentos", "Assistente Financeiro"} <= bots
        rows = {r.filename: r for r in s.scalars(select(db.DocumentRow))}
        assert rows["manual.pdf"].status == "READY" and rows["boletos.txt"].status == "READY"
        assert rows["boletos.txt"].title == "boletos"
        bot_id = s.scalar(select(db.BotRow.id).where(db.BotRow.name == "Assistente Financeiro"))
    r = client.post("/api/ask", headers=headers, json={"question": "cade a 2a via do boleto??", "bot_id": bot_id})
    assert r.status_code == 200 and r.json()["answered"] and "aplicativo" in r.json()["answer"]
    assert scan().changed is False

    (sub / "boletos.txt").write_text("Segunda via do boleto\n\nA segunda via sai pelo WhatsApp da loja.", encoding="utf-8")
    old(sub / "boletos.txt")
    assert scan().updated == ["Financeiro/boletos.txt"]
    r = client.post("/api/ask", headers=headers, json={"question": "como tiro a segunda via", "bot_id": bot_id})
    assert "WhatsApp" in r.json()["answer"]

    (sub / "boletos.txt").unlink()
    assert scan().removed == ["Financeiro/boletos.txt"]
    with db.session() as s:
        assert s.scalar(select(db.DocumentRow).where(db.DocumentRow.filename == "boletos.txt")) is None


def test_folder_api(client, pasta):
    headers = login(client)
    (pasta).mkdir(parents=True, exist_ok=True)
    (pasta / "regras.md").write_text("# Regras\n\n## Horário\n\nA loja abre às 9h.", encoding="utf-8")
    old(pasta / "regras.md")
    r = client.post("/api/system/pasta/verificar", headers=headers)
    assert r.status_code == 200 and r.json()["added"] == ["regras.md"] and r.json()["path"] == str(pasta)
    info = client.get("/api/system/pasta", headers=headers).json()
    assert info["enabled"] is True and info["files"] == 1


def test_folder_does_not_delete_what_was_sent_by_hand(client, pasta):
    headers = login(client)
    data = (FIXTURES / "manual-exemplo.pdf").read_bytes()
    created = client.post("/api/documents", headers=headers, files=[("files", ("manual.pdf", data, "application/pdf"))])
    jobs.wait_idle()
    base_id = created.json()[0]["base_id"]
    with db.session() as s:
        default = s.get(db.KnowledgeBaseRow, base_id)
        default.name = watch.ROOT_BASE
        s.commit()
    pasta.mkdir(parents=True, exist_ok=True)
    (pasta / "copia.pdf").write_bytes(data)
    old(pasta / "copia.pdf")
    assert scan().added == []
    (pasta / "copia.pdf").unlink()
    scan()
    with db.session() as s:
        assert s.get(db.DocumentRow, created.json()[0]["id"]) is not None


@pytest.mark.skipif(os.name == "nt", reason="links simbólicos pedem permissão no Windows")
def test_folder_ignores_links_that_point_outside(client, pasta, tmp_path):
    scan()
    outside = tmp_path / "fora.txt"
    outside.write_text("Segredo\n\nConteúdo fora da pasta do Nexo.", encoding="utf-8")
    (pasta / "atalho.txt").symlink_to(outside)
    inside = pasta / "dentro.txt"
    inside.write_text("Horário\n\nAtendimento das 8h às 18h.", encoding="utf-8")
    old(inside)
    from nexo.config import get_settings
    found = watch.folder_sync(get_settings())._files(pasta)
    assert "dentro.txt" in found and "atalho.txt" not in found


def test_changing_the_folder_keeps_what_the_old_one_sent(client, pasta, tmp_path):
    from nexo.config import get_settings
    settings = get_settings()
    scan()
    note = pasta / "horario.txt"
    note.write_text("Horário\n\nAtendimento das 8h às 18h.", encoding="utf-8")
    old(note)
    added = scan()
    assert added.added == ["horario.txt"]
    with db.session() as s:
        kept = s.scalar(select(db.DocumentRow).where(db.DocumentRow.filename == "horario.txt")).id
    settings.watch_dir = str(tmp_path / "OutraPasta")
    watch.reset()
    assert scan().removed == []
    with db.session() as s:
        assert s.get(db.DocumentRow, kept) is not None
