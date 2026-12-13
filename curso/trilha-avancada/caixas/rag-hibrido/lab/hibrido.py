"""Fusão RRF, filtro de metadados e um passo de agente.

RRF (Cormack, Clarke e Buettcher): soma 1 / (k + posto), posto a partir de 1.
Listas truncadas no corte. Documento ausente de uma lista não ganha ponto dela.

O pós-filtro corta o top-k e só então aplica o predicado. O pré-filtro
restringe os candidatos e ranqueia dentro deles, com o idf já calculado
no corpus inteiro.

O agente dá um passo. Score baixo reformula o texto uma vez, pelas regras
desta caixa. Cobertura de metadados vazia relaxa o ambiente uma vez.
Sem evidência no segundo olhar, a resposta é nao_encontrado.
"""

from __future__ import annotations

import sys
from pathlib import Path

_AQUI = Path(__file__).resolve().parent
if str(_AQUI) not in sys.path:
    sys.path.insert(0, str(_AQUI))

from texto import tokenizar

K_RRF = 60
CORTE_RRF = 20
K_RECALL = 5
TAU_BM25 = 2.0
TAU_COSSENO = 0.55
REGRAS = {
    "morosidade": "atraso",
    "caixa": "checkout",
    "salvo-conduto": "token",
}


def fundir(lista_a: list[str], lista_b: list[str], k: int = K_RRF, corte: int = CORTE_RRF) -> list[str]:
    pontos: dict[str, float] = {}
    for lista in (lista_a[:corte], lista_b[:corte]):
        for posto, cid in enumerate(lista, start=1):
            pontos[cid] = pontos.get(cid, 0.0) + 1.0 / (k + posto)
    return sorted(pontos, key=lambda cid: (-pontos[cid], cid))


def casa(chunk, filtro: dict | None) -> bool:
    if not filtro:
        return True
    return all(getattr(chunk, chave) == valor for chave, valor in filtro.items())


def candidatos_de(chunks, filtro: dict | None) -> list[str] | None:
    if not filtro:
        return None
    return [ch.id for ch in chunks if casa(ch, filtro)]


def reformular(texto: str) -> tuple[str, bool]:
    novos = []
    mudou = False
    for tok in tokenizar(texto):
        if tok in REGRAS:
            novos.append(REGRAS[tok])
            mudou = True
        else:
            novos.append(tok)
    if not mudou:
        return texto, False
    return " ".join(novos), True


def _tops(texto, bm25, denso, candidatos):
    ids_bm = bm25.ranquear(texto, candidatos)
    ids_de, _ = denso.ranquear(texto, candidatos)
    bm_top = bm25.pontuar(texto, ids_bm[0]) if ids_bm else 0.0
    cos_top = denso.pontuar(texto, ids_de[0]) if ids_de else 0.0
    return ids_bm, ids_de, fundir(ids_bm, ids_de), bm_top, cos_top


def _evidencia(bm_top: float, cos_top: float) -> bool:
    return bm_top >= TAU_BM25 or cos_top >= TAU_COSSENO


def decidir(consulta: dict, chunks, bm25, denso) -> dict:
    filtro = consulta.get("filtro") or {}
    cands = candidatos_de(chunks, filtro or None)
    if cands is not None and len(cands) == 0:
        relax = {k: v for k, v in filtro.items() if k != "ambiente"}
        if relax != filtro and relax:
            ids_bm, ids_de, ids_rrf, bm_top, cos_top = _tops(consulta["texto"], bm25, denso, candidatos_de(chunks, relax))
            if _evidencia(bm_top, cos_top) and ids_rrf:
                return _pacote("relaxou_metadado", ids_rrf, bm_top, cos_top)
        return _pacote("nao_encontrado", [], 0.0, 0.0)
    ids_bm, ids_de, ids_rrf, bm_top, cos_top = _tops(
        consulta["texto"], bm25, denso, cands
    )
    if _evidencia(bm_top, cos_top) and ids_rrf:
        return _pacote("primeira", ids_rrf, bm_top, cos_top)
    novo, mudou = reformular(consulta["texto"])
    if not mudou:
        return _pacote("nao_encontrado", [], bm_top, cos_top)
    ids_bm2, ids_de2, ids_rrf2, bm2, cos2 = _tops(novo, bm25, denso, cands)
    if _evidencia(bm2, cos2) and ids_rrf2:
        return _pacote("reformulada", ids_rrf2, bm2, cos2)
    return _pacote("nao_encontrado", [], bm2, cos2)


def _pacote(decisao: str, ranking: list[str], bm_top: float, cos_top: float) -> dict:
    return {
        "decisao": decisao,
        "ranking": ranking,
        "bm25_top": bm_top,
        "cosseno_top": cos_top,
    }


def sobrepoem(anterior: str, seguinte: str, n: int = 20) -> bool:
    if len(anterior) < n or len(seguinte) < n:
        return False
    return anterior[-n:] in seguinte
