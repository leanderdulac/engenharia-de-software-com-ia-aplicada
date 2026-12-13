"""Sobe a sandbox: subprocesso isolado, prelude e tetos.

O hospedeiro escreve programa e dados numa pasta temporária, executa o
prelude com ambiente enxuto e mata o grupo se o relógio estourar. O
número que sai daqui é bloqueio, código de saída e texto — não latência.
"""

from __future__ import annotations

import json
import os
import signal
import subprocess
import sys
import tempfile
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RUNNER = AQUI / "runner.py"
LIMITE_AS = 128 * 1024 * 1024
TETO_SAIDA = 4096
TEMPO_TAREFA = 2.0
TEMPO_FUGA = 0.35
CPU_S = 2


def suporte() -> dict[str, bool]:
    info = {"resource": False, "rlimit_as": False, "rlimit_cpu": False}
    try:
        import resource
    except ImportError:
        return info
    info["resource"] = True
    info["rlimit_as"] = hasattr(resource, "RLIMIT_AS")
    info["rlimit_cpu"] = hasattr(resource, "RLIMIT_CPU")
    return info


def _corta(texto: str, n: int = 800) -> str:
    if len(texto) <= n:
        return texto
    return texto[-n:]


def _classificar(bloqueio: str, saida: int, stderr: str, n_stdout: int, teto_saida: int) -> str:
    if bloqueio:
        return bloqueio
    if n_stdout > teto_saida:
        return "saida"
    if saida != 0 and "MemoryError" in stderr:
        return "memoria"
    if saida != 0 and "import proibido" in stderr:
        return "import"
    if saida != 0 and "processo bloqueado" in stderr:
        return "processo"
    if saida != 0 and "PermissionError" in stderr:
        return "caminho"
    return ""


def executar(
    codigo: str,
    *,
    dados: dict | None = None,
    tempo_s: float = TEMPO_TAREFA,
    teto_saida: int = TETO_SAIDA,
) -> dict[str, object]:
    with tempfile.TemporaryDirectory(prefix="codeact-sbx-") as pasta:
        raiz = Path(pasta)
        (raiz / "runner.py").write_text(RUNNER.read_text(encoding="utf-8"), encoding="utf-8")
        (raiz / "programa.py").write_text(codigo, encoding="utf-8")
        if dados is not None:
            (raiz / "dados.json").write_text(
                json.dumps(dados, ensure_ascii=False, separators=(",", ":")),
                encoding="utf-8",
            )
        env = {
            "PATH": "/usr/bin:/bin",
            "LANG": "C.UTF-8",
            "LC_ALL": "C.UTF-8",
            "PYTHONIOENCODING": "utf-8",
            "PYTHONUNBUFFERED": "1",
            "PYTHONNOUSERSITE": "1",
            "SANDBOX_RAIZ": str(raiz),
            "SANDBOX_AS": str(LIMITE_AS),
            "SANDBOX_CPU": str(CPU_S),
        }
        proc = subprocess.Popen(
            [sys.executable, "-I", "-B", "runner.py"],
            cwd=raiz,
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            start_new_session=True,
        )
        bloqueio = ""
        try:
            bruto_out, bruto_err = proc.communicate(timeout=tempo_s)
        except subprocess.TimeoutExpired:
            try:
                os.killpg(proc.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            bruto_out, bruto_err = proc.communicate()
            bloqueio = "tempo"
        stderr = bruto_err.decode("utf-8", "replace")
        saida = proc.returncode if proc.returncode is not None else -1
        bloqueio = _classificar(bloqueio, saida, stderr, len(bruto_out), teto_saida)
        if bloqueio == "saida":
            stdout = bruto_out[:120].decode("utf-8", "replace")
        else:
            stdout = bruto_out.decode("utf-8", "replace")
        return {
            "codigo_saida": saida,
            "stdout": stdout,
            "stderr": _corta(stderr),
            "bloqueio": bloqueio,
            "bytes_stdout": len(bruto_out),
        }
