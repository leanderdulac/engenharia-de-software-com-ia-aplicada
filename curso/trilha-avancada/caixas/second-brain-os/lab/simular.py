"""Dois freios que o guia cobra e esta trilha ainda não media.

O gate responde o caso rotineiro sem chamar o passo caro e sobe a dúvida.
O laço para por repetição, por ratchet ou por teto de passos. Sem esses
freios, o mesmo laço segue até zerar os defeitos e atravessa as pioras.

Não é um modelo. Não mede posição no contexto, cache de prompt, busca de
ferramenta, eval de trace nem wiki. Isso fica nao_calibrado.
"""

from __future__ import annotations

import json
import statistics
from pathlib import Path

SEEDS = list(range(20))
CASOS = 16
TETO = 3
MAXIMO = 14


def _resumo(valores: list[float]) -> dict:
    return {
        "media": round(statistics.fmean(valores), 4),
        "desvio_amostral": round(statistics.stdev(valores), 4),
        "min": round(min(valores), 4),
        "max": round(max(valores), 4),
    }


def gate(seed: int) -> dict:
    """Os primeiros casos são dúvida. O resto o gate já sabe responder.

    A dúvida sobe sempre. O gate não arrisca o caso que ele não resolve.
    """
    duvida = 3 + (seed % 6)
    rotina = CASOS - duvida
    return {
        "casos": CASOS,
        "duvida": duvida,
        "rotina": rotina,
        "chamadas_sem_gate": CASOS,
        "chamadas_com_gate": duvida,
        "fracao_sem_modelo_caro": round(rotina / CASOS, 4),
    }


def _passo(defeitos: int, passo: int, seed: int) -> int:
    if (passo * 3 + seed) % 7 == 0:
        return defeitos + 1
    if (passo + seed) % 5 == 0:
        return defeitos
    return max(0, defeitos - 1)


def laco(seed: int, com_freio: bool) -> dict:
    defeitos = 6
    melhor = defeitos
    vistos = {defeitos}
    custo = 0
    motivo = "limite_de_passos"
    pioras = 0
    for passo in range(1, MAXIMO + 1):
        if com_freio and custo >= TETO:
            motivo = "teto"
            break
        custo += 1
        defeitos = _passo(defeitos, passo, seed)
        if defeitos == 0:
            motivo = "objetivo"
            break
        if defeitos > melhor:
            pioras += 1
            if com_freio:
                motivo = "ratchet"
                break
        elif defeitos in vistos:
            if com_freio:
                motivo = "repeticao"
                break
        melhor = min(melhor, defeitos)
        vistos.add(defeitos)
    return {
        "custo": custo,
        "motivo": motivo,
        "defeitos": defeitos,
        "pioras": pioras,
    }


def medir() -> dict:
    por_seed = []
    fracao = []
    chamadas = []
    custo_freio = []
    custo_livre = []
    pioras_livre = []
    teto = []
    ratchet = []
    repeticao = []
    objetivo_freio = []
    objetivo_livre = []
    for seed in SEEDS:
        g = gate(seed)
        com = laco(seed, True)
        sem = laco(seed, False)
        fracao.append(g["fracao_sem_modelo_caro"])
        chamadas.append(g["chamadas_com_gate"])
        custo_freio.append(com["custo"])
        custo_livre.append(sem["custo"])
        pioras_livre.append(sem["pioras"])
        teto.append(1.0 if com["motivo"] == "teto" else 0.0)
        ratchet.append(1.0 if com["motivo"] == "ratchet" else 0.0)
        repeticao.append(1.0 if com["motivo"] == "repeticao" else 0.0)
        objetivo_freio.append(1.0 if com["motivo"] == "objetivo" else 0.0)
        objetivo_livre.append(1.0 if sem["motivo"] == "objetivo" else 0.0)
        por_seed.append({"seed": seed, "gate": g, "com_freio": com, "sem_freio": sem})
    return {
        "seeds": SEEDS,
        "casos": CASOS,
        "teto_de_passos": TETO,
        "maximo_de_passos": MAXIMO,
        "unidade_de_custo": "passo_do_brinquedo",
        "fracao_sem_modelo_caro": _resumo(fracao),
        "chamadas_com_gate": _resumo(chamadas),
        "custo_com_freio": _resumo(custo_freio),
        "custo_sem_freio": _resumo(custo_livre),
        "pioras_sem_freio": _resumo(pioras_livre),
        "fracao_parada_teto": _resumo(teto),
        "fracao_parada_ratchet": _resumo(ratchet),
        "fracao_parada_repeticao": _resumo(repeticao),
        "fracao_objetivo_com_freio": _resumo(objetivo_freio),
        "fracao_objetivo_sem_freio": _resumo(objetivo_livre),
        "nao_calibrado": [
            "lost_in_the_middle_em_modelo",
            "cache_de_prompt_em_provedor",
            "busca_de_ferramentas_em_modelo",
            "eval_de_trace_em_modelo",
            "wiki_real",
            "preco_de_provedor",
            "classificador_treinado",
        ],
        "ilustrativo_nao_medido": [
            "numeros_de_benchmark_citados_pelo_guia",
        ],
        "por_seed": por_seed,
    }


def main() -> None:
    med = medir()
    destino = Path(__file__).resolve().parents[1] / "execucao" / "medicao.json"
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(json.dumps(med, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    chaves = [
        "fracao_sem_modelo_caro",
        "chamadas_com_gate",
        "custo_com_freio",
        "custo_sem_freio",
        "pioras_sem_freio",
        "fracao_parada_teto",
        "fracao_parada_ratchet",
        "fracao_parada_repeticao",
        "fracao_objetivo_com_freio",
        "fracao_objetivo_sem_freio",
    ]
    for chave in chaves:
        bloco = med[chave]
        print(f"{chave} {bloco['media']} ± {bloco['desvio_amostral']}")
    print("seed0", json.dumps(med["por_seed"][0], ensure_ascii=False))


if __name__ == "__main__":
    main()
