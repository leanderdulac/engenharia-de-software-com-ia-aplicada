"""Projeção densa determinística e um grafo aproximado no estilo HNSW.

Não é embedding neural. Cada token de um léxico fixo acende um conceito.
O resto da direção é trigrama de caractere com hash FNV-1a (não usa hash()
do Python, que muda por processo). Cosseno é o produto, com vetor unitário.

O grafo é didático, no formato de camadas do HNSW: nível geométrico com
teto, cada camada liga os M vizinhos exatos (cosseno) nos dois sentidos,
e a busca desce gulosa com fila ef. Não é a inserção incremental do paper
nem a heurística de diversidade de vizinhos. O erro que o lab mede é o
da busca com ef curto, não uma aresta órfã. Não é índice de produção.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

_AQUI = Path(__file__).resolve().parent
if str(_AQUI) not in sys.path:
    sys.path.insert(0, str(_AQUI))

from texto import letras, tokenizar

CONCEITOS: dict[str, tuple[str, ...]] = {
    "latencia": ("latencia", "atraso", "lentidao", "p95"),
    "pagamento": ("pagamento", "cobranca", "checkout", "estorno"),
    "fila": ("fila", "backlog", "consumer", "retencao", "enfileirar"),
    "sessao": ("sessao", "token", "expiracao", "login"),
    "catalogo": ("catalogo", "indice", "sku", "busca"),
    "idempotencia": ("idempotencia", "duplicidade"),
    "observabilidade": ("observabilidade", "alerta", "painel"),
    "implantacao": ("implantacao", "rollback", "canario"),
    "estoque": ("estoque", "reserva", "deposito"),
    "reconcilia": ("reconciliacao", "extrato", "divergencia"),
}
ORDEM = tuple(CONCEITOS)
CONCEITO_DE = {tok: i for i, nome in enumerate(ORDEM) for tok in CONCEITOS[nome]}
N_CHAR = 128
PESO_CHAR = 0.4
DIM = len(ORDEM) + N_CHAR

M_GRAFO = 6
EF_BUSCA = 8
NIVEL_MAX = 3


def _fnv(texto: str) -> int:
    acc = 2166136261
    for ch in texto:
        acc ^= ord(ch)
        acc = (acc * 16777619) & 0xFFFFFFFF
    return acc


def _unitario(vals: list[float]) -> list[float]:
    norma = math.sqrt(sum(v * v for v in vals))
    if norma == 0.0:
        return vals
    return [v / norma for v in vals]


def projetar(texto: str) -> list[float]:
    conc = [0.0] * len(ORDEM)
    for tok in tokenizar(texto):
        idx = CONCEITO_DE.get(tok)
        if idx is not None:
            conc[idx] += 1.0
    conc = _unitario(conc)
    char = [0.0] * N_CHAR
    cru = letras(texto)
    for i in range(max(0, len(cru) - 2)):
        char[_fnv(cru[i : i + 3]) % N_CHAR] += 1.0
    char = [c * PESO_CHAR for c in _unitario(char)]
    return _unitario(conc + char)


def cosseno(a: list[float], b: list[float]) -> float:
    return sum(x * y for x, y in zip(a, b))


class IndiceDenso:
    def __init__(self, chunks):
        self.chunks = list(chunks)
        self.vetor = {ch.id: projetar(ch.texto) for ch in self.chunks}
        self.distancias = 0

    def pontuar(self, texto: str, chunk_id: str) -> float:
        return cosseno(projetar(texto), self.vetor[chunk_id])

    def ranquear(self, texto: str, candidatos: list[str] | None = None) -> tuple[list[str], int]:
        consulta = projetar(texto)
        alvos = [ch.id for ch in self.chunks] if candidatos is None else list(candidatos)
        self.distancias = 0
        pares = []
        for cid in alvos:
            self.distancias += 1
            nota = cosseno(consulta, self.vetor[cid])
            if nota > 0.0:
                pares.append((nota, cid))
        pares.sort(key=lambda item: (-item[0], item[1]))
        return [cid for _, cid in pares], self.distancias


class GrafoHNSW:
    """Camadas no estilo HNSW. A contagem de distâncias só sobe em `buscar`."""

    def __init__(self, vetor: dict[str, list[float]], rng, m: int = M_GRAFO):
        self.vetor = vetor
        self.m = m
        self.ef_s = EF_BUSCA
        self.mult = 1.0 / math.log(m)
        self.nivel = {cid: self._nivel_de(rng) for cid in sorted(vetor)}
        self.vizinhos: dict[str, dict[int, list[str]]] = {
            cid: {cam: [] for cam in range(self.nivel[cid] + 1)} for cid in self.nivel
        }
        self.entrada = min(self.nivel, key=lambda cid: (-self.nivel[cid], cid)) if self.nivel else None
        self._contar = False
        self.distancias = 0
        teto = max(self.nivel.values()) if self.nivel else 0
        for camada in range(teto + 1):
            nos = [cid for cid, nivel in self.nivel.items() if nivel >= camada]
            for cid in nos:
                self._ligar_knn(cid, nos, camada)
        for cams in self.vizinhos.values():
            for camada, lista in cams.items():
                cams[camada] = sorted(set(lista))

    def _nivel_de(self, rng) -> int:
        u = max(rng.random(), 1e-12)
        return min(NIVEL_MAX, int(-math.log(u) * self.mult))

    def _aresta(self, origem: str, destino: str, camada: int) -> None:
        lista = self.vizinhos[origem].setdefault(camada, [])
        if destino not in lista:
            lista.append(destino)

    def _ligar_knn(self, origem: str, nos: list[str], camada: int) -> None:
        base = self.vetor[origem]
        pares = []
        for outro in nos:
            if outro == origem:
                continue
            pares.append((1.0 - cosseno(base, self.vetor[outro]), outro))
        pares.sort()
        for _, outro in pares[: self.m]:
            self._aresta(origem, outro, camada)
            self._aresta(outro, origem, camada)

    def _dist(self, consulta: list[float], cid: str) -> float:
        if self._contar:
            self.distancias += 1
        return 1.0 - cosseno(consulta, self.vetor[cid])

    def _buscar_camada(self, consulta: list[float], entrada: str, camada: int, ef: int) -> list[str]:
        vistos = {entrada}
        candidatos = [(self._dist(consulta, entrada), entrada)]
        resultado = list(candidatos)
        while candidatos:
            candidatos.sort()
            dist, atual = candidatos.pop(0)
            resultado.sort()
            pior = resultado[-1][0] if len(resultado) >= ef else math.inf
            if dist > pior:
                break
            for viz in self.vizinhos[atual].get(camada, []):
                if viz in vistos:
                    continue
                vistos.add(viz)
                dv = self._dist(consulta, viz)
                if len(resultado) < ef or dv < resultado[-1][0]:
                    candidatos.append((dv, viz))
                    resultado.append((dv, viz))
                    resultado.sort()
                    if len(resultado) > ef:
                        resultado = resultado[:ef]
        resultado.sort()
        return [cid for _, cid in resultado]

    def buscar(self, consulta: list[float], k: int = 5) -> tuple[list[str], int]:
        if self.entrada is None:
            return [], 0
        self.distancias = 0
        self._contar = True
        ep = self.entrada
        for camada in range(self.nivel[ep], 0, -1):
            achados = self._buscar_camada(consulta, ep, camada, 1)
            ep = achados[0]
        base = self._buscar_camada(consulta, ep, 0, max(self.ef_s, k))
        self._contar = False
        return base[:k], self.distancias

    def retrato(self) -> dict[str, object]:
        teto = max(self.nivel.values()) if self.nivel else 0
        nos = [sum(1 for nivel in self.nivel.values() if nivel >= cam) for cam in range(teto + 1)]
        entrada = self.entrada or ""
        graus = [len(self.vizinhos[cid].get(0, [])) for cid in self.vizinhos]
        return {
            "entrada": entrada,
            "nos_por_camada": nos,
            "vizinhos_entrada_camada_0": sorted(self.vizinhos.get(entrada, {}).get(0, [])),
            "grau_medio_camada_0": (sum(graus) / len(graus)) if graus else 0.0,
        }
