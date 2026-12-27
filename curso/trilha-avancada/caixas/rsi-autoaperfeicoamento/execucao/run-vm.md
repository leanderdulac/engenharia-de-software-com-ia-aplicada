# Execução do brinquedo de RSI

Solucionador de uma dimensão, melhorador de regra, aceite ruidoso, avaliador que deriva e limiar de amortização. Não é LLM. Sem API.

- Quando: 2026-12-27T04:22:29Z
- Onde: VM desta trilha, Python 3.12.3
- Comando, a partir de `curso/trilha-avancada`:

```bash
python caixas/rsi-autoaperfeicoamento/lab/simular.py
```

Saída dessa rodada, no recorte que a caixa cita:

```
persistência só artefato 1.0 ± 0.0
qualidade final só artefato 0.5625 ± 0.0454
ganho rodada 1 e final, só artefato 0.0312 ± 0.0
aceleração só artefato 0.0 ± 0.0
qualidade final meta 0.975 ± 0.0128
recursão efetiva 1.0 ± 0.0
ganho por avaliação início 0.0104 ± 0.0
ganho por avaliação depois da meta 0.0469 ± 0.0
trilhas iguais no contraexemplo estrutural 1.0 ± 0.0
delta verdadeiro ingênuo -0.0328 ± 0.0372
quedas verdadeiras ingênuo 4.45 ± 1.7313
controlado não caiu 1.0 ± 0.0
ganho reportado, artefato congelado 0.48 ± 0.0
ganho na ponte, artefato congelado 0.0 ± 0.0
ganho verdadeiro Goodhart -0.1875 ± 0.0
ganho reportado Goodhart 5.1165 ± 0.786
limiar H 4.0 ± 0.0
líquido horizonte 3 -2.0 ± 0.0
líquido horizonte longo 5.9 ± 1.6512
```

O JSON ao lado ([`medicao.json`](./medicao.json)) é a fonte. Desvio = amostral (n−1), 20 seeds `0..19`. Texto da caixa: [`../../rsi-autoaperfeicoamento.md`](../../rsi-autoaperfeicoamento.md). `rsi_em_modelo_de_linguagem`, `melhorador_neural`, `aceleracao_em_pesquisa_real`, `custo_de_treino` e `avaliador_humano` são `nao_calibrado`. `curvas_analiticas_do_paper` e `resultados_publicados_de_otimizacao_de_prompt` são `ilustrativo_nao_medido`.
