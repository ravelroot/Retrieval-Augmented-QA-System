from __future__ import annotations

import ctypes
import json
import logging
import os
import re
import shutil
import subprocess
import tempfile
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from nexo.config import Settings

log = logging.getLogger("nexo.ia")

STRONG = ("qwen3.5:4b", "qwen3:4b", "gemma3:4b", "qwen2.5:3b", "llama3.2:3b", "phi4-mini", "qwen3.5:2b", "gemma4:e2b",
          "qwen3:1.7b", "qwen2.5:1.5b", "gemma3:1b", "llama3.2:1b")
LIGHT = ("qwen3.5:2b", "qwen2.5:3b", "llama3.2:3b", "qwen3:1.7b", "qwen2.5:1.5b", "gemma3:1b", "llama3.2:1b",
         "qwen3.5:4b", "qwen3:4b", "gemma3:4b", "phi4-mini", "gemma4:e2b")
PULL = {"forte": ("qwen3.5:4b", "qwen2.5:3b"), "leve": ("qwen3.5:2b", "qwen2.5:1.5b")}
PROFILES = {"leve": "leve", "completo": "forte"}
UPGRADE_RETRY = 1800.0
MIN_PROMPT_TOKENS = 16
MIN_OUTPUT_TOKENS = 8
SIZE = re.compile(r":e?(\d+(?:\.\d+)?)b\b")
INSTALLER_URL = "https://ollama.com/download/OllamaSetup.exe"
INSTALLER_FLAGS = ("/SP-", "/VERYSILENT", "/SUPPRESSMSGBOXES", "/NORESTART")
CHECK_EVERY = 30.0
START_EVERY = 120.0
FAILURES = 2
NO_PROXY = urllib.request.build_opener(urllib.request.ProxyHandler({}))
STATES = ("verificando", "sem_ollama", "iniciando", "instalando", "baixando", "pronto", "erro", "desligado")


def memory_gb() -> float:
    try:
        if os.name == "nt":
            class Status(ctypes.Structure):
                _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                            ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                            ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                            ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                            ("sullAvailExtendedVirtual", ctypes.c_ulonglong)]
            status = Status()
            status.dwLength = ctypes.sizeof(Status)
            ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status))
            return status.ullTotalPhys / 1024 ** 3
        return os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / 1024 ** 3
    except (AttributeError, OSError, ValueError):
        return 8.0


def tier() -> str:
    return "forte" if memory_gb() >= 15 and (os.cpu_count() or 4) >= 8 else "leve"


def matches(installed: str, wanted: str) -> bool:
    name = installed.lower()
    want = wanted.lower()
    if name == want or name.startswith(want + "-") or name == f"{want}:latest":
        return True
    return ":" not in want and name.split(":", 1)[0] == want


def size(name: str | None) -> float | None:
    found = SIZE.search((name or "").lower())
    return float(found.group(1)) if found else None


def choose(installed: list[str], preferred: tuple[str, ...], failed: set[str]) -> str | None:
    for wanted in preferred:
        for name in installed:
            if name not in failed and matches(name, wanted):
                return name
    return None


def local_url(url: str) -> bool:
    host = (urllib.parse.urlsplit(url).hostname or "").lower()
    return host in ("localhost", "127.0.0.1", "::1")


def executable() -> Path | None:
    found = shutil.which("ollama")
    if found:
        return Path(found)
    if os.name == "nt":
        base = Path(os.environ.get("LOCALAPPDATA") or Path.home() / "AppData" / "Local")
        for candidate in (base / "Programs" / "Ollama" / "ollama.exe", Path(os.environ.get("ProgramFiles", r"C:\Program Files"))
                          / "Ollama" / "ollama.exe"):
            if candidate.is_file():
                return candidate
    return None


class LocalAI:
    def __init__(self, settings: Settings):
        self.s = settings
        self._lock = threading.RLock()
        self.state = "verificando"
        self.model: str | None = None
        self.installed: list[str] = []
        self.progress: float | None = None
        self.detail = ""
        self.target: str | None = None
        self._checked = 0.0
        self._started = 0.0
        self._busy = False
        self._failed: dict[str, int] = {}
        self._checking = False
        self._upgrade_after = 0.0
        self._speeds: dict[str, tuple[float, float]] = {}

    def _request(self, path: str, body: dict | None = None, timeout: float = 2.0):
        data = json.dumps(body).encode("utf-8") if body is not None else None
        req = urllib.request.Request(self.s.ollama_url.rstrip("/") + path, data=data,
                                     headers={"Content-Type": "application/json"} if data else {})
        return NO_PROXY.open(req, timeout=timeout)

    def tags(self) -> list[str] | None:
        try:
            with self._request("/api/tags", timeout=2.0) as response:
                data = json.loads(response.read().decode("utf-8") or "{}")
        except (urllib.error.URLError, OSError, ValueError, TimeoutError):
            return None
        return [str(m.get("name") or m.get("model") or "") for m in data.get("models", []) if m.get("name") or m.get("model")]

    def profile(self) -> str:
        return self.s.local_ai_profile if self.s.local_ai_profile in PROFILES else "auto"

    def tier(self) -> str:
        return PROFILES.get(self.profile()) or tier()

    def preferred(self) -> tuple[str, ...]:
        order = STRONG if self.tier() == "forte" else LIGHT
        pinned = (self.s.llm_model or "auto").strip()
        return ((pinned,) + order) if pinned.lower() != "auto" else order

    def recommended(self) -> tuple[str, ...]:
        pinned = (self.s.llm_model or "auto").strip()
        base = PULL[self.tier()]
        return ((pinned,) + base) if pinned.lower() != "auto" else base

    def status(self) -> dict:
        with self._lock:
            return {"state": self.state, "model": self.model, "installed": list(self.installed), "progress": self.progress,
                    "detail": self.detail, "target": self.target, "recommended": self.recommended()[0], "tier": self.tier(),
                    "profile": self.profile(),
                    "speed": round(self._speeds[self.model][1], 1) if self.model in self._speeds else None,
                    "can_install": os.name == "nt", "auto": self.s.local_ai_auto, "url": self.s.ollama_url}

    def inspect(self) -> dict:
        installed = self.tags()
        if installed is None:
            return {"model": None, "detail": "A IA local (Ollama) não está ligada. O Nexo responde direto dos documentos e "
                                             "liga ou baixa a IA local sozinho quando possível."}
        model = choose(installed, self.preferred(), set())
        if model:
            return {"model": model, "detail": f"IA local pronta com {model}."}
        return {"model": None, "detail": f"O Ollama está ligado, mas sem um modelo leve. O Nexo baixa o "
                                         f"{self.recommended()[0]} sozinho."}

    def ready_model(self) -> str | None:
        if time.monotonic() - self._checked > CHECK_EVERY and not self._busy:
            self.refresh(background=True)
        with self._lock:
            return self.model if self.state == "pronto" else None

    def refresh(self, background: bool = False) -> dict:
        if background:
            with self._lock:
                if self._checking:
                    return self.status()
                self._checking = True
            threading.Thread(target=self._refresh_safely, name="nexo-ia-verificar", daemon=True).start()
            return self.status()
        with self._lock:
            self._checking = True
        self._refresh_safely()
        return self.status()

    def _refresh_safely(self) -> None:
        try:
            self._refresh()
        except Exception as e:
            log.warning("Falha ao verificar a IA local: %s", e)
        finally:
            with self._lock:
                self._checking = False
                self._checked = time.monotonic()

    def _set(self, state: str, detail: str = "", model: str | None = None, progress: float | None = None,
             target: str | None = None) -> None:
        with self._lock:
            self.state, self.detail, self.model, self.progress, self.target = state, detail, model, progress, target

    def _refresh(self) -> None:
        if self._busy:
            return
        installed = self.tags()
        if installed is None:
            if self.s.local_ai_auto and self._start_server():
                self._set("iniciando", "Ligando a IA local (Ollama).")
                return
            self._set("sem_ollama", "A IA local (Ollama) não está instalada ou está desligada. As respostas saem direto "
                                    "dos documentos, sem texto escrito por IA.")
            return
        with self._lock:
            self.installed = installed
            failed = {name for name, count in self._failed.items() if count >= FAILURES}
        chosen = choose(installed, self.preferred(), failed)
        if chosen:
            goal = self._upgrade(installed, failed)
            self._set("pronto", f"Respondendo com {chosen} no seu computador.", chosen)
            if goal:
                self.pull()
            return
        if not self.s.local_ai_auto:
            fallback = next((n for n in installed if n not in failed and "embed" not in n), None)
            if fallback:
                self._set("pronto", f"Respondendo com {fallback} no seu computador.", fallback)
            else:
                self._set("erro", "O Ollama está ligado, mas não tem nenhum modelo de linguagem baixado.")
            return
        self.pull()

    def _upgrade(self, installed: list[str], failed: set[str]) -> str | None:
        if self.profile() != "completo" or not self.s.local_ai_auto or (self.s.llm_model or "auto").lower() != "auto":
            return None
        if time.monotonic() < self._upgrade_after:
            return None
        wanted = PULL["forte"]
        if any(choose(installed, (name,), set()) for name in wanted):
            return None
        return wanted[0]

    def record(self, model: str | None, prompt_tokens: float, prompt_seconds: float, output_tokens: float,
               output_seconds: float) -> None:
        if not model:
            return
        prompt = prompt_tokens / prompt_seconds if prompt_tokens >= MIN_PROMPT_TOKENS and prompt_seconds > 0 else None
        output = output_tokens / output_seconds if output_tokens >= MIN_OUTPUT_TOKENS and output_seconds > 0 else None
        with self._lock:
            old = self._speeds.get(model)
            if old:
                prompt = (old[0] + prompt) / 2 if prompt else old[0]
                output = (old[1] + output) / 2 if output else old[1]
            if prompt and output:
                self._speeds[model] = (prompt, output)

    def speed(self, model: str | None) -> tuple[float, float] | None:
        with self._lock:
            return self._speeds.get(model or "")

    def lighter(self, model: str | None) -> str | None:
        current = size(model)
        if current is None:
            return None
        with self._lock:
            failed = {name for name, count in self._failed.items() if count >= FAILURES}
            installed = [name for name in self.installed if name not in failed and name != model]
        options = [(size(name), name) for name in installed
                   if any(matches(name, known) for known in LIGHT) and (size(name) or current) < current]
        return max(options)[1] if options else None

    def estimate(self, model: str | None, reference: str | None) -> tuple[float, float] | None:
        rates = self.speed(reference)
        small, large = size(model), size(reference)
        if not rates or not small or not large:
            return None
        factor = large / small
        return rates[0] * factor, rates[1] * factor

    def report_failure(self, model: str | None, error: Exception | str) -> None:
        if not model:
            return
        with self._lock:
            self._failed[model] = self._failed.get(model, 0) + 1
            count = self._failed[model]
        log.warning("A IA local %s falhou (%d/%d): %s", model, count, FAILURES, error)
        if count >= FAILURES:
            with self._lock:
                self.model = None
                self.state = "verificando"
            self.refresh(background=True)

    def report_success(self, model: str | None) -> None:
        if model:
            with self._lock:
                self._failed.pop(model, None)

    def _start_server(self) -> bool:
        if not local_url(self.s.ollama_url) or time.monotonic() - self._started < START_EVERY:
            return False
        program = executable()
        if program is None:
            return False
        self._started = time.monotonic()
        options: dict = {"stdin": subprocess.DEVNULL, "stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL,
                         "close_fds": True}
        if os.name == "nt":
            options["creationflags"] = subprocess.CREATE_NO_WINDOW | subprocess.DETACHED_PROCESS
        else:
            options["start_new_session"] = True
        try:
            subprocess.Popen([str(program), "serve"], **options)
        except OSError as e:
            log.warning("Não foi possível ligar o Ollama: %s", e)
            return False
        log.info("Ligando o Ollama em segundo plano (%s).", program)
        return True

    def pull(self, model: str | None = None) -> bool:
        with self._lock:
            if self._busy:
                return False
            self._busy = True
        names = (model,) if model else self.recommended()
        threading.Thread(target=self._pull, args=(names,), name="nexo-ia-baixar", daemon=True).start()
        return True

    def _pull(self, names: tuple[str, ...]) -> None:
        with self._lock:
            keep = self.model if self.state == "pronto" else None
        try:
            for name in names:
                if self._pull_one(name, keep):
                    with self._lock:
                        self._busy = False
                    self._refresh_safely()
                    return
            if keep:
                self._upgrade_after = time.monotonic() + UPGRADE_RETRY
                self._set("pronto", f"Não foi possível baixar o {names[0]}. Respondendo com {keep}; o Nexo tenta de novo "
                                    "mais tarde.", keep)
                return
            self._set("erro", "Não foi possível baixar o modelo de IA. Confira a internet e tente de novo em Sistema e "
                              "conta → IA local.")
        finally:
            with self._lock:
                self._busy = False

    def _pull_one(self, name: str, keep: str | None = None) -> bool:
        if keep:
            self._set("pronto", f"Respondendo com {keep} enquanto baixa o {name}.", keep, 0.0, name)
        else:
            self._set("baixando", f"Baixando {name}. As respostas saem direto dos documentos até terminar.", None, 0.0, name)
        log.info("Baixando o modelo %s pelo Ollama.", name)
        totals: dict[str, tuple[int, int]] = {}
        try:
            with self._request("/api/pull", {"model": name, "stream": True}, timeout=600.0) as response:
                for raw in response:
                    line = raw.decode("utf-8", errors="replace").strip()
                    if not line:
                        continue
                    data = json.loads(line)
                    if data.get("error"):
                        log.warning("O Ollama recusou %s: %s", name, data["error"])
                        return False
                    if data.get("digest") and data.get("total"):
                        totals[data["digest"]] = (int(data.get("completed") or 0), int(data["total"]))
                        done = sum(c for c, _ in totals.values())
                        whole = sum(t for _, t in totals.values()) or 1
                        with self._lock:
                            self.progress = round(min(done / whole, 1.0), 3)
                    if data.get("status") == "success":
                        log.info("Modelo %s pronto.", name)
                        return True
        except (urllib.error.URLError, OSError, ValueError, TimeoutError) as e:
            log.warning("Falha ao baixar %s: %s", name, e)
            return False
        return False

    def install(self) -> bool:
        if os.name != "nt":
            return False
        with self._lock:
            if self._busy:
                return False
            self._busy = True
        threading.Thread(target=self._install, name="nexo-ia-instalar", daemon=True).start()
        return True

    def _install(self) -> None:
        folder = Path(tempfile.mkdtemp(prefix="nexo-ollama-"))
        target = folder / "OllamaSetup.exe"
        try:
            self._set("instalando", "Baixando o instalador da IA local (Ollama).", None, 0.0)
            with urllib.request.urlopen(INSTALLER_URL, timeout=60) as response, open(target, "wb") as out:
                total = int(response.headers.get("Content-Length") or 0)
                done = 0
                while True:
                    block = response.read(1024 * 256)
                    if not block:
                        break
                    out.write(block)
                    done += len(block)
                    if total:
                        with self._lock:
                            self.progress = round(min(done / total, 1.0), 3)
            if not self._trusted(target):
                self._set("erro", "O instalador baixado não tem a assinatura digital da Ollama e foi descartado.")
                return
            self._set("instalando", "Instalando a IA local (Ollama). Isso leva um ou dois minutos.", None, None)
            subprocess.run([str(target), *INSTALLER_FLAGS], check=False, timeout=900,
                           creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            self._started = 0.0
            for _ in range(30):
                if self.tags() is not None or self._start_server():
                    break
                time.sleep(2)
            for _ in range(30):
                if self.tags() is not None:
                    break
                time.sleep(2)
        except (urllib.error.URLError, OSError, subprocess.SubprocessError, ValueError) as e:
            log.warning("Falha ao instalar o Ollama: %s", e)
            self._set("erro", f"Não foi possível instalar a IA local: {e}. Instale pelo site ollama.com e abra o Nexo de novo.")
            return
        finally:
            shutil.rmtree(folder, ignore_errors=True)
            with self._lock:
                self._busy = False
        self._refresh_safely()

    @staticmethod
    def _trusted(path: Path) -> bool:
        if os.name != "nt":
            return False
        literal = str(path).replace("'", "''")
        script = (f"$s = Get-AuthenticodeSignature -LiteralPath '{literal}'; "
                  "if ($s.Status -eq 'Valid' -and $s.SignerCertificate.Subject -match 'Ollama') { exit 0 } else { exit 1 }")
        try:
            done = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", script],
                                  capture_output=True, timeout=60, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        except (OSError, subprocess.SubprocessError):
            return False
        return done.returncode == 0


_managers: dict[str, LocalAI] = {}
_managers_lock = threading.Lock()


def manager(settings: Settings) -> LocalAI:
    key = str(id(settings))
    with _managers_lock:
        found = _managers.get(key)
        if found is None or found.s is not settings:
            found = LocalAI(settings)
            _managers.clear()
            _managers[key] = found
        return found


def reset() -> None:
    with _managers_lock:
        _managers.clear()

