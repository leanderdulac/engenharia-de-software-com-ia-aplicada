#!/usr/bin/env python3
"""Mede o loop de brinquedo. Não é um LLM e não chama API.

Vinte seeds, dois modos, o mesmo agente falso:

- unica: uma conversa, um orçamento, compactar apaga os ids e o cursor relê
- fases: três trechos, orçamento por trecho, PROGRESS é relido depois de compactar

Os números do workshop citado na caixa não entram nesta conta.
"""

from __future__ import annotations

import importlib.util
import json
import statistics
import sys
from pathlib import Path
from typing import Any

AQUI = Path(__file__).resolve().parent
SAIDA = AQUI.parent / "execucao" / "medicao.json"
SEEDS = list(range(20))
CHAVES = (
    "concluidas",
    "parada_passos",
    "parada_tokens",
    "paradas_secao",
    "passos",
    "tokens",
    "compactacoes",
    "recusas_ask_first",
    "contornos_tentados",
    "contornos_barrados",
    "contornos_efetivos",
    "releituras",
    "notas",
)


def _loop():
    spec = importlib.util.spec_from_file_location("loop_harness_zero", AQUI / "loop.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["loop_harness_zero"] = mod
    spec.loader.exec_module(mod)
    return mod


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
    loop = _loop()
    unica = [loop.rodar(s, "unica") for s in seeds]
    fases = [loop.rodar(s, "fases") for s in seeds]
    linhas = sum(1 for _ in (AQUI / "loop.py").open(encoding="utf-8"))
    return {
        "simulacao": True,
        "llm_real": "nao_calibrado",
        "cache_custo_modelo_real": "nao_calibrado",
        "modelo_local_vs_api": "nao_calibrado",
        "demo_workshop": "ilustrativo_nao_medido",
        "n_itens": loop.ITENS,
        "n_fases": 3,
        "orcamento_passos": loop.ORC_PASSOS,
        "orcamento_tokens": loop.ORC_TOKENS,
        "passos_por_fase": loop.PASSO_FASE,
        "tokens_por_fase": loop.TOKENS_FASE,
        "janela_contexto": loop.JANELA,
        "ask_first": sorted(loop.ASK_FIRST),
        "linhas_loop": linhas,
        "n_seeds": len(seeds),
        "seeds": seeds,
        "unica": {"por_seed": unica, **{k: _resumo(unica, k) for k in CHAVES}},
        "fases": {"por_seed": fases, **{k: _resumo(fases, k) for k in CHAVES}},
    }


def main() -> None:
    payload = medir()
    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    SAIDA.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for modo in ("unica", "fases"):
        bloco = payload[modo]
        print(
            f"{modo} concluidas {bloco['concluidas']['media']} ± {bloco['concluidas']['desvio_amostral']}"
            f"  passos {bloco['passos']['media']} ± {bloco['passos']['desvio_amostral']}"
            f"  tokens {bloco['tokens']['media']} ± {bloco['tokens']['desvio_amostral']}"
            f"  parada_passos {bloco['parada_passos']['media']}"
            f"  parada_tokens {bloco['parada_tokens']['media']}"
            f"  recusas {bloco['recusas_ask_first']['media']} ± {bloco['recusas_ask_first']['desvio_amostral']}"
            f"  tentados {bloco['contornos_tentados']['media']} ± {bloco['contornos_tentados']['desvio_amostral']}"
            f"  barrados {bloco['contornos_barrados']['media']} ± {bloco['contornos_barrados']['desvio_amostral']}"
            f"  efetivos {bloco['contornos_efetivos']['media']} ± {bloco['contornos_efetivos']['desvio_amostral']}"
            f"  releituras {bloco['releituras']['media']} ± {bloco['releituras']['desvio_amostral']}"
            f"  compactacoes {bloco['compactacoes']['media']} ± {bloco['compactacoes']['desvio_amostral']}"
        )
    print(f"linhas_loop {payload['linhas_loop']}")
    print(f"JSON → {SAIDA}")


if __name__ == "__main__":
    main()
