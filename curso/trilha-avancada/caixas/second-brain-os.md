# Caixa — Second Brain OS: lacunas que o guia mostra

Leitura opcional, ~30–45 min. Sem CA. Não entra nas 78 h de A0–A12, nas +4 h do A13, nas +4 h do A14 nem nas 240 h. Índice: [../README.md](../README.md).

Autor: Leandro França de Mello. Lançamento: EXP Codes.

O guia Second Brain OS (@undefinedKi, licença MIT) está copiado em [`second-brain-os/fonte-mit/`](./second-brain-os/fonte-mit/INDICE.md), com o [LICENSE](./second-brain-os/fonte-mit/LICENSE-original/LICENSE) ao lado. O texto desta página é nosso. Papers, whitepapers do Google e o gist do Karpathy ficam só como link, dentro das cópias. Registro em [../NOTICE.md](../NOTICE.md). A lista de leitura está em [../leituras.md](../leituras.md).

O laboratório abaixo mede duas dessas lacunas com regra local. O resto da página é leitura: a simulação não cabe sem inventar número de modelo.

## 0. Honestidade

O que **nós** medimos está em [`second-brain-os/execucao/medicao.json`](./second-brain-os/execucao/medicao.json). Vinte seeds, `0..19`. Desvio = amostral (n−1). A dúvida do gate é `3 + (seed % 6)` em 16 casos. O laço começa com 6 defeitos e o teto, quando há freio, é 3 passos.

Ficam `nao_calibrado`: `lost_in_the_middle_em_modelo`, `cache_de_prompt_em_provedor`, `busca_de_ferramentas_em_modelo`, `eval_de_trace_em_modelo`, `wiki_real`, `preco_de_provedor`, `classificador_treinado`.

Fica `ilustrativo_nao_medido`: `numeros_de_benchmark_citados_pelo_guia`. Percentual, preço de cache e tabela de fornecedor que aparecem nas cópias são alegação daquelas páginas, não conta desta trilha.

## 1. Gate barato, falha fechada

O [lab 01 do M02](../../../modulo02-integracao-apis-llms/01-smart-model-router-gateway/README.md) escolhe um modelo e chama a API. A caixa [número no código](./numero-no-codigo.md) responde sem modelo quando o número já está no código. O guia, em [cheap decisions](./second-brain-os/fonte-mit/course-3-gate/cheap-decisions.md), põe uma regra na frente do passo caro: o caso rotineiro ela responde, a dúvida ela sobe. Em dúvida não há chute.

Aqui a dúvida já vem etiquetada. Os primeiros casos sobem. O resto o gate responde. Sem gate, os 16 casos sobem. `classificador_treinado` fica `nao_calibrado`: esta regra não aprendeu a separar o caso.

| Conta | 20 seeds |
| --- | --- |
| fração sem o passo caro | `0.6687` ± `0.1113` |
| chamadas com gate | `5.3` ± `1.78` |

Na seed 0 há 3 dúvidas e 13 rotinas. A fração sem o passo caro é `0.8125`. As chamadas caem de 16 para 3. A dúvida sobe nas vinte seeds: o gate não segura o caso que ele não resolve.

## 2. Parada: repetição, ratchet, teto

A caixa [harness do zero](./harness-do-zero.md) já corta por teto de passos e de tokens. O guia, em [stop conditions](./second-brain-os/fonte-mit/track-loop/stop-conditions.md), acrescenta a repetição (o estado já apareceu) e o ratchet (o passo piorou o melhor resultado). O preço de um provedor fica `nao_calibrado`. A unidade daqui é o passo do brinquedo.

Cada passo segue a mesma regra. Se `(passo × 3 + seed)` é múltiplo de 7, o defeito aumenta. Se `(passo + seed)` é múltiplo de 5, o estado não muda. Senão, um defeito a menos. Com freio, o laço para no teto de 3, na primeira piora ou na primeira repetição de estado. Sem freio, segue até zerar ou até 14 passos.

| Conta | 20 seeds |
| --- | --- |
| custo com freio | `2.15` ± `0.8751` |
| custo sem freio | `10.4` ± `1.3917` |
| pioras sem freio | `1.65` ± `0.8127` |
| parada por teto | `0.2` ± `0.4104` |
| parada por ratchet | `0.4` ± `0.5026` |
| parada por repetição | `0.4` ± `0.5026` |
| objetivo com freio | `0.0` ± `0.0` |
| objetivo sem freio | `1.0` ± `0.0` |

Os três freios disparam. O teto em 4 seeds, o ratchet em 8, a repetição em 8. Com freio, nenhuma seed zera os defeitos. Sem freio, as vinte zeram, depois de atravessar as pioras, em `10.4` passos. O freio corta cedo e deixa defeito na mesa. Na seed 0 o freio para no teto, no passo 3, com 3 defeitos. Sem freio a mesma seed zera no passo 9, com 1 piora no caminho.

## 3. Contexto, eval de trace, wiki

Três assuntos ficam na cópia, sem número nosso.

O [M04](../../conteudo/modulo-04/aula.md) orça o contexto. O guia, em [how models read](./second-brain-os/fonte-mit/course-1-context/how-models-read.md), descreve o peso desigual da janela (o meio pesa menos), o cache que só se paga com prefixo estável e a definição de ferramenta que entra sob demanda. `lost_in_the_middle_em_modelo`, `cache_de_prompt_em_provedor` e `busca_de_ferramentas_em_modelo` ficam `nao_calibrado`.

A caixa [evals](./evals-confianca.md) olha a resposta final: score, gabarito e comprimento. O guia separa essa checagem da checagem do caminho, em [two kinds of checks](./second-brain-os/fonte-mit/course-5-evals/two-kinds-of-checks.md) e [llm as judge](./second-brain-os/fonte-mit/track-evals/llm-as-judge.md). `eval_de_trace_em_modelo` fica `nao_calibrado`.

A caixa [RAG híbrido](./rag-hibrido-do-zero.md) recupera trechos. O guia, em [wiki vs rag](./second-brain-os/fonte-mit/second-brain/wiki-vs-rag.md), mantém uma wiki editada e busca trecho quando a wiki não cobre. `wiki_real` fica `nao_calibrado`. Não há número de comparação nesta trilha.

## 4. Como rodar

Na pasta `curso/trilha-avancada`:

```bash
python caixas/second-brain-os/lab/simular.py
```

O script reescreve o JSON. As mesmas seeds produzem o mesmo arquivo. Notas: [`second-brain-os/execucao/run-vm.md`](./second-brain-os/execucao/run-vm.md). O índice das cópias, com o SHA-256 de cada página e a lista de links trocados, é [`second-brain-os/fonte-mit/INDICE.md`](./second-brain-os/fonte-mit/INDICE.md).
