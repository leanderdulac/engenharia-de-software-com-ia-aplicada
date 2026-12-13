"""BM25 com a saturação k1 e a normalização de comprimento b.

idf(t) = ln(1 + (N - df + 0.5) / (df + 0.5))
peso(tf, dl) = tf * (k1 + 1) / (tf + k1 * (1 - b + b * dl / avgdl))

O idf é o do índice inteiro. Um pré-filtro de metadados não refaz essa conta:
só restringe quem entra no ranque. Forma positiva do idf, a que evita peso
negativo quando df passa de N/2. A saturação e o b são o BM25 de Robertson
e Zaragoza; o lab não é um porte do Lucene.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

_AQUI = Path(__file__).resolve().parent
if str(_AQUI) not in sys.path:
    sys.path.insert(0, str(_AQUI))

from texto import tokenizar

K1 = 1.5
B = 0.75


class IndiceBM25:
    def __init__(self, chunks, k1: float = K1, b: float = B):
        self.k1 = k1
        self.b = b
        self.chunks = list(chunks)
        self.tf: dict[str, dict[str, int]] = {}
        self.dl: dict[str, int] = {}
        df: dict[str, int] = {}
        for ch in self.chunks:
            cont: dict[str, int] = {}
            for tok in tokenizar(ch.texto):
                cont[tok] = cont.get(tok, 0) + 1
            self.tf[ch.id] = cont
            self.dl[ch.id] = sum(cont.values()) or 1
            for tok in cont:
                df[tok] = df.get(tok, 0) + 1
        self.n = len(self.chunks)
        self.avgdl = (sum(self.dl.values()) / self.n) if self.n else 1.0
        self.idf = {
            tok: math.log(1.0 + (self.n - freq + 0.5) / (freq + 0.5))
            for tok, freq in df.items()
        }

    def pontuar(self, texto: str, chunk_id: str) -> float:
        cont = self.tf.get(chunk_id)
        if not cont:
            return 0.0
        dl = self.dl[chunk_id]
        norma = 1.0 - self.b + self.b * (dl / self.avgdl)
        total = 0.0
        for tok in tokenizar(texto):
            tf = cont.get(tok, 0)
            if tf == 0:
                continue
            idf = self.idf.get(tok, 0.0)
            total += idf * (tf * (self.k1 + 1.0)) / (tf + self.k1 * norma)
        return total

    def ranquear(self, texto: str, candidatos: list[str] | None = None) -> list[str]:
        alvos = [ch.id for ch in self.chunks] if candidatos is None else list(candidatos)
        pares = []
        for cid in alvos:
            nota = self.pontuar(texto, cid)
            if nota > 0.0:
                pares.append((nota, cid))
        pares.sort(key=lambda item: (-item[0], item[1]))
        return [cid for _, cid in pares]
