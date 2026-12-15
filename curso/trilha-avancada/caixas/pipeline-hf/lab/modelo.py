"""Modelo de brinquedo desta caixa: classificador de sentimento binário.

Não é um Transformer e não baixa peso nenhum. Ele existe para a caixa poder
medir, offline e só com biblioteca padrão, o que um `pipeline()` esconde:
tokenização, truncamento, padding com máscara, logits, softmax e o mapa
índice -> rótulo. Os pesos são um léxico fixo escrito à mão.
"""

from __future__ import annotations

import math
import re

ROTULOS = ["NEGATIVO", "POSITIVO"]

# token -> (contribuição ao logit NEGATIVO, contribuição ao logit POSITIVO)
LEXICO: dict[str, tuple[float, float]] = {
    # inglês (o "treino" do brinquedo é majoritariamente EN, de propósito)
    "good": (-0.4, 1.6), "great": (-0.6, 2.2), "excellent": (-0.8, 2.6),
    "love": (-0.5, 2.0), "fast": (-0.2, 1.0), "easy": (-0.2, 1.1),
    "happy": (-0.4, 1.8), "best": (-0.6, 2.4), "works": (-0.1, 0.8),
    "bad": (1.6, -0.4), "terrible": (2.6, -0.8), "slow": (1.2, -0.3),
    "broken": (2.2, -0.6), "hate": (2.0, -0.5), "worst": (2.4, -0.6),
    "bug": (1.4, -0.3), "error": (1.3, -0.3), "fail": (1.8, -0.5),
    "the": (0.0, 0.0), "a": (0.0, 0.0), "is": (0.0, 0.0), "it": (0.0, 0.0),
    "this": (0.0, 0.0), "and": (0.0, 0.0), "very": (0.1, 0.1),
    "not": (0.9, -0.9), "but": (0.2, -0.2),
    # português: só uma parte entrou no "treino"
    "bom": (-0.4, 1.5), "ótimo": (-0.7, 2.3), "rápido": (-0.2, 1.0),
    "ruim": (1.6, -0.4), "lento": (1.2, -0.3), "erro": (1.3, -0.3),
    "o": (0.0, 0.0), "a": (0.0, 0.0), "é": (0.0, 0.0), "muito": (0.1, 0.1),
    "não": (0.9, -0.9), "mas": (0.2, -0.2),
}

VOCAB = {tok: i + 2 for i, tok in enumerate(sorted(LEXICO))}
PAD_ID = 0
UNK_ID = 1
BIAS = (0.05, -0.05)

_TOKEN = re.compile(r"\w+|[^\w\s]", re.UNICODE)


def tokenizar(texto: str) -> list[str]:
    """Minúsculas + palavras/pontuação. É o passo que o pipeline esconde."""
    return _TOKEN.findall(texto.lower())


def codificar(tokens: list[str]) -> tuple[list[int], int]:
    """Tokens -> ids. Devolve também quantos caíram em [UNK]."""
    ids, unk = [], 0
    for tok in tokens:
        if tok in VOCAB:
            ids.append(VOCAB[tok])
        else:
            ids.append(UNK_ID)
            unk += 1
    return ids, unk


def logits(ids: list[int], mascara: list[int] | None = None) -> tuple[float, float]:
    """Soma das contribuições, ignorando padding via máscara de atenção."""
    neg, pos = BIAS
    inverso = {i: t for t, i in VOCAB.items()}
    for posicao, id_ in enumerate(ids):
        if mascara is not None and mascara[posicao] == 0:
            continue
        tok = inverso.get(id_)
        if tok is None:  # PAD ou UNK não contribuem
            continue
        dn, dp = LEXICO[tok]
        neg += dn
        pos += dp
    return neg, pos


def softmax(valores: tuple[float, float], temperatura: float = 1.0) -> tuple[float, float]:
    m = max(v / temperatura for v in valores)
    exps = [math.exp(v / temperatura - m) for v in valores]
    total = sum(exps)
    return exps[0] / total, exps[1] / total


def pipeline(texto: str, top_k: int = 1, max_len: int = 8) -> list[dict]:
    """A caixa-preta: entra texto, sai [{'label': ..., 'score': ...}].

    Por dentro, nesta ordem: tokenizar, truncar em max_len, codificar,
    logits, softmax, ordenar por score, mapear índice -> rótulo.
    Nenhum desses passos aparece na saída — é esse o ponto da caixa.
    """
    tokens = tokenizar(texto)[:max_len]  # truncamento silencioso
    ids, _unk = codificar(tokens)
    probs = softmax(logits(ids))
    ordem = sorted(range(len(ROTULOS)), key=lambda i: probs[i], reverse=True)
    return [{"label": ROTULOS[i], "score": probs[i]} for i in ordem[:top_k]]


def manual(texto: str, max_len: int | None = None, temperatura: float = 1.0) -> dict:
    """O mesmo caminho, com cada passo exposto para inspeção."""
    tokens = tokenizar(texto)
    truncados = 0
    if max_len is not None and len(tokens) > max_len:
        truncados = len(tokens) - max_len
        tokens = tokens[:max_len]
    ids, unk = codificar(tokens)
    lg = logits(ids)
    probs = softmax(lg, temperatura)
    melhor = max(range(len(ROTULOS)), key=lambda i: probs[i])
    return {
        "tokens": tokens,
        "ids": ids,
        "unk": unk,
        "truncados": truncados,
        "logits": lg,
        "probs": probs,
        "label": ROTULOS[melhor],
        "score": probs[melhor],
    }
