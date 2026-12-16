# Execução do brinquedo

Professor tabular, aluno com dois vetores, política de três ações. Não é LLM. Sem API.

- Quando: 2026-12-16T13:05:00Z
- Onde: VM desta trilha, Python 3.12.3
- Comando, a partir de `curso/trilha-avancada`:

```bash
python caixas/destilacao/lab/simular.py
```

Saída dessa rodada, no recorte que a caixa cita:

```
KL início 0.7152 ± 0.1444
KL duro 0.5051 ± 0.0198
KL mole 0.6281 ± 0.1011
acordo 0.5 ± 0.0
comprimento 0.9311 ± 0.006 em longa_errada
verdadeiro sem KL 0.928 ± 0.0056
verdadeiro beta 0.5  0.7352 ± 0.0439
```

O JSON ao lado ([`medicao.json`](./medicao.json)) é a fonte. Desvio = amostral (n−1), 20 seeds `0..19`. Texto da caixa: [`../../destilacao-rlhf.md`](../../destilacao-rlhf.md). `llm_real`, `reward_model_neural`, `rlhf_em_modelo_de_linguagem`, `gpu` e `custo` são `nao_calibrado`. DPO não foi reimplementado.
