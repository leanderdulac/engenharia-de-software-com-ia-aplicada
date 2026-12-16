"""Mede o verificador em folhas sintéticas. Vinte seeds, 0..19.

Não é uma banca real. Não há candidato humano nesta medição.
A seed só decide, na folha apressada, quais cenários erram a técnica
e quais omitem o contraexemplo. A folha de referência e a folha que
sempre escolhe a tentadora não dependem da seed: entram uma vez.

Rode da raiz da trilha:
    python caixas/entrevista/lab/simular.py
Reescreve caixas/entrevista/execucao/medicao.json.
"""

from __future__ import annotations

import json
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from banco import CENARIOS, GABARITO, ids  # noqa: E402
from verificar import avaliar_folha  # noqa: E402

RAIZ = Path(__file__).resolve().parents[1]
SAIDA = RAIZ / "execucao" / "medicao.json"
SEEDS = list(range(20))


def _linha(cena_id: str, tecnica: str, just: str, contra: str) -> dict:
    return {
        "id": cena_id,
        "tecnica": tecnica,
        "justificativa": just,
        "quando_errada": contra,
    }


def folha_referencia() -> dict:
    return {
        "aluno": "referencia",
        "respostas": [
            _linha(
                cena["id"],
                GABARITO[cena["id"]]["tecnica"],
                GABARITO[cena["id"]]["justificativa"],
                GABARITO[cena["id"]]["quando_errada"],
            )
            for cena in CENARIOS
        ],
    }


def folha_tentadora() -> dict:
    return {
        "aluno": "sempre_tentadora",
        "respostas": [
            _linha(
                cena["id"],
                GABARITO[cena["id"]]["tentadora"],
                "escolhi a técnica que a pergunta empurra",
                "não disse em que a escolha quebra",
            )
            for cena in CENARIOS
        ],
    }


def folha_vazia() -> dict:
    return {
        "aluno": "",
        "respostas": [
            _linha(cena["id"], "", "", "")
            for cena in CENARIOS
        ],
    }


def folha_apressada(seed: int) -> dict:
    respostas = []
    for indice, cena in enumerate(CENARIOS):
        g = GABARITO[cena["id"]]
        erra = (seed + 3 * indice) % 7 == 0
        omite = (2 * seed + indice) % 5 == 0
        if erra:
            tecnica = g["tentadora"]
            just = "escolhi a técnica que a pergunta empurra"
        else:
            tecnica = g["tecnica"]
            just = g["justificativa"]
        contra = "" if omite else g["quando_errada"]
        respostas.append(_linha(cena["id"], tecnica, just, contra))
    return {"aluno": f"apressada-{seed}", "respostas": respostas}


def _taxas(resultado: dict) -> dict:
    n = resultado["n"]
    return {
        "taxa_tecnica": round(resultado["tecnica_certa"] / n, 4),
        "taxa_justificativa": round(resultado["justificativa_ok"] / n, 4),
        "taxa_contra": round(resultado["contra_ok"] / n, 4),
        "taxa_completa": round(resultado["completo"] / n, 4),
        "aprovada": 1 if resultado["aprovada"] else 0,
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
    referencia = _taxas(avaliar_folha(folha_referencia()))
    tentadora = _taxas(avaliar_folha(folha_tentadora()))
    vazia = _taxas(avaliar_folha(folha_vazia()))
    linhas = []
    for seed in seeds:
        resultado = avaliar_folha(folha_apressada(seed))
        errou = [item["id"] for item in resultado["itens"] if not item["tecnica_ok"]]
        omitiu = [item["id"] for item in resultado["itens"] if not item["contra_ok"]]
        linhas.append({
            "seed": seed,
            **_taxas(resultado),
            "errou_tecnica": errou,
            "omitiu_contra": omitiu,
        })
    chaves = [
        "taxa_tecnica",
        "taxa_justificativa",
        "taxa_contra",
        "taxa_completa",
        "aprovada",
    ]
    return {
        "caixa": "entrevista-quando-usar",
        "simulacao": True,
        "o_que_e": "verificador offline em folhas sintéticas, não uma banca",
        "n_cenarios": len(CENARIOS),
        "cenarios": ids(),
        "n_seeds": len(seeds),
        "seeds": seeds,
        "regra_apressada": {
            "erra_tecnica": "(seed + 3 * indice) % 7 == 0",
            "omite_contra": "(2 * seed + indice) % 5 == 0",
        },
        "referencia": referencia,
        "sempre_tentadora": tentadora,
        "folha_vazia": vazia,
        "por_seed": [{chave: linha[chave] for chave in ("seed", *chaves)} for linha in linhas],
        "exemplo": {"0": {"errou_tecnica": linhas[0]["errou_tecnica"], "omitiu_contra": linhas[0]["omitiu_contra"]}},
        **{f"apressada_{chave}": _resumo(linhas, chave) for chave in chaves},
        "nao_calibrado": [
            "banca_real",
            "candidato_humano",
            "llm_real",
            "taxa_de_aprovacao_de_entrevista",
        ],
        "ilustrativo_nao_medido": [],
    }


def main() -> None:
    payload = medir()
    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    SAIDA.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"referencia completa {payload['referencia']['taxa_completa']}")
    print(f"tentadora tecnica {payload['sempre_tentadora']['taxa_tecnica']}")
    print(f"vazia completa {payload['folha_vazia']['taxa_completa']}")
    for chave in (
        "apressada_taxa_tecnica",
        "apressada_taxa_justificativa",
        "apressada_taxa_contra",
        "apressada_taxa_completa",
        "apressada_aprovada",
    ):
        item = payload[chave]
        print(f"{chave} {item['media']} ± {item['desvio_amostral']}  min {item['min']} max {item['max']}")
    print("exemplo", json.dumps(payload["exemplo"], ensure_ascii=False))
    print(f"JSON → {SAIDA}")


if __name__ == "__main__":
    main()
