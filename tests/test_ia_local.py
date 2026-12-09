from __future__ import annotations

import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

from nexo.config import Settings
from nexo.rag import local_ai
from nexo.rag.engine import RagEngine
from tests.conftest import FIXTURES, login


class FakeOllama:
    def __init__(self, models: list[str] | None = None, reply: str = "Fica vermelho fixo e entra em recuperação [1].",
                 refuse: set[str] | None = None, chat_error: bool = False):
        self.models = list(models or [])
        self.reply = reply
        self.refuse = refuse or set()
        self.chat_error = chat_error
        self.chats: list[dict] = []
        self.pulls: list[str] = []
        fake = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def _json(self, status: int, body: dict) -> None:
                data = json.dumps(body).encode("utf-8")
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)

            def do_GET(self):
                if self.path == "/api/tags":
                    self._json(200, {"models": [{"name": m, "model": m} for m in fake.models]})
                else:
                    self._json(404, {"error": "not found"})

            def do_POST(self):
                length = int(self.headers.get("Content-Length") or 0)
                body = json.loads(self.rfile.read(length) or b"{}")
                if self.path == "/api/pull":
                    name = body.get("model") or body.get("name")
                    fake.pulls.append(name)
                    self.send_response(200)
                    self.send_header("Content-Type", "application/x-ndjson")
                    self.end_headers()
                    if name in fake.refuse:
                        self.wfile.write(json.dumps({"error": "requires a newer version of Ollama"}).encode() + b"\n")
                        return
                    for done in (0, 50, 100):
                        line = {"status": "downloading", "digest": "sha256:abc", "total": 100, "completed": done}
                        self.wfile.write(json.dumps(line).encode() + b"\n")
                    fake.models.append(name)
                    self.wfile.write(json.dumps({"status": "success"}).encode() + b"\n")
                    return
                if self.path == "/api/chat":
                    fake.chats.append(body)
                    if fake.chat_error:
                        self._json(500, {"error": "model failed to load"})
                        return
                    message = {"role": "assistant", "content": fake.reply}
                    if body.get("stream"):
                        self.send_response(200)
                        self.send_header("Content-Type", "application/x-ndjson")
                        self.end_headers()
                        for piece in (fake.reply[:10], fake.reply[10:]):
                            chunk = {"model": body["model"], "message": {"role": "assistant", "content": piece}, "done": False}
                            self.wfile.write(json.dumps(chunk).encode() + b"\n")
                        last = {"model": body["model"], "message": {"role": "assistant", "content": ""}, "done": True,
                                "done_reason": "stop"}
                        self.wfile.write(json.dumps(last).encode() + b"\n")
                        return
                    self._json(200, {"model": body["model"], "message": message, "done": True, "done_reason": "stop",
                                     "prompt_eval_count": 10, "eval_count": 5})
                    return
                if self.path == "/api/generate":
                    self._json(200, {"model": body.get("model"), "response": "", "done": True})
                    return
                self._json(404, {"error": "not found"})

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.url = f"http://127.0.0.1:{self.server.server_address[1]}"
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def close(self) -> None:
        self.server.shutdown()
        self.server.server_close()


@pytest.fixture()
def fake_ollama(monkeypatch):
    monkeypatch.setattr(local_ai, "executable", lambda: None)
    monkeypatch.setattr(local_ai, "tier", lambda: "leve")
    local_ai.reset()
    servers: list[FakeOllama] = []

    def make(**kw) -> FakeOllama:
        server = FakeOllama(**kw)
        servers.append(server)
        return server

    yield make
    for server in servers:
        server.close()
    local_ai.reset()


def wait_until(check, seconds: float = 10.0) -> bool:
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        if check():
            return True
        time.sleep(0.05)
    return False


def auto_settings(tmp_path, url: str, **kw) -> Settings:
    return Settings(data_dir=tmp_path, embed_provider="hash", reranker="none", min_similarity=0.1, llm_provider="auto",
                    llm_model="auto", ollama_url=url, **kw)


def test_model_names_match_tags():
    assert local_ai.matches("qwen2.5:3b", "qwen2.5:3b")
    assert local_ai.matches("qwen2.5:3b-instruct-q4_K_M", "qwen2.5:3b")
    assert local_ai.matches("phi4-mini:latest", "phi4-mini")
    assert not local_ai.matches("qwen2.5:14b", "qwen2.5:3b")
    assert not local_ai.matches("llama3.1:latest", "llama3.2:3b")
    assert local_ai.choose(["llama3.1:latest", "qwen2.5:3b"], local_ai.LIGHT, set()) == "qwen2.5:3b"
    assert local_ai.choose(["llama3.1:latest"], local_ai.LIGHT, set()) is None
    assert local_ai.choose(["qwen3.5:2b", "qwen2.5:3b"], local_ai.LIGHT, {"qwen3.5:2b"}) == "qwen2.5:3b"


def test_light_model_installed_is_used_instead_of_a_heavy_one(fake_ollama, tmp_path):
    server = fake_ollama(models=["llama3.1:latest", "qwen2.5:3b"])
    ai = local_ai.manager(auto_settings(tmp_path, server.url))
    status = ai.refresh()
    assert status["state"] == "pronto" and status["model"] == "qwen2.5:3b"
    assert server.pulls == []


def test_missing_light_model_is_downloaded_with_progress(fake_ollama, tmp_path):
    server = fake_ollama(models=["llama3.1:latest"])
    ai = local_ai.manager(auto_settings(tmp_path, server.url))
    ai.refresh()
    assert wait_until(lambda: ai.status()["state"] == "pronto")
    assert server.pulls == ["qwen3.5:2b"]
    assert ai.status()["model"] == "qwen3.5:2b"


def test_download_falls_back_when_the_model_needs_a_newer_ollama(fake_ollama, tmp_path):
    server = fake_ollama(models=[], refuse={"qwen3.5:2b"})
    ai = local_ai.manager(auto_settings(tmp_path, server.url))
    ai.refresh()
    assert wait_until(lambda: ai.status()["state"] == "pronto")
    assert server.pulls == ["qwen3.5:2b", "qwen2.5:1.5b"]
    assert ai.status()["model"] == "qwen2.5:1.5b"


def test_profiles_choose_the_model(fake_ollama, tmp_path):
    server = fake_ollama(models=["qwen3.5:2b", "qwen3.5:4b"])
    assert local_ai.manager(auto_settings(tmp_path, server.url)).refresh()["model"] == "qwen3.5:2b"
    local_ai.reset()
    status = local_ai.manager(auto_settings(tmp_path, server.url, local_ai_profile="completo")).refresh()
    assert status["model"] == "qwen3.5:4b" and status["profile"] == "completo" and status["tier"] == "forte"
    assert status["recommended"] == "qwen3.5:4b"
    local_ai.reset()
    status = local_ai.manager(auto_settings(tmp_path, server.url, local_ai_profile="leve")).refresh()
    assert status["model"] == "qwen3.5:2b" and status["tier"] == "leve"
    assert server.pulls == []


def test_complete_profile_downloads_in_the_background_and_keeps_answering(fake_ollama, tmp_path):
    server = fake_ollama(models=["qwen3.5:2b"])
    ai = local_ai.manager(auto_settings(tmp_path, server.url, local_ai_profile="completo"))
    seen = [(ai.refresh()["state"], ai.status()["model"])]

    def done() -> bool:
        status = ai.status()
        seen.append((status["state"], status["model"]))
        return status["model"] == "qwen3.5:4b" and status["target"] is None

    assert wait_until(done)
    assert all(state == "pronto" and model in ("qwen3.5:2b", "qwen3.5:4b") for state, model in seen)
    assert server.pulls == ["qwen3.5:4b"]


def test_failed_complete_download_keeps_the_current_model(fake_ollama, tmp_path):
    server = fake_ollama(models=["qwen3.5:2b"], refuse={"qwen3.5:4b", "qwen2.5:3b"})
    ai = local_ai.manager(auto_settings(tmp_path, server.url, local_ai_profile="completo"))
    ai.refresh()
    assert wait_until(lambda: len(server.pulls) == 2 and not ai._busy)
    status = ai.status()
    assert status["state"] == "pronto" and status["model"] == "qwen3.5:2b" and "tenta de novo" in status["detail"]
    ai.refresh()
    assert server.pulls == ["qwen3.5:4b", "qwen2.5:3b"]


def test_complete_profile_waits_longer_for_the_model(tmp_path):
    from nexo.rag import providers
    assert providers.llm_timeout(auto_settings(tmp_path, "http://127.0.0.1:9")) == 90.0
    assert providers.llm_timeout(auto_settings(tmp_path, "http://127.0.0.1:9", local_ai_profile="completo")) == 180.0
    assert providers.llm_timeout(auto_settings(tmp_path, "http://127.0.0.1:9", local_ai_profile="completo",
                                               llm_timeout=300)) == 300.0


def test_without_ollama_answers_come_straight_from_the_documents(fake_ollama, tmp_path):
    s = auto_settings(tmp_path, "http://127.0.0.1:9")
    ai = local_ai.manager(s)
    assert ai.refresh()["state"] == "sem_ollama"
    e = RagEngine(s)
    e.ingest("d1", "Manual", "manual.pdf", FIXTURES / "manual-exemplo.pdf")
    answer = e.ask("como reseto o roteador?", [], None)
    assert answer.answered and "15 segundos" in answer.text and answer.model == "extrativo"


def test_engine_answers_with_the_local_model(fake_ollama, tmp_path):
    server = fake_ollama(models=["qwen2.5:3b"])
    s = auto_settings(tmp_path, server.url)
    local_ai.manager(s).refresh()
    e = RagEngine(s)
    e.ingest("d1", "Manual", "manual.pdf", FIXTURES / "manual-exemplo.pdf")
    answer = e.ask("o firmware travou e a luz ficou vermelha, oq eu faço?", [], None)
    assert answer.answered and answer.text == server.reply and answer.model == "ollama:qwen2.5:3b"
    sent = server.chats[-1]
    assert sent["model"] == "qwen2.5:3b" and sent["think"] is False
    assert sent["options"]["num_ctx"] == 4096 and sent["options"]["num_predict"] == 512
    prompt = sent["messages"][-1]["content"]
    assert "gírias, abreviações ou erros de digitação" in prompt and "Trechos:" in prompt
    assert "modo de recuperação" in prompt
    assert len(prompt) < 6000
    pieces = list(e.ask_stream("e se a atualização falhar?", [], None, cache=False))
    assert "".join(p for p in pieces if isinstance(p, str)) == server.reply


def test_model_failure_falls_back_and_switches_model(fake_ollama, tmp_path):
    server = fake_ollama(models=["qwen2.5:3b", "qwen2.5:1.5b"], chat_error=True)
    s = auto_settings(tmp_path, server.url)
    ai = local_ai.manager(s)
    ai.refresh()
    e = RagEngine(s)
    e.ingest("d1", "Manual", "manual.pdf", FIXTURES / "manual-exemplo.pdf")
    first = e.ask("como restaurar as configurações de fábrica?", [], None, cache=False)
    assert first.answered and "15 segundos" in first.text and first.model == "extrativo"
    assert e.last_llm_error
    e.ask("como restaurar as configurações de fábrica?", [], None, cache=False)
    assert wait_until(lambda: ai.status()["model"] == "qwen2.5:1.5b")


def test_local_ai_api(client, monkeypatch):
    headers = login(client)
    r = client.get("/api/system/ia", headers=headers)
    assert r.status_code == 200
    body = r.json()
    assert body["mode"] == "documentos" and body["answering_with"] == "Direto dos documentos"
    r = client.post("/api/system/ia/baixar", headers=headers, json={"model": "qwen2.5:3b"})
    assert r.status_code == 409 and r.json()["code"] == "NOT_LOCAL"
    r = client.post("/api/system/ia/baixar", headers=headers, json={"model": "qwen 2.5; rm"})
    assert r.status_code == 422


def test_local_ai_api_in_auto_mode(client, fake_ollama):
    server = fake_ollama(models=["qwen2.5:3b"])
    headers = login(client)
    from nexo.api import system
    from nexo.config import get_settings
    settings = get_settings()
    settings.llm_provider = "auto"
    settings.llm_model = "auto"
    settings.ollama_url = server.url
    try:
        body = client.post("/api/system/ia/verificar", headers=headers).json()
        assert body["state"] == "pronto" and body["model"] == "qwen2.5:3b"
        assert body["answering_with"] == "IA local (qwen2.5:3b)"
        r = client.post("/api/system/ia/instalar", headers=headers)
        assert r.status_code == 409
        assert system.local_ai.manager(settings).status()["url"] == server.url
        r = client.put("/api/system/settings", headers=headers, json={"values": {"local_ai_profile": "completo"}})
        assert r.status_code == 200 and "local_ai_profile" in r.json()["changed"]
        body = client.post("/api/system/ia/verificar", headers=headers).json()
        assert body["profile"] == "completo" and body["tier"] == "forte" and body["model"] in ("qwen2.5:3b", "qwen3.5:4b")
        r = client.put("/api/system/settings", headers=headers, json={"values": {"local_ai_profile": "turbo"}})
        assert r.status_code == 400
    finally:
        settings.llm_provider = "extrativo"
        settings.local_ai_profile = "auto"
