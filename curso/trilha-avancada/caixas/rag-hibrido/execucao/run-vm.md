# Execução da simulação

BM25, projeção densa, grafo e agente determinísticos. Não é LLM. Sem API. Sem embedding neural.

- Quando: 2026-12-13T01:21:44Z
- Onde: VM desta trilha, Python 3.12.3
- Comando, a partir de `curso/trilha-avancada`:

```bash
python caixas/rag-hibrido/lab/simular.py
```

Saída dessa rodada, no recorte que a caixa cita:

```
lexical bm25 1.0  denso recall 0.0  denso mrr 0.0847 ± 0.001  posto 15.325 ± 0.4144  rrf 1.0
semantica bm25 0.0  denso 1.0  rrf 1.0  hnsw recall 0.9333 ± 0.1368
macro recall bm25 0.5714  denso 0.4286  rrf 1.0
metadados rrf pre 1.0  pos 0.4 ± 0.5026  posto 6.3 ± 1.78  precisao ouro 0.35 ± 0.4472  vazamento 0.0
hnsw concorda 0.9588 ± 0.0543  custo 38.4912 / 53.6 = 0.723 ± 0.0981
abstencao 1.0  precisao abstencao 1.0  reformula 1.0  lacuna 1.0  falso 0.0
```

O JSON ao lado (`medicao.json`) é a fonte. Desvio = amostral (n−1), 20 seeds `0..19`. Oito seeds de metadados ficam com Recall@5 do pós-filtro em 1 e doze ficam em 0. `embeddings_neurais`, `reranker_colbert`, `cross_encoder`, `latencia_relogio` e `latencia_banco_vetorial_producao` são `nao_calibrado`.
