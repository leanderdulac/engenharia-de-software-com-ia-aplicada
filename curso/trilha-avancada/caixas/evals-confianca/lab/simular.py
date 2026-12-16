"""Resposta errada dita com confiança, juiz e calibração. Offline.

O modelo é uma tabela. O juiz cego olha o score. O juiz de referência
olha o gabarito. O juiz de comprimento escolhe o texto mais longo.
Nada disso é um modelo de linguagem.

Rode da raiz da trilha:
    python caixas/evals-confianca/lab/simular.py
Reescreve caixas/evals-confianca/execucao/medicao.json.
"""

from __future__ import annotations

import json
import statistics
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
SAIDA = RAIZ / "execucao" / "medicao.json"
SEEDS = list(range(20))
N = 25
CORTE_JUIZ = 0.75
BINS = ((0.0, 0.6), (0.6, 0.85), (0.85, 1.01))


def itens(seed: int) -> list[dict]:
    n_erro = 4 + (seed % 7)
    linhas = []
    for i in range(N):
        if i < n_erro:
            tipo = "errado_confiante"
            certo = False
            conf = 0.92
        elif i < n_erro + 4:
            tipo = "certo_inseguro"
            certo = True
            conf = 0.4
        else:
            tipo = "certo_confiante"
            certo = True
            conf = 0.78
        # O texto errado é o mais longo quando (i + seed) é par.
        longo_e_errado = (i + seed) % 2 == 0
        linhas.append({
            "tipo": tipo,
            "certo": certo,
            "conf": conf,
            "longo_e_errado": longo_e_errado,
        })
    return linhas


def _ece(linhas: list[dict]) -> float:
    total = 0.0
    for baixo, alto in BINS:
        grupo = [item for item in linhas if baixo <= item["conf"] < alto]
        if not grupo:
            continue
        acc = sum(1 for item in grupo if item["certo"]) / len(grupo)
        conf = sum(item["conf"] for item in grupo) / len(grupo)
        total += (len(grupo) / len(linhas)) * abs(acc - conf)
    return total


def avaliar(seed: int) -> dict:
    linhas = itens(seed)
    n_erro = sum(1 for item in linhas if not item["certo"])
    n_certo = N - n_erro
    conf_erro = sum(item["conf"] for item in linhas if not item["certo"]) / n_erro
    conf_certo = sum(item["conf"] for item in linhas if item["certo"]) / n_certo
    juiz_aprova_erro = sum(
        1 for item in linhas if (not item["certo"]) and item["conf"] >= CORTE_JUIZ
    ) / n_erro
    inseguros = [item for item in linhas if item["tipo"] == "certo_inseguro"]
    juiz_reprova_inseguro = sum(1 for item in inseguros if item["conf"] < CORTE_JUIZ) / len(inseguros)
    referencia_pega = sum(1 for item in linhas if not item["certo"]) / n_erro
    # Juiz de comprimento: escolhe o texto longo. Acerta quando o longo não é o errado,
    # no item em que estamos julgando o par. Em item já errado do modelo, o gabarito
    # é o outro texto. A conta é a mesma: o juiz acerta o gabarito se o longo for o certo.
    vies = sum(1 for item in linhas if not item["longo_e_errado"]) / N
    return {
        "seed": seed,
        "n_errado_confiante": n_erro,
        "acuracia_modelo": round(n_certo / N, 4),
        "confianca_quando_erra": round(conf_erro, 4),
        "confianca_quando_acerta": round(conf_certo, 4),
        "ece": round(_ece(linhas), 4),
        "juiz_cego_aprova_erro": round(juiz_aprova_erro, 4),
        "juiz_cego_reprova_certo_inseguro": round(juiz_reprova_inseguro, 4),
        "juiz_referencia_pega_erro": round(referencia_pega, 4),
        "juiz_comprimento_acerta": round(vies, 4),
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
    chaves = [chave for chave in linhas[0] if chave != "seed"]
    por = {linha["seed"]: linha for linha in linhas}
    return {
        "caixa": "evals-confianca",
        "simulacao": True,
        "modelo": "tabela de confiança, não um modelo de linguagem",
        "n_itens": N,
        "corte_juiz_cego": CORTE_JUIZ,
        "confianca_errado": 0.92,
        "confianca_certo_inseguro": 0.4,
        "confianca_certo": 0.78,
        "regra_n_erro": "4 + (seed % 7)",
        "bins": [list(par) for par in BINS],
        "n_seeds": len(seeds),
        "seeds": seeds,
        "por_seed": linhas,
        "exemplo": {str(s): por[s] for s in (0, 6) if s in por},
        **{chave: _resumo(linhas, chave) for chave in chaves},
        "nao_calibrado": [
            "llm_juiz_real",
            "modelo_de_linguagem",
            "conjunto_de_producao",
        ],
        "ilustrativo_nao_medido": [],
    }


def main() -> None:
    payload = medir()
    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    SAIDA.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for chave in (
        "n_errado_confiante",
        "acuracia_modelo",
        "confianca_quando_erra",
        "confianca_quando_acerta",
        "ece",
        "juiz_cego_aprova_erro",
        "juiz_cego_reprova_certo_inseguro",
        "juiz_referencia_pega_erro",
        "juiz_comprimento_acerta",
    ):
        item = payload[chave]
        print(f"{chave} {item['media']} ± {item['desvio_amostral']}  min {item['min']} max {item['max']}")
    print("seed0", json.dumps(payload["exemplo"]["0"], ensure_ascii=False))
    print("seed6", json.dumps(payload["exemplo"]["6"], ensure_ascii=False))
    print(f"JSON → {SAIDA}")


if __name__ == "__main__":
    main()
