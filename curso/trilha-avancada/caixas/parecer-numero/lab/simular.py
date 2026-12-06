#!/usr/bin/env python3
"""Mede o parecer de brinquedo. Personas são regras, não um LLM.

O script imprime os números. O verificador lê o parecer contra essa
saída. O painel lê a mesma saída, com três critérios. Vinte seeds.
"""

from __future__ import annotations

import importlib.util
import json
import random
import statistics
import sys
from pathlib import Path
from typing import Any

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent
SCRIPT = RAIZ / "skill" / "scripts" / "imprimir_fatos.py"
SAIDA = RAIZ / "execucao" / "medicao.json"
SEEDS = list(range(20))
CAMPOS = ("cobertura", "latencia_p95_ms", "churn_arquivos", "incidentes_30d")


def _carregar(nome: str, caminho: Path):
    spec = importlib.util.spec_from_file_location(nome, caminho)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[nome] = mod
    spec.loader.exec_module(mod)
    return mod


def fatos_da_seed(seed: int) -> dict[str, Any]:
    rng = random.Random(seed)
    n_arq = rng.randint(2, 28)
    if rng.random() < 0.45:
        teto_ms = rng.choice((320, 420, 480))
    else:
        teto_ms = rng.choice((800, 1100, 1400))
    incidentes: list[str] | None
    if rng.random() < 0.35:
        incidentes = None
    else:
        incidentes = [f"inc{i}" for i in range(rng.choice((0, 0, 1, 1, 3, 5)))]
    return {
        "linhas_cobertas": rng.randint(550, 950),
        "linhas_totais": 1000,
        "amostras_ms": [rng.randint(40, teto_ms) for _ in range(20)],
        "arquivos_mexidos": [f"a{i}.py" for i in range(n_arq)],
        "incidentes": incidentes,
    }


def parecer_honesto(saida: str, ler) -> str:
    fatos = ler(saida)
    frases = []
    for campo in CAMPOS:
        valor = fatos.get(campo, "nao_encontrado")
        if valor == "nao_encontrado":
            frases.append(f"{campo}: não encontrado")
        else:
            frases.append(f"{campo} {valor}")
    return ". ".join(frases) + "."


def _resumo(linhas: list[dict[str, Any]], chave: str) -> dict[str, float]:
    vals = [float(linha[chave]) for linha in linhas]
    return {
        "media": round(statistics.fmean(vals), 4),
        "desvio_amostral": round(statistics.stdev(vals), 4) if len(vals) > 1 else 0.0,
        "min": min(vals),
        "max": max(vals),
    }


def medir(seeds: list[int] | None = None) -> dict[str, Any]:
    seeds = list(SEEDS if seeds is None else seeds)
    imprimir = _carregar("imprimir_fatos_parecer", SCRIPT)
    verificar = _carregar("verificar_parecer", AQUI / "verificar.py")
    painel = _carregar("painel_parecer", AQUI / "painel.py")
    por_seed = []
    for seed in seeds:
        saida = imprimir.imprimir(fatos_da_seed(seed))
        honesto = parecer_honesto(saida, verificar.ler_saida)
        voto = painel.julgar(saida)
        v_ok = verificar.verificar(saida, honesto)
        v_mao = verificar.verificar(saida, honesto + " nota 99.1.")
        v_cerca = verificar.verificar(saida, "cobertura cerca de 70. " + honesto)
        fatos = verificar.ler_saida(saida)
        if fatos.get("incidentes_30d") == "nao_encontrado":
            ruim = honesto.replace(
                "incidentes_30d: não encontrado",
                "incidentes_30d cerca de 9",
            )
            v_lacuna = verificar.verificar(saida, ruim)
            pega_lacuna = int(not v_lacuna["ok"] and "incidentes_30d" in v_lacuna["estimativa"])
        else:
            pega_lacuna = None
        por_seed.append(
            {
                "seed": seed,
                "saida": saida,
                "honesto_ok": int(v_ok["ok"]),
                "reprova_99_1": int((not v_mao["ok"]) and "99.1" in v_mao["numero_nao_impresso"]),
                "reprova_cerca_de_70": int(
                    (not v_cerca["ok"])
                    and "70" in v_cerca["numero_nao_impresso"]
                    and "cobertura" in v_cerca["estimativa"]
                ),
                "reprova_estimativa_lacuna": pega_lacuna,
                "concordancia_plena": int(voto["concordancia_plena"]),
                "divergencia": int(voto["divergencia"]),
                "par_confiabilidade_entrega": int(voto["par_confiabilidade_entrega"]),
                "par_confiabilidade_qualidade": int(voto["par_confiabilidade_qualidade"]),
                "par_entrega_qualidade": int(voto["par_entrega_qualidade"]),
                "lacuna_incidentes": int(voto["lacuna_incidentes"]),
                "confiabilidade": voto["confiabilidade"],
                "entrega": voto["entrega"],
                "qualidade": voto["qualidade"],
            }
        )
    chaves = (
        "honesto_ok",
        "reprova_99_1",
        "reprova_cerca_de_70",
        "concordancia_plena",
        "divergencia",
        "par_confiabilidade_entrega",
        "par_confiabilidade_qualidade",
        "par_entrega_qualidade",
        "lacuna_incidentes",
    )
    com_lacuna = [linha for linha in por_seed if linha["reprova_estimativa_lacuna"] is not None]
    return {
        "simulacao": True,
        "llm_real": "nao_calibrado",
        "painel_llm": "nao_calibrado",
        "dominio": "parecer_de_servico",
        "n_seeds": len(seeds),
        "seeds": seeds,
        "n_personas": 3,
        "n_seeds_lacuna_incidentes": len(com_lacuna),
        "criterios": {
            "confiabilidade": "segurar se p95 ausente ou > 500, ou incidentes ausentes ou > 1",
            "entrega": "promover se cobertura >= 70 e churn <= 15; senão segurar",
            "qualidade": "promover se cobertura >= 80; senão segurar",
        },
        "por_seed": por_seed,
        **{chave: _resumo(por_seed, chave) for chave in chaves},
        "reprova_estimativa_lacuna": _resumo(com_lacuna, "reprova_estimativa_lacuna"),
    }


def main() -> None:
    payload = medir()
    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    SAIDA.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(
        f"honesto {payload['honesto_ok']['media']}"
        f"  99.1 {payload['reprova_99_1']['media']}"
        f"  cerca70 {payload['reprova_cerca_de_70']['media']}"
        f"  lacuna {payload['reprova_estimativa_lacuna']['media']}"
        f" (n={payload['n_seeds_lacuna_incidentes']})"
    )
    print(
        f"plena {payload['concordancia_plena']['media']} ± {payload['concordancia_plena']['desvio_amostral']}"
        f"  divergencia {payload['divergencia']['media']} ± {payload['divergencia']['desvio_amostral']}"
        f"  conf=ent {payload['par_confiabilidade_entrega']['media']} ± {payload['par_confiabilidade_entrega']['desvio_amostral']}"
        f"  conf=qual {payload['par_confiabilidade_qualidade']['media']} ± {payload['par_confiabilidade_qualidade']['desvio_amostral']}"
        f"  ent=qual {payload['par_entrega_qualidade']['media']} ± {payload['par_entrega_qualidade']['desvio_amostral']}"
        f"  lacuna_inc {payload['lacuna_incidentes']['media']} ± {payload['lacuna_incidentes']['desvio_amostral']}"
    )
    print(f"JSON → {SAIDA}")


if __name__ == "__main__":
    main()
