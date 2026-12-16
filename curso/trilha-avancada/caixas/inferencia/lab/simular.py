"""Prefill, decode, KV cache e speculative decoding como contagem.

Não há GPU, não há vLLM e não há relógio. A unidade é um produto
query-key no caminho causal, ou, no speculative, a unidade do modelo
de custo declarado abaixo. Vinte seeds, 0..19.

Rode da raiz da trilha:
    python caixas/inferencia/lab/simular.py
Reescreve caixas/inferencia/execucao/medicao.json.
"""

from __future__ import annotations

import json
import statistics
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
SAIDA = RAIZ / "execucao" / "medicao.json"
SEEDS = list(range(20))

# Speculative: unidades do modelo de custo, não segundos.
K_DRAFT = 4
CUSTO_DRAFT = 1
CUSTO_ALVO_SEQUENCIAL = 8
N_SPEC = 32


def custo_prefill(prompt: int) -> int:
    """Token i do prompt atende i chaves, i de 1 a P."""
    return prompt * (prompt + 1) // 2


def custo_decode_com_cache(prompt: int, gerados: int) -> int:
    """O token novo g atende P+g chaves. O prefixo não é refeito."""
    return sum(prompt + g for g in range(1, gerados + 1))


def custo_sem_cache(prompt: int, gerados: int) -> int:
    """Cada token novo refaz a atenção causal da sequência inteira."""
    total = 0
    for g in range(1, gerados + 1):
        comprimento = prompt + g
        total += comprimento * (comprimento + 1) // 2
    return total


def alvo(pos: int) -> int:
    return (pos * 3 + 1) % 11


def rascunho_erra(pos: int, seed: int, periodo: int) -> bool:
    return (pos + seed) % periodo == 0


def speculative(seed: int) -> dict:
    periodo = 2 + (seed % 6)
    pos = 0
    custo = 0
    propostos = 0
    aceitos = 0
    rodadas = 0
    bonus = 0
    while pos < N_SPEC:
        k = min(K_DRAFT, N_SPEC - pos)
        propostos += k
        custo += k * CUSTO_DRAFT + CUSTO_ALVO_SEQUENCIAL + k
        j = 0
        while j < k and not rascunho_erra(pos + j, seed, periodo):
            j += 1
        aceitos += j
        if j == k:
            pos += k
            if pos < N_SPEC:
                pos += 1
                bonus += 1
        else:
            pos += j + 1
            bonus += 1
        rodadas += 1
        if rodadas > N_SPEC:
            raise RuntimeError(f"speculative não andou na seed {seed}")
    sequencial = N_SPEC * CUSTO_ALVO_SEQUENCIAL
    return {
        "periodo_erro_rascunho": periodo,
        "rodadas": rodadas,
        "tokens_por_rodada": round(N_SPEC / rodadas, 4),
        "taxa_aceitacao_rascunho": round(aceitos / propostos, 4),
        "bonus": bonus,
        "custo_speculativo": custo,
        "custo_sequencial": sequencial,
        "razao_speculativo_sobre_sequencial": round(custo / sequencial, 4),
    }


def tamanhos(seed: int) -> tuple[int, int]:
    prompt = 16 + seed * 4
    gerados = 8 + (seed % 5) * 4
    return prompt, gerados


def avaliar(seed: int) -> dict:
    prompt, gerados = tamanhos(seed)
    prefill = custo_prefill(prompt)
    decode = custo_decode_com_cache(prompt, gerados)
    com = prefill + decode
    sem = custo_sem_cache(prompt, gerados)
    spec = speculative(seed)
    return {
        "seed": seed,
        "prompt": prompt,
        "gerados": gerados,
        "custo_prefill": prefill,
        "custo_decode_com_cache": decode,
        "custo_com_cache": com,
        "custo_sem_cache": sem,
        "razao_sem_cache_sobre_com_cache": round(sem / com, 4),
        "fracao_prefill_com_cache": round(prefill / com, 4),
        "periodo_erro_rascunho": spec["periodo_erro_rascunho"],
        "tokens_por_rodada": spec["tokens_por_rodada"],
        "taxa_aceitacao_rascunho": spec["taxa_aceitacao_rascunho"],
        "razao_speculativo_sobre_sequencial": spec["razao_speculativo_sobre_sequencial"],
        "custo_speculativo": spec["custo_speculativo"],
        "rodadas_speculativas": spec["rodadas"],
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
        "prompt",
        "gerados",
        "razao_sem_cache_sobre_com_cache",
        "fracao_prefill_com_cache",
        "tokens_por_rodada",
        "taxa_aceitacao_rascunho",
        "razao_speculativo_sobre_sequencial",
        "rodadas_speculativas",
    ]
    por = {linha["seed"]: linha for linha in linhas}
    mais_caro = [linha["seed"] for linha in linhas if linha["razao_speculativo_sobre_sequencial"] > 1]
    return {
        "caixa": "inferencia-prefill-decode",
        "simulacao": True,
        "unidade_cache": "produtos query-key no caminho causal",
        "unidade_speculativo": "modelo de custo declarado, não relógio",
        "k_draft": K_DRAFT,
        "custo_draft_por_token": CUSTO_DRAFT,
        "custo_alvo_sequencial": CUSTO_ALVO_SEQUENCIAL,
        "custo_verificacao": "8 + k, um forward do alvo sobre os k tokens do rascunho",
        "n_tokens_speculativo": N_SPEC,
        "regra_tamanho": "prompt = 16 + 4*seed; gerados = 8 + 4*(seed % 5)",
        "regra_rascunho": "erra quando (pos + seed) % periodo == 0; periodo = 2 + (seed % 6)",
        "n_seeds": len(seeds),
        "seeds": seeds,
        "por_seed": linhas,
        "exemplo": {str(s): por[s] for s in (0, 3, 15, 19) if s in por},
        "speculativo_mais_caro_que_sequencial": mais_caro,
        **{chave: _resumo(linhas, chave) for chave in chaves},
        "nao_calibrado": [
            "gpu_real",
            "vllm",
            "latencia_relogio",
            "throughput_tokens_por_segundo",
            "paged_attention",
            "speculative_em_gpu",
        ],
        "ilustrativo_nao_medido": [],
    }


def main() -> None:
    payload = medir()
    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    SAIDA.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for chave in (
        "prompt",
        "gerados",
        "razao_sem_cache_sobre_com_cache",
        "fracao_prefill_com_cache",
        "tokens_por_rodada",
        "taxa_aceitacao_rascunho",
        "razao_speculativo_sobre_sequencial",
        "rodadas_speculativas",
    ):
        item = payload[chave]
        print(f"{chave} {item['media']} ± {item['desvio_amostral']}  min {item['min']} max {item['max']}")
    print("seed0", json.dumps(payload["exemplo"]["0"], ensure_ascii=False))
    print("seed19", json.dumps(payload["exemplo"]["19"], ensure_ascii=False))
    print(f"JSON → {SAIDA}")


if __name__ == "__main__":
    main()
