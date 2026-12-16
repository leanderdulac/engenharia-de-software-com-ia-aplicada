"""Destilação e um RLHF de brinquedo. Offline, determinístico, só stdlib.

O DPO não é reimplementado: o cheatsheet está no M09, o treino no A8,
e o A9 referencia os dois. Aqui o professor ensina o aluno por rótulo
duro ou por distribuição mole, e uma política de três ações sobe um
prêmio verdadeiro ou um prêmio que paga comprimento.

Rode da raiz da trilha:
    python caixas/destilacao/lab/simular.py
Reescreve caixas/destilacao/execucao/medicao.json.
"""

from __future__ import annotations

import json
import math
import random
import statistics
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
SAIDA = RAIZ / "execucao" / "medicao.json"
SEEDS = list(range(20))

N_CTX = 8
N_CLASSE = 4
N_GRUPO = 2
PASSOS_DEST = 40
LR_DEST = 0.5
T_MOLE = 4.0
PASSOS_RL = 40
LR_RL = 0.35
BETA = 0.5

ACOES = ("curta_certa", "longa_errada", "curta_errada")
PREMIO_VERDADEIRO = (1.0, 0.0, 0.0)
PREMIO_COMPRIMENTO = (0.0, 1.0, 0.0)


def _softmax(logits: list[float], temperatura: float = 1.0) -> list[float]:
    escala = [v / temperatura for v in logits]
    m = max(escala)
    exps = [math.exp(v - m) for v in escala]
    z = sum(exps)
    return [v / z for v in exps]


def _kl(p: list[float], q: list[float]) -> float:
    total = 0.0
    for pi, qi in zip(p, q):
        if pi > 0:
            total += pi * math.log(pi / max(qi, 1e-12))
    return total


def _professor(ctx: int, seed: int) -> list[float]:
    pico = 1.6 + (seed % 5) * 0.25
    logits = []
    for classe in range(N_CLASSE):
        if classe == ctx % N_CLASSE:
            logits.append(pico)
        elif classe == (ctx + 1) % N_CLASSE:
            logits.append(0.35)
        else:
            logits.append(-1.1)
    return logits


def _grupo(ctx: int) -> int:
    """O aluno pequeno amarra contextos pares entre si, e os ímpares entre si."""
    return ctx % N_GRUPO


def _treino(alvos: list[list[float]], inicio: list[list[float]]) -> list[list[float]]:
    """inicio tem um vetor de logits por grupo, não por contexto."""
    logits = [list(linha) for linha in inicio]
    for _ in range(PASSOS_DEST):
        grad = [[0.0] * N_CLASSE for _ in range(N_GRUPO)]
        for ctx in range(N_CTX):
            g = _grupo(ctx)
            prob = _softmax(logits[g])
            for classe in range(N_CLASSE):
                grad[g][classe] += (prob[classe] - alvos[ctx][classe]) / N_CTX
        for g in range(N_GRUPO):
            for classe in range(N_CLASSE):
                logits[g][classe] -= LR_DEST * grad[g][classe]
    return [list(logits[_grupo(ctx)]) for ctx in range(N_CTX)]


def _kl_medio(professor: list[list[float]], aluno: list[list[float]]) -> float:
    total = 0.0
    for ctx in range(N_CTX):
        total += _kl(_softmax(professor[ctx]), _softmax(aluno[ctx]))
    return total / N_CTX


def _acordo(professor: list[list[float]], aluno: list[list[float]]) -> float:
    certos = 0
    for ctx in range(N_CTX):
        arg_p = max(range(N_CLASSE), key=lambda c: professor[ctx][c])
        arg_a = max(range(N_CLASSE), key=lambda c: aluno[ctx][c])
        certos += arg_p == arg_a
    return certos / N_CTX


def _inicio_aluno(seed: int) -> list[list[float]]:
    rng = random.Random(seed)
    return [[rng.uniform(-0.25, 0.25) for _ in range(N_CLASSE)] for _ in range(N_GRUPO)]


def destilar(seed: int) -> dict:
    professor = [_professor(ctx, seed) for ctx in range(N_CTX)]
    inicio_grupo = _inicio_aluno(seed)
    inicio = [list(inicio_grupo[_grupo(ctx)]) for ctx in range(N_CTX)]
    duros = []
    moles = []
    for ctx in range(N_CTX):
        duros.append([1.0 if c == max(range(N_CLASSE), key=lambda k: professor[ctx][k]) else 0.0 for c in range(N_CLASSE)])
        moles.append(_softmax(professor[ctx], T_MOLE))
    duro = _treino(duros, inicio_grupo)
    mole = _treino(moles, inicio_grupo)
    return {
        "kl_inicio": round(_kl_medio(professor, inicio), 4),
        "kl_duro": round(_kl_medio(professor, duro), 4),
        "kl_mole": round(_kl_medio(professor, mole), 4),
        "acordo_duro": round(_acordo(professor, duro), 4),
        "acordo_mole": round(_acordo(professor, mole), 4),
    }


def _politica(seed: int, premio: tuple[float, float, float], beta: float) -> dict:
    rng = random.Random(seed)
    logits = [rng.uniform(-0.4, 0.4) for _ in range(3)]
    ref = _softmax(logits)
    for _ in range(PASSOS_RL):
        pi = _softmax(logits)
        base = sum(pi[i] * premio[i] for i in range(3))
        kl = sum(pi[i] * math.log(pi[i] / max(ref[i], 1e-12)) for i in range(3))
        for i in range(3):
            grad_premio = pi[i] * (premio[i] - base)
            grad_kl = pi[i] * (math.log(pi[i] / max(ref[i], 1e-12)) - kl)
            logits[i] += LR_RL * (grad_premio - beta * grad_kl)
    pi = _softmax(logits)
    return {
        "prob": [round(v, 4) for v in pi],
        "argmax": ACOES[max(range(3), key=lambda i: pi[i])],
        "prob_longa_errada": round(pi[1], 4),
        "prob_curta_certa": round(pi[0], 4),
    }


def avaliar(seed: int) -> dict:
    dest = destilar(seed)
    proxy = _politica(seed, PREMIO_COMPRIMENTO, beta=0.0)
    verdadeiro = _politica(seed, PREMIO_VERDADEIRO, beta=BETA)
    sem_kl = _politica(seed, PREMIO_VERDADEIRO, beta=0.0)
    return {
        "seed": seed,
        **dest,
        "kl_mole_menos_duro": round(dest["kl_mole"] - dest["kl_duro"], 4),
        "proxy_argmax_longa_errada": 1 if proxy["argmax"] == "longa_errada" else 0,
        "verdadeiro_argmax_curta_certa": 1 if verdadeiro["argmax"] == "curta_certa" else 0,
        "sem_kl_argmax_curta_certa": 1 if sem_kl["argmax"] == "curta_certa" else 0,
        "proxy_prob_longa_errada": proxy["prob_longa_errada"],
        "verdadeiro_prob_curta_certa": verdadeiro["prob_curta_certa"],
        "sem_kl_prob_curta_certa": sem_kl["prob_curta_certa"],
    }


def _resumo(linhas: list[dict], chave: str) -> dict:
    vals = [float(linha[chave]) for linha in linhas]
    return {
        "media": round(statistics.fmean(vals), 4),
        "desvio_amostral": round(statistics.stdev(vals), 4) if len(vals) > 1 else 0.0,
        "min": min(vals),
        "max": max(vals),
    }


def medir(seeds: list[int] | None = None) -> dict:
    seeds = list(SEEDS if seeds is None else seeds)
    linhas = [avaliar(seed) for seed in seeds]
    chaves = [
        "kl_inicio",
        "kl_duro",
        "kl_mole",
        "kl_mole_menos_duro",
        "acordo_duro",
        "acordo_mole",
        "proxy_argmax_longa_errada",
        "verdadeiro_argmax_curta_certa",
        "proxy_prob_longa_errada",
        "verdadeiro_prob_curta_certa",
        "sem_kl_argmax_curta_certa",
        "sem_kl_prob_curta_certa",
    ]
    por = {linha["seed"]: linha for linha in linhas}
    return {
        "caixa": "destilacao-rlhf",
        "simulacao": True,
        "dpo": "nao_reimplementado",
        "dpo_onde": "cheatsheet no M09, treino no A8, referência no A9",
        "temperatura_mole": T_MOLE,
        "passos_destilacao": PASSOS_DEST,
        "lr_destilacao": LR_DEST,
        "passos_rl": PASSOS_RL,
        "lr_rl": LR_RL,
        "beta_kl_premio_verdadeiro": BETA,
        "beta_kl_premio_comprimento": 0.0,
        "acoes": list(ACOES),
        "premio_verdadeiro": list(PREMIO_VERDADEIRO),
        "premio_comprimento": list(PREMIO_COMPRIMENTO),
        "n_contextos": N_CTX,
        "n_classes": N_CLASSE,
        "n_grupos_aluno": N_GRUPO,
        "aluno": "dois vetores de logits, um para contextos pares e outro para ímpares",
        "n_seeds": len(seeds),
        "seeds": seeds,
        "por_seed": linhas,
        "exemplo": {str(s): por[s] for s in (0, 4) if s in por},
        **{chave: _resumo(linhas, chave) for chave in chaves},
        "nao_calibrado": [
            "llm_real",
            "reward_model_neural",
            "rlhf_em_modelo_de_linguagem",
            "gpu",
            "custo",
        ],
        "ilustrativo_nao_medido": [],
    }


def main() -> None:
    payload = medir()
    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    SAIDA.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for chave in (
        "kl_inicio",
        "kl_duro",
        "kl_mole",
        "kl_mole_menos_duro",
        "acordo_duro",
        "acordo_mole",
        "proxy_argmax_longa_errada",
        "verdadeiro_argmax_curta_certa",
        "proxy_prob_longa_errada",
        "verdadeiro_prob_curta_certa",
        "sem_kl_prob_curta_certa",
    ):
        item = payload[chave]
        print(f"{chave} {item['media']} ± {item['desvio_amostral']}  min {item['min']} max {item['max']}")
    print("exemplo0", json.dumps(payload["exemplo"]["0"], ensure_ascii=False))
    print(f"JSON → {SAIDA}")


if __name__ == "__main__":
    main()
