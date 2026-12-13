"""Tokenização do lab. Só biblioteca padrão. Sem acento na chave, hífen preservado."""

from __future__ import annotations

import re

_ACENTO = str.maketrans(
    "áàâãäéèêëíìîïóòôõöúùûüçñ",
    "aaaaaeeeeiiiiooooouuuucn",
)
_TOK = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
STOP = frozenset(
    {
        "a",
        "o",
        "os",
        "as",
        "de",
        "da",
        "do",
        "das",
        "dos",
        "e",
        "em",
        "no",
        "na",
        "nos",
        "nas",
        "um",
        "uma",
        "para",
        "por",
        "com",
        "sem",
        "que",
        "se",
        "ao",
        "aos",
        "ou",
        "nao",
        "ja",
    }
)


def sem_acento(texto: str) -> str:
    return texto.lower().translate(_ACENTO)


def tokenizar(texto: str) -> list[str]:
    bruto = sem_acento(texto)
    return [t for t in _TOK.findall(bruto) if t not in STOP and len(t) > 1]


def letras(texto: str) -> str:
    """Cadeia estável para trigrama: minúscula, sem acento, hífen de código preservado."""
    return "".join(ch for ch in sem_acento(texto) if ch.isascii() and (ch.isalnum() or ch == "-"))
