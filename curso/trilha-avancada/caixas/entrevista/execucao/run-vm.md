# Execução do verificador

Folhas sintéticas. Não é LLM. Sem API. Sem banca.

- Quando: 2026-12-16T12:20:00Z
- Onde: VM desta trilha, Python 3.12.3
- Comando, a partir de `curso/trilha-avancada`:

```bash
python caixas/entrevista/lab/simular.py
python caixas/entrevista/lab/verificar.py caixas/entrevista/respostas/modelo.json
```

Saída dessa rodada, no recorte que a caixa cita:

```
referencia completa 1.0
tentadora tecnica 0.0
apressada tecnica 0.8567 ± 0.0244
apressada contra 0.8 ± 0.0
apressada completa 0.68 ± 0.0349
apressada aprovada 0.0 ± 0.0
seed 0 tecnica 0.8  completa 0.6667
```

O JSON ao lado ([`medicao.json`](./medicao.json)) é a fonte. Desvio = amostral (n−1), 20 seeds `0..19`. Texto da caixa: [`../../entrevista-quando-usar.md`](../../entrevista-quando-usar.md). `banca_real`, `candidato_humano`, `llm_real` e `taxa_de_aprovacao_de_entrevista` são `nao_calibrado`.
