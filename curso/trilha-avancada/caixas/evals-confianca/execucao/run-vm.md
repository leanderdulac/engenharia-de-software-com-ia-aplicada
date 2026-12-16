# Execução da tabela

Confiança escrita, três juízes de regra. Não é LLM. Sem API.

- Quando: 2026-12-16T13:35:00Z
- Onde: VM desta trilha, Python 3.12.3
- Comando, a partir de `curso/trilha-avancada`:

```bash
python caixas/evals-confianca/lab/simular.py
```

Saída dessa rodada, no recorte que a caixa cita:

```
erros confiantes 6.85 ± 1.9808
acurácia 0.726 ± 0.0792
confiança no erro 0.92 ± 0.0
confiança no acerto 0.6953 ± 0.0094
ECE 0.4726 ± 0.0555
cego aprova o erro 1.0 ± 0.0
referência pega o erro 1.0 ± 0.0
comprimento 0.5 ± 0.0205
seed 0 ECE 0.3928
seed 6 ECE 0.5608
```

O JSON ao lado ([`medicao.json`](./medicao.json)) é a fonte. Desvio = amostral (n−1), 20 seeds `0..19`. Texto da caixa: [`../../evals-confianca.md`](../../evals-confianca.md). `llm_juiz_real`, `modelo_de_linguagem` e `conjunto_de_producao` são `nao_calibrado`.
