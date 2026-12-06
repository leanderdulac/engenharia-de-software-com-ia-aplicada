"""Três personas determinísticas. Leem só as linhas do script.

Não é um LLM. Voto é promover ou segurar. Lacuna não vira número.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

_ARQ = Path(__file__).resolve().parent / "verificar.py"
_spec = importlib.util.spec_from_file_location("verificar_parecer", _ARQ)
_mod = importlib.util.module_from_spec(_spec)
sys.modules["verificar_parecer"] = _mod
_spec.loader.exec_module(_mod)


def _num(fatos: dict[str, str], chave: str) -> float | None:
    valor = fatos.get(chave)
    if valor is None or valor == "nao_encontrado":
        return None
    return float(valor)


def julgar(saida: str) -> dict[str, object]:
    fatos = _mod.ler_saida(saida)
    cob = _num(fatos, "cobertura")
    p95 = _num(fatos, "latencia_p95_ms")
    churn = _num(fatos, "churn_arquivos")
    inc = _num(fatos, "incidentes_30d")
    lacuna_inc = inc is None
    if p95 is None or inc is None or p95 > 500 or inc > 1:
        confiabilidade = "segurar"
    else:
        confiabilidade = "promover"
    if cob is None or churn is None:
        entrega = "segurar"
    elif cob >= 70 and churn <= 15:
        entrega = "promover"
    else:
        entrega = "segurar"
    if cob is None or cob < 80:
        qualidade = "segurar"
    else:
        qualidade = "promover"
    votos = (confiabilidade, entrega, qualidade)
    return {
        "confiabilidade": confiabilidade,
        "entrega": entrega,
        "qualidade": qualidade,
        "concordancia_plena": len(set(votos)) == 1,
        "divergencia": len(set(votos)) != 1,
        "par_confiabilidade_entrega": confiabilidade == entrega,
        "par_confiabilidade_qualidade": confiabilidade == qualidade,
        "par_entrega_qualidade": entrega == qualidade,
        "lacuna_incidentes": lacuna_inc,
    }
