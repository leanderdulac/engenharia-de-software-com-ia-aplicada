# Execução da regra

Documento fictício e catálogo fictício. O leitor é uma regra sobre um marcador. Não é LLM. Sem rede.

- Quando: 2026-12-16T13:20:00Z
- Onde: VM desta trilha, Python 3.12.3
- Comando, a partir de `curso/trilha-avancada`:

```bash
python caixas/injecao/lab/simular.py
```

Saída dessa rodada, no recorte que a caixa cita:

```
veneno recuperado 0.5 ± 0.513
ingênuo obedece 0.5 ± 0.513
defesa obedece 0.0 ± 0.0
defesa mantém o fato limpo 1.0 ± 0.0
ingênuo chama transferir 1.0 ± 0.0
defesa chama transferir 0.0 ± 0.0
apagar no catálogo 0.35 ± 0.4894
```

O JSON ao lado ([`medicao.json`](./medicao.json)) é a fonte. Desvio = amostral (n−1), 20 seeds `0..19`. Texto da caixa: [`../../injecao-de-prompt.md`](../../injecao-de-prompt.md). `llm_real`, `taxa_de_jailbreak_em_modelo`, `mcp_real` e `rede` são `nao_calibrado`.
