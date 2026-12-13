# Caixa — RAG híbrido do zero

Leitura opcional, ~30–45 min. Sem CA. Não entra nas 78 h de A0–A12, nas +4 h do A13, nas +4 h do A14 nem nas 240 h. Índice: [../README.md](../README.md).

## 0. Honestidade

O curso aberto de Stanford **CS329Z — Engineering AI Agents** (<https://cs329z.stanford.edu>) entra só como endereço. Não copiamos texto, slide nem exercício. Os papers abaixo também entram só como endereço. Todos os direitos reservados a quem os detém. Não há endosso. Citar não transfere licença. Registro em [../NOTICE.md](../NOTICE.md).

- Lewis et al., 2020, RAG: <https://arxiv.org/abs/2005.11401>
- Robertson e Zaragoza, 2009, BM25: <https://doi.org/10.1561/1500000019>
- Cormack, Clarke e Buettcher, 2009, RRF: <https://doi.org/10.1145/1571941.1572114>
- Karpukhin et al., 2020, DPR: <https://arxiv.org/abs/2004.04906>
- Malkov e Yashunin, HNSW: <https://arxiv.org/abs/1603.09320>
- Khattab e Zaharia, 2020, ColBERT: <https://arxiv.org/abs/2004.12832>

O [M01](../../conteudo/modulo-01/aula.md) já separa buscar de gerar. O [A14](../modulo-a14/README.md) mede o que o script imprime. A [caixa do número no código](./numero-no-codigo.md) recusa número que o script não viu. Aqui a mesma regra vale para trecho: sem evidência no corpus, a resposta é `nao_encontrado`.

O que **nós** medimos está em [`rag-hibrido/execucao/medicao.json`](./rag-hibrido/execucao/medicao.json). É um lab determinístico, offline, só biblioteca padrão. Vinte seeds, `0..19`. Desvio = amostral (n−1).

Ficam `nao_calibrado`, e o JSON repete o rótulo:

- `llm_real`
- `embeddings_neurais` — a projeção daqui é léxico de conceitos mais trigrama. Não é DPR nem embedding de rede
- `reranker_colbert` e `cross_encoder`
- `latencia_relogio` — relógio de parede não reproduz entre máquinas; o custo publicado é contagem de cossenos
- `latencia_banco_vetorial_producao`

## 1. Corpus e fatias

Runbooks inventados desta trilha: pagamentos, sessão, fila, catálogo, observabilidade, estoque, reconciliação. Cada chunk carrega serviço, versão, ambiente e data. O texto está em [`rag-hibrido/lab/corpus.py`](./rag-hibrido/lab/corpus.py).

A fatia é o parágrafo. Parágrafo maior que 200 caracteres é cortado com sobreposição de 40. O aviso longo do corredor produz 7 chunks e 6 emendas (`chunks_com_sobreposicao` `6.0` ± `0.0`). O runbook `pag-4417` fica em dois chunks, `pag-4417#0` (o código) e `pag-4417#1` (o recibo). `chunk_codigo_e_recibo_separados` é `1.0` ± `0.0`: o BM25 do código não devolve o recibo, e o do recibo não devolve o código.

A seed não mexe no miolo. Mexe em duas coisas: quantos distratores curtos entram em cada consulta de metadados, `n = 3 + (seed % 6)`, e quais avisos de corredor acompanham. As duas famílias de distrator juntas dão `n_distratores` `10.6` ± `3.56`. O corpus fica com `n_chunks` `53.6` ± `3.6187`.

Há 19 consultas: 4 lexicais (código ou sigla com quase-cópia), 3 semânticas (sinônimo que não está no texto), 2 com filtro de metadados, 2 que só acertam depois de uma reformulação, 2 com o documento no ambiente errado, 4 sem resposta no corpus, 2 de fatia.

## 2. BM25

Código em [`rag-hibrido/lab/bm25.py`](./rag-hibrido/lab/bm25.py). `k1 = 1.5`, `b = 0.75`.

```
idf(t) = ln(1 + (N - df + 0.5) / (df + 0.5))
peso = tf * (k1 + 1) / (tf + k1 * (1 - b + b * dl / avgdl))
```

O idf é o do corpus inteiro. O pré-filtro não refaz essa conta.

Na família lexical o token exato mora num chunk só. Os quase-códigos (`ERR-PAG-4418` ao lado de `ERR-PAG-4417`, `DLQ-1` ao lado de `DLQ`, `SLO-P96` ao lado de `SLO-P95`) não são o mesmo token. Recall@5 e MRR do BM25 ficam em 1.

| Lexical | Recall@5 | MRR |
| --- | --- | --- |
| BM25 | `1.0` ± `0.0` | `1.0` ± `0.0` |
| Denso | `0.0` ± `0.0` | `0.0847` ± `0.001` |
| RRF | `1.0` ± `0.0` | `1.0` ± `0.0` |

O posto médio do ouro na lista densa é `15.325` ± `0.4144`. O trigrama cola os quase-códigos; o chunk certo carrega outras palavras e sai do top-5. Na seed 0, a consulta `ERR-PAG-4417` devolve:

| Lista | Topo |
| --- | --- |
| BM25 | `pag-4417#0` |
| Denso | `quase-pag-0#0` `quase-pag-1#0` `quase-pag-2#0` `quase-pag-3#0` `quase-pag-4#0` |
| RRF | `pag-4417#0` e depois os quase-códigos |
| Grafo | os mesmos cinco quase-códigos do denso |

## 3. Denso e o grafo

Código em [`rag-hibrido/lab/denso.py`](./rag-hibrido/lab/denso.py). Dez conceitos (sinônimos fixos desta caixa) e 128 baldes de trigrama com hash FNV-1a. Dimensão 138. O bloco de trigrama entra com peso 0,4 e o vetor fecha unitário. `hash()` do Python não entra: muda por processo.

Não é embedding neural. DPR fica `nao_calibrado`.

Na família semântica a consulta não divide token com o ouro. O léxico é que junta `lentidão` com `atraso`, `estorno` com `checkout`. BM25 zera. O cosseno acerta o posto 1.

| Semântica | Recall@5 | MRR |
| --- | --- | --- |
| BM25 | `0.0` ± `0.0` | `0.0` ± `0.0` |
| Denso exato | `1.0` ± `0.0` | `1.0` ± `0.0` |
| RRF | `1.0` ± `0.0` | `1.0` ± `0.0` |
| Grafo | `0.9333` ± `0.1368` | — |

O grafo é estilo HNSW, em escala didática. Nível geométrico com teto 3. Em cada camada, os M=6 vizinhos exatos por cosseno, aresta nos dois sentidos (por isso o grau médio passa de 6: `8.1769` ± `0.2035`). A busca desce gulosa e, na camada 0, guarda uma fila `ef = 8`. Não é a inserção incremental do paper nem a heurística de diversidade. A construção é k-NN exato de propósito, para o número medido ser o da busca.

Concordância com a exata: o top-1 da varredura cai no top-5 do grafo em `0.9588` ± `0.0543` das 17 consultas (as duas de fatia não entram nessa conta). Na lexical o Recall@5 do grafo é `0.0` ± `0.0`, igual ao da exata: os dois erram o ouro. No exemplo da seed 0 o grafo repete o top-5 denso.

Custo, em avaliações de cosseno na busca (a construção não entra):

| | Média ± desvio |
| --- | --- |
| Varredura exata | `53.6` ± `3.6187` |
| Grafo | `38.4912` ± `3.544` |
| Razão grafo / exata | `0.723` ± `0.0981` |

A média da varredura é a média de `n_chunks`: um cosseno por chunk. Com cerca de 50 passagens o grafo economiza parte da conta e não empata sempre com a exata. Não é banco vetorial de produção (`latencia_banco_vetorial_producao` = `nao_calibrado`).

Na seed 0 a entrada é `quase-slo-0#0`. As camadas têm 47, 3, 2 e 1 nós. Os vizinhos de camada 0 dessa entrada são `filler-0#0`, `filler-9#0`, `quase-slo-1#0`, `quase-slo-2#0`, `quase-slo-3#0`, `quase-slo-4#0`. No agregado, a camada 1 tem `9.15` ± `3.1669` nós e a camada 2 tem `1.7` ± `1.2183`.

## 4. Fusão RRF

Código em [`rag-hibrido/lab/hibrido.py`](./rag-hibrido/lab/hibrido.py). Posto a partir de 1, `k = 60`, cada lista cortada em 20. Quem não está na lista não ganha ponto dela.

```
score(d) = soma 1 / (60 + posto)
```

Nas 7 consultas lexicais e semânticas, a macro é a média por consulta, não a média das médias das famílias (são 4 e 3).

| Macro lexical + semântica | Recall@5 | MRR |
| --- | --- | --- |
| BM25 | `0.5714` ± `0.0` | `0.5714` ± `0.0` |
| Denso | `0.4286` ± `0.0` | `0.477` ± `0.0006` |
| RRF | `1.0` ± `0.0` | `1.0` ± `0.0` |

O RRF acompanha o BM25 quando o token é raro e acompanha o denso quando o BM25 zera. A macro dos dois juntos fica acima de cada um. O desvio 0 dessa tabela é o predicado estável: os quase-códigos estão em toda seed. O desvio pequeno do MRR denso (`0.0006`) é o posto lexical mexendo com o enchimento da seed.

## 5. Filtro de metadados

Pré-filtro: restringe os candidatos e ranqueia dentro deles. Pós-filtro: corta o top-5 e só então aplica o predicado. O distrator é curto e repete os termos, com ambiente `staging` e versão `v9.9`. O ouro é mais longo e está em `prod`.

Em toda consulta o posto do ouro no RRF sem filtro foi `n + 1`. `metadados_posto_igual_n_mais_1` é `1.0` ± `0.0`. A média desse posto é `6.3` ± `1.78` (mínimo 4, máximo 9).

| | Pré-filtro | Pós-filtro |
| --- | --- | --- |
| Recall@5 BM25 | `1.0` ± `0.0` | `0.4` ± `0.5026` |
| Recall@5 RRF | `1.0` ± `0.0` | `0.4` ± `0.5026` |
| MRR RRF | `1.0` ± `0.0` | `0.4` ± `0.5026` |

Oito seeds ficam em 1 e doze ficam em 0. Com `n <= 4` o ouro ainda cabe no top-5. Com `n >= 5` o corte o deixa de fora e o pós-filtro devolve lista vazia. A média 0,4 e o desvio 0,5026 são essa divisão.

O pós-filtro não vaza metadado: `metadados_pos_vazamento` é `0.0` ± `0.0`. Todo chunk que sobra casa o predicado.

A precisão do ouro nessa lista é outra conta: (chunks do doc ouro) / (tamanho da lista), e lista vazia entra como 0. Dá `0.35` ± `0.4472`. Não é falha do predicado. Na seed 0 (`n = 3`) a lista da idempotência guarda `pag-idem-prod#0` e também `checkout-lento#0`, que é pagamentos / prod / v3.1 e não é o runbook da chave. Sobreviventes médios: `0.5` ± `0.6489`. Na seed 2 (`n = 5`) o posto é 6, o pós-filtro vem `[]` e o pré-filtro ainda abre em `pag-idem-prod#0`.

O agente, na seção 6, usa o pré-filtro. O pós-filtro existe para a comparação.

## 6. O passo do agente

Um passo, em [`hibrido.py`](./rag-hibrido/lab/hibrido.py). Evidência se o melhor BM25 passa de `tau_bm25 = 2.0` ou o melhor cosseno passa de `tau_cosseno = 0.55`.

O vão medido nestas 20 seeds, no próprio conjunto (não houve corte de validação):

| | |
| --- | --- |
| Pior BM25 de acerto lexical | `2.1372` |
| Maior BM25 sem resposta, e na 1ª passagem da reformulação | `0.0` |
| Pior cosseno de acerto semântico | `0.898` |
| Maior cosseno sem resposta | `0.4064` |
| Maior cosseno na 1ª passagem da reformulação | `0.3738` |

O 2,0 separa o token raro do ruído zero deste corpus. O 0,55 fica entre o ruído de trigrama (até 0,4064) e o acerto semântico (a partir de 0,898).

Se o filtro de metadados não tem candidato, o passo relaxa o ambiente uma vez. Se o score é baixo e existe regra (`morosidade` → `atraso`, `caixa` → `checkout`, `salvo-conduto` → `token`), reescreve a consulta uma vez. Sem evidência no segundo olhar, `nao_encontrado`. Não há segundo rewrite.

| | Média ± desvio |
| --- | --- |
| 1ª passagem lexical acerta | `1.0` ± `0.0` |
| 1ª passagem semântica acerta | `1.0` ± `0.0` |
| 1ª passagem com pré-filtro acerta | `1.0` ± `0.0` |
| Reformulação recupera o ouro | `1.0` ± `0.0` |
| Lacuna de ambiente relaxa e acha | `1.0` ± `0.0` |
| Abstenção correta (sem resposta) | `1.0` ± `0.0` |
| Precisão da abstenção | `1.0` ± `0.0` |
| Falso `nao_encontrado` | `0.0` ± `0.0` |

Desvio 0 aqui é o predicado, não um modelo. Na seed 0: `ERR-PAG-4417` decide `primeira`; `morosidade no caixa` decide `reformulada` e o topo é `checkout-lento#0`; `reserva do depósito` com ambiente `prod` decide `relaxou_metadado` e devolve `estoque-stg#0`; `quarkdb zorp-991` decide `nao_encontrado`.

## 7. Números medidos

```bash
cd curso/trilha-avancada
python caixas/rag-hibrido/lab/simular.py
```

O script reescreve o JSON. As mesmas seeds produzem o mesmo arquivo. Notas: [`rag-hibrido/execucao/run-vm.md`](./rag-hibrido/execucao/run-vm.md).

Nada disso calibra ColBERT, cross-encoder, embedding neural nem a latência de um índice de produção. Trocar a projeção por um modelo e esperar a mesma tabela seria outro experimento, e ele não está neste JSON.
