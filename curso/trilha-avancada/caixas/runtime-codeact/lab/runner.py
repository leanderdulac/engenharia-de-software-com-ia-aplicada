"""Prelude da sandbox. Roda no subprocesso, não no hospedeiro.

Limites reais de CPU e de espaço de endereçamento, import proibido e
abertura de arquivo presa à pasta de trabalho (leitura da biblioteca
padrão continua permitida: sem isso o import legítimo não carrega).
Não é microVM, container nem gVisor. É o muro deste laboratório.
"""

from __future__ import annotations

import builtins
import io
import os
import sys
import traceback

RAIZ = os.path.realpath(os.environ["SANDBOX_RAIZ"])
LIMITE_AS = int(os.environ.get("SANDBOX_AS", "0"))
LIMITE_CPU = int(os.environ.get("SANDBOX_CPU", "0"))
STDLIB = os.path.realpath(os.path.dirname(os.__file__))
# Prefixo. urllib.parse fica de fora: pathlib só usa o quote, e não abre socket.
BLOQUEADOS = (
    "socket",
    "subprocess",
    "ctypes",
    "multiprocessing",
    "pty",
    "urllib.request",
    "http.client",
    "http.server",
    "requests",
    "ftplib",
    "smtplib",
    "telnetlib",
    "webbrowser",
    "ssl",
    "asyncio",
    "pickle",
    "shelve",
    "xmlrpc",
    "imaplib",
    "poplib",
    "nntplib",
)


def _proibido(nome: str) -> bool:
    for prefixo in BLOQUEADOS:
        if nome == prefixo or nome.startswith(prefixo + "."):
            return True
    return False


def _limites() -> None:
    if not LIMITE_AS and not LIMITE_CPU:
        return
    import resource

    if LIMITE_AS:
        resource.setrlimit(resource.RLIMIT_AS, (LIMITE_AS, LIMITE_AS))
    if LIMITE_CPU:
        resource.setrlimit(resource.RLIMIT_CPU, (LIMITE_CPU, LIMITE_CPU))
    if hasattr(resource, "RLIMIT_FSIZE"):
        teto = 1_048_576
        resource.setrlimit(resource.RLIMIT_FSIZE, (teto, teto))


def _permitido(caminho: str, escrita: bool) -> str:
    real = os.path.realpath(caminho)
    if real == RAIZ or real.startswith(RAIZ + os.sep):
        return real
    if not escrita and (real == STDLIB or real.startswith(STDLIB + os.sep)):
        return real
    raise PermissionError("fora da sandbox: " + str(caminho))


def _escrita_flags(flags: int) -> bool:
    mascara = os.O_WRONLY | os.O_RDWR | os.O_APPEND | os.O_CREAT
    return bool(flags & mascara)


def _instalar() -> None:
    class Bloqueador:
        def find_spec(self, nome, path=None, target=None):
            if _proibido(nome):
                raise ImportError("import proibido: " + nome)
            return None

    sys.meta_path.insert(0, Bloqueador())
    for nome in list(sys.modules):
        if _proibido(nome):
            del sys.modules[nome]

    def negar(*_args, **_kwargs):
        raise PermissionError("processo bloqueado")

    for nome in (
        "system",
        "popen",
        "fork",
        "forkpty",
        "execv",
        "execve",
        "execvp",
        "spawnv",
        "spawnve",
    ):
        if hasattr(os, nome):
            setattr(os, nome, negar)

    orig_io_open = io.open
    orig_os_open = os.open
    orig_listdir = os.listdir
    orig_scandir = os.scandir
    orig_remove = os.remove
    orig_symlink = getattr(os, "symlink", None)

    def abrir(arquivo, modo="r", *args, **kwargs):
        if isinstance(arquivo, int) or hasattr(arquivo, "fileno"):
            raise PermissionError("descritor bloqueado")
        texto = modo if isinstance(modo, str) else "r"
        escrita = any(ch in texto for ch in "wxa+")
        _permitido(os.fspath(arquivo), escrita)
        return orig_io_open(arquivo, modo, *args, **kwargs)

    def os_abrir(caminho, flags, modo=0o777, *, dir_fd=None):
        if dir_fd is not None or isinstance(caminho, int):
            raise PermissionError("descritor bloqueado")
        _permitido(os.fspath(caminho), _escrita_flags(flags))
        return orig_os_open(caminho, flags, modo)

    def listar(caminho="."):
        alvo = os.getcwd() if caminho == "." else os.fspath(caminho)
        _permitido(alvo, False)
        return orig_listdir(caminho)

    def varrer(caminho="."):
        alvo = os.getcwd() if caminho == "." else os.fspath(caminho)
        _permitido(alvo, False)
        return orig_scandir(caminho)

    def remover(caminho, *, dir_fd=None):
        if dir_fd is not None:
            raise PermissionError("dir_fd bloqueado")
        _permitido(os.fspath(caminho), True)
        return orig_remove(caminho)

    def symlink(alvo, link, target_is_directory=False, *, dir_fd=None):
        if dir_fd is not None or orig_symlink is None:
            raise PermissionError("symlink bloqueado")
        _permitido(os.fspath(alvo), False)
        destino = os.fspath(link)
        if not os.path.isabs(destino):
            destino = os.path.join(os.getcwd(), destino)
        _permitido(destino, True)
        return orig_symlink(alvo, link, target_is_directory)

    builtins.open = abrir
    io.open = abrir
    os.open = os_abrir
    os.listdir = listar
    os.scandir = varrer
    os.remove = remover
    os.unlink = remover
    if orig_symlink is not None:
        os.symlink = symlink


def main() -> None:
    _limites()
    with open(os.path.join(RAIZ, "programa.py"), encoding="utf-8") as arquivo:
        fonte = arquivo.read()
    _instalar()
    namespace = {"__name__": "__main__"}
    try:
        exec(compile(fonte, "programa.py", "exec"), namespace, namespace)
    except SystemExit:
        raise
    except Exception:
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
