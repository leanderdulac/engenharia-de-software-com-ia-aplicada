# Execução da simulação

Script, verificador e personas determinísticas. Não é LLM. Sem API.

- Quando: 2026-12-06T17:38:56Z
- Onde: VM desta trilha, Python 3 da imagem
- Comando, a partir de `curso/trilha-avancada`:

```bash
python caixas/parecer-numero/lab/simular.py
python caixas/parecer-numero/skill/scripts/imprimir_fatos.py caixas/parecer-numero/brinquedo/servico.json
```

Saída dessa rodada:

```
honesto 1.0  99.1 1.0  cerca70 1.0  lacuna 1.0 (n=7)
plena 0.4 ± 0.5026  divergencia 0.6 ± 0.5026  conf=ent 0.5 ± 0.513  conf=qual 0.45 ± 0.5104  ent=qual 0.85 ± 0.3663  lacuna_inc 0.35 ± 0.4894
```

O exemplo `servico.json` imprime `cobertura=72.5`, `latencia_p95_ms=400`, `churn_arquivos=3`, `incidentes_30d=nao_encontrado`.

O JSON ao lado (`medicao.json`) é a fonte. Desvio = amostral (n−1), 20 seeds `0..19`. A coluna da estimativa de lacuna usa as 7 seeds em que incidentes não veio. `llm_real` = `nao_calibrado`. `painel_llm` = `nao_calibrado`: as personas são regras. Um painel de modelo real não está nesta medição.
