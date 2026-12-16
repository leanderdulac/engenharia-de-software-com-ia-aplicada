# Caixa — Entrevista: quando usar e quando não usar

Leitura opcional, ~45 min. Sem CA. Não entra nas 78 h de A0–A12, nas +4 h do A13, nas +4 h do A14 nem nas 240 h. Índice: [../README.md](../README.md).

Autor: Leandro França de Mello. Lançamento: EXP Codes.

Quinze cenários curtos, um por tema de entrevista de AI Engineer. Em cada um você escolhe a técnica, justifica e escreve em que situação essa escolha quebra. O gabarito aponta o módulo do curso que sustenta a resposta. Um verificador offline corrige a folha.

## 0. Honestidade

Não há banca aqui. Não copiamos lista de entrevista, post nem gabarito de terceiro. Os cenários e a rubrica são originais desta trilha. Registro em [../NOTICE.md](../NOTICE.md).

O que **nós** medimos está em [`entrevista/execucao/medicao.json`](./entrevista/execucao/medicao.json). É o verificador rodando em folhas sintéticas, vinte seeds `0..19`, desvio amostral (n−1). Não é candidato humano e não é taxa de aprovação de entrevista.

Ficam `nao_calibrado`, e o JSON repete o rótulo:

- `banca_real` e `candidato_humano` — ninguém foi entrevistado
- `llm_real` — nenhum modelo de linguagem julgou a folha
- `taxa_de_aprovacao_de_entrevista` — esse número não existe nesta caixa

## 1. Como responder

Copie [`entrevista/respostas/modelo.json`](./entrevista/respostas/modelo.json). Para cada `id`, preencha:

- `tecnica` — um dos ids da linha do cenário
- `justificativa` — por que essa técnica cabe neste enunciado
- `quando_errada` — em que situação a mesma escolha quebra

```bash
cd curso/trilha-avancada
python caixas/entrevista/lab/verificar.py caixas/entrevista/respostas/modelo.json
```

A folha modelo sai com `0/15`. O verificador exige o id da técnica e uns trechos da rubrica (substring, sem diferenciar maiúsculas). Os trechos estão no [gabarito](./entrevista/gabarito/gabarito.md). Abra o gabarito depois de escrever a sua frase: a rubrica confere o conceito, não uma frase decorada.

A folha de referência, com a técnica e os trechos do gabarito, fecha `1.0` nos quatro campos. A folha que em todo cenário escolhe a opção tentadora fecha `0.0` na técnica. As duas não dependem de seed.

## 2. Os quinze cenários

| id | Tema | Enunciado | Ids válidos |
| --- | --- | --- | --- |
| `transformers` | transformers | Quatrocentas mensagens já rotuladas em quatro classes estáveis. A saída é a classe, não um texto novo. O p95 tem de ficar abaixo de 15 ms, sem GPU. Cada texto cabe em trinta palavras e as classes não mudaram no último ano. | `transformer_generativo`, `classificador_classico`, `rag` |
| `tokenizacao` | tokenização e embeddings | Buscar vinte mil nomes de produto em português e inglês pelo sentido: «tênis de corrida» deve achar «running shoe». A pergunta não traz código nem SKU. | `casamento_de_tokens`, `embedding_semantico`, `fine_tuning` |
| `prompt` | prompt | Extrair apólice, data e valor de um e-mail que já está em português, num JSON de esquema fixo. O modelo de prateleira entende o idioma. O fato está no e-mail. Não há política interna nova. | `prompt_com_esquema`, `fine_tuning`, `rag` |
| `rag` | RAG | Dizer se um procedimento está coberto. A regra mora num PDF interno e muda todo mês. O modelo não pode responder com a versão de outubro quando já é dezembro. | `fine_tuning`, `rag`, `prompt_com_esquema` |
| `busca` | busca vetorial | Oitenta mil trechos de runbook. A pergunta é «o caixa ficou lento depois do deploy». Você aceita aproximação. O ambiente prod tem de valer: trecho de staging não serve. | `busca_vetorial_sem_filtro`, `indice_com_filtro`, `varrer_os_oitenta_mil` |
| `ferramenta` | tool calling e MCP | A resposta precisa do status ao vivo de um pedido. Esse status só existe numa API interna. O texto do usuário não contém o número. | `rag_no_manual`, `ferramenta_mcp`, `fine_tuning` |
| `agentes` | agentes | Investigar um incidente: ler o log, consultar o status, comparar com o SLO e só então escrever. Cada passo pode falhar. Há um teto de passos e de tokens. | `chamada_unica`, `agente_unico_com_teto`, `tres_agentes_sem_contrato` |
| `multiagente` | memória e multiagentes | Três contratos sobre o mesmo parecer: um escreve, outro confere o número contra a tabela, outro tenta derrubar a conclusão. O artefato é compartilhado. O revisor não trata o rascunho como fato. | `um_agente_com_contexto_gigante`, `multiagente_com_contrato`, `fine_tuning` |
| `fine_tuning` | fine-tuning | As cartas de negativa precisam do tom da seguradora: frase curta, sem jargão inventado. O fato da cobertura já chega pronto de um retriever. O tom está estável há um ano e existem pares de carta boa e carta ruim. | `fine_tuning_de_estilo`, `rag_do_manual_de_estilo`, `quantizar_int4` |
| `destilacao` | alinhamento e destilação | Um modelo grande já prefere a carta certa à carta errada neste domínio estreito. Você precisa do mesmo comportamento num modelo pequeno, em CPU. Não há recompensa que um teste automático feche. Há um professor e há pares de preferência. | `rlhf_do_zero_no_pequeno`, `destilacao`, `prompt_com_esquema` |
| `quantizacao` | quantização | O modelo cabe em INT8. Em INT4, no conjunto de calibração, o código de erro raro troca de rótulo. O SLO é justamente esse código, não o caso médio. | `int4`, `manter_int8_ou_fp16`, `fine_tuning` |
| `inferencia` | inferência | O mesmo prefixo de sistema, com dois mil tokens, serve mil usuários. Cada um gera cerca de quarenta tokens. O prefixo não muda entre pedidos. | `recomputar_o_prefixo`, `kv_cache`, `tres_agentes_sem_contrato` |
| `multimodal` | multimodal | A foto é um print de uma tabela que o sistema já exporta em CSV. Alguém propõe um modelo de visão para ler o print e devolver o valor. | `modelo_de_visao`, `dado_estruturado`, `rag` |
| `evals` | evals | O modelo responde «coberto» com score 0,97 e às vezes está errado. Existem oitenta casos em que um analista já escreveu a resposta certa. | `confiar_no_score`, `conjunto_de_referencia`, `fine_tuning` |
| `producao` | produção | O notebook tem latência média boa. O contrato é p95. Há teto de custo por dia. Quando o modelo não sabe, ele abstem e cai num fluxo humano. | `otimizar_a_media`, `envelope_de_producao`, `int4` |

O módulo que sustenta cada linha está no [gabarito](./entrevista/gabarito/gabarito.md). Destilação aponta o [A10](../modulo-a10/README.md) e só referencia o DPO, que já está no [M09](../../conteudo/modulo-09/aula.md) e no [A8](../modulo-a8/README.md); o [A9](../modulo-a9/README.md) segue para recompensa verificável. Não há módulo de multimodal nesta trilha: o cenário da foto aponta o [M01](../../conteudo/modulo-01/aula.md), o dado antes do modelo.

## 3. O que as vinte seeds medem

A folha apressada é um candidato sintético. A seed `s` e o índice `i` do cenário decidem dois erros, e só esses dois:

- erra a técnica quando `(s + 3i) % 7 == 0`, e nesse caso entrega a opção tentadora
- omite o contraexemplo quando `(2s + i) % 5 == 0`

Quando a técnica está certa, a justificativa é a frase do gabarito. Por isso a taxa de justificativa acompanha a taxa de técnica. O verificador não ganha ponto de justificativa numa técnica errada.

| Folha | Técnica | Completa | Aprovada (15/15) |
| --- | --- | --- | --- |
| referência | `1.0` | `1.0` | sim |
| sempre a tentadora | `0.0` | `0.0` | não |
| vazia | `0.0` | `0.0` | não |
| apressada, 20 seeds | `0.8567` ± `0.0244` | `0.68` ± `0.0349` | `0.0` ± `0.0` |

O contraexemplo da folha apressada fica em `0.8` ± `0.0`. Desvio zero é o predicado: a regra omite exatamente 3 dos 15 cenários em toda seed. Nenhuma das vinte folhas passa no corte. Técnica certa sem o «quando quebra», ou o contrário, não fecha o item.

Na seed 0 a técnica erra em `transformers`, `multiagente` e `producao` (taxa `0.8`). O contraexemplo some em `transformers`, `ferramenta` e `quantizacao`. A interseção deixa a taxa completa em `0.6667`.

```bash
cd curso/trilha-avancada
python caixas/entrevista/lab/simular.py
```

O script reescreve o JSON. As mesmas seeds produzem o mesmo arquivo. Notas: [`entrevista/execucao/run-vm.md`](./entrevista/execucao/run-vm.md).

Nada disso calibra uma banca, um candidato ou um juiz automático. Trocar a folha sintética por uma resposta sua é o exercício; o JSON não guarda a sua folha.
