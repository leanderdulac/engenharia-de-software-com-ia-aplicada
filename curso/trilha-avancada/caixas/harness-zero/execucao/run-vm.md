# Execução da simulação

Simulação didática. Não é LLM. Sem API.

- Quando: 2026-12-06T17:38:56Z
- Onde: VM desta trilha, Python 3 da imagem
- Comando, a partir de `curso/trilha-avancada`:

```bash
python caixas/harness-zero/lab/simular.py
```

Saída dessa rodada:

```
unica concluidas 3.45 ± 1.099  passos 20.6 ± 2.1126  tokens 177.15 ± 22.6188  parada_passos 0.6  parada_tokens 0.4  recusas 6.45 ± 2.4597  tentados 3.9 ± 1.9167  barrados 2.75 ± 1.8602  efetivos 1.15 ± 0.9333  releituras 4.35 ± 1.5313  compactacoes 3.0 ± 0.4588
fases concluidas 11.65 ± 0.5871  passos 49.25 ± 3.7679  tokens 479.6 ± 76.4222  parada_passos 0.0  parada_tokens 0.3  recusas 16.4 ± 3.8716  tentados 14.6 ± 3.5154  barrados 9.85 ± 3.5285  efetivos 4.75 ± 1.9702  releituras 0.0 ± 0.0  compactacoes 10.45 ± 1.572
linhas_loop 185
```

O JSON ao lado (`medicao.json`) é a fonte. Desvio = amostral (n−1), 20 seeds `0..19`. `llm_real` = `nao_calibrado`. `demo_workshop` = `ilustrativo_nao_medido`. `cache_custo_modelo_real` = `nao_calibrado`. `modelo_local_vs_api` = `nao_calibrado`.

## Como medir cache com uma API

Esta caixa não chama API. Quando for medir de verdade, no seu provedor:

1. Use o mesmo prompt duas vezes, com o prefixo estável (sistema, ferramentas, contrato) idêntico.
2. Na primeira chamada, cache frio. Anote tokens de entrada, tokens lidos do cache (zero) e o preço na fatura.
3. Na segunda, com o cache que o provedor documentar para aquele prefixo. Anote tokens de entrada que não vieram do cache, tokens lidos do cache e o preço na fatura.
4. Compare as duas faturas. O fator é o seu. Não importe o 2 a 3 vezes do workshop: lá é `ilustrativo_nao_medido`.
5. Enquanto essa fatura não existir, deixe `cache_custo_modelo_real` em `nao_calibrado`.
