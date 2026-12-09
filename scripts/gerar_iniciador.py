import importlib.util
import shutil
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
DESKTOP = RAIZ / "desktop"
SAIDA = RAIZ / "build" / "iniciador"
DESTINO = RAIZ / "Nexo.exe"
ZIG = [sys.executable, "-m", "ziglang"]


def main() -> None:
    if importlib.util.find_spec("ziglang") is None:
        sys.exit("Instale o compilador antes: python -m pip install ziglang")
    versao = (RAIZ / "VERSION").read_text(encoding="utf-8").strip()
    numeros = ",".join((versao.split(".") + ["0"] * 4)[:4])
    SAIDA.mkdir(parents=True, exist_ok=True)
    recurso = SAIDA / "iniciador.res"
    executavel = SAIDA / "Nexo.exe"
    subprocess.run([*ZIG, "rc", f"/dVERSAO_NUMEROS={numeros}", f'/dVERSAO_TEXTO="{versao}"', "/fo", str(recurso),
                    "iniciador.rc"], check=True, cwd=DESKTOP)
    subprocess.run([*ZIG, "cc", "-target", "x86_64-windows-gnu", "-std=c11", "-Os", "-s", "-Wall", "-Wextra", "-Werror",
                    "-Wl,--subsystem,windows", "-municode", "iniciador.c", str(recurso), "-o", str(executavel), "-luser32",
                    "-lgdi32", "-lgdiplus", "-ldwmapi", "-lshell32", "-ladvapi32", "-lole32", "-luuid"],
                   check=True, cwd=DESKTOP)
    shutil.copyfile(executavel, DESTINO)
    print(f"Pronto: {DESTINO}")


if __name__ == "__main__":
    main()
