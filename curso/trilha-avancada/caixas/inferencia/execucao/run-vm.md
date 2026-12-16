# Execução da contagem

Prefill, decode, KV cache e speculative decoding em unidades do brinquedo. Não é GPU. Sem vLLM. Sem relógio.

- Quando: 2026-12-16T12:40:00Z
- Onde: VM desta trilha, Python 3.12.3
- Comando, a partir de `curso/trilha-avancada`:

```bash
python caixas/inferencia/lab/simular.py
```

Saída dessa rodada, no recorte que a caixa cita:

```
sem cache / com cache 12.4387 ± 4.1594
fração prefill 0.5761 ± 0.1466
aceitação do rascunho 0.5806 ± 0.2101
speculative / sequencial 0.6676 ± 0.1999
seed 0 razão cache 5.9467  razão speculative 1.0312
seed 3 razão speculative 0.4375
seed 19 razão cache 19.5803
```

O JSON ao lado ([`medicao.json`](./medicao.json)) é a fonte. Desvio = amostral (n−1), 20 seeds `0..19`. Texto da caixa: [`../../inferencia-prefill-decode.md`](../../inferencia-prefill-decode.md). `gpu_real`, `vllm`, `latencia_relogio`, `throughput_tokens_por_segundo`, `paged_attention` e `speculative_em_gpu` são `nao_calibrado`.
