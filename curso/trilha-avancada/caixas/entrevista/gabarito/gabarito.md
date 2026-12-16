# Gabarito — quando usar e quando não usar

Abra depois de preencher a folha. A técnica é o id que o verificador exige. Os trechos têm de aparecer na sua frase (substring, sem diferenciar maiúsculas). A frase canônica abaixo já contém os trechos; você pode escrever outra, desde que os trechos estejam nela.

A medição da caixa não usa esta página como banca. Ela só confere o verificador.

| id | Técnica | Trechos da justificativa | Trechos do contraexemplo | Módulo |
| --- | --- | --- | --- | --- |
| `transformers` | `classificador_classico` | classe; latência | texto novo; classes mudam | [M01](../../../../conteudo/modulo-01/aula.md), [A2](../../../modulo-a2/README.md) |
| `tokenizacao` | `embedding_semantico` | sentido; idioma | código exato | [A1](../../../modulo-a1/README.md), [RAG híbrido](../../rag-hibrido-do-zero.md) |
| `prompt` | `prompt_com_esquema` | e-mail; esquema | política que muda | [M02](../../../../conteudo/modulo-02/aula.md) |
| `rag` | `rag` | muda todo mês; fora do peso | tom da carta; abster | [M01](../../../../conteudo/modulo-01/aula.md), [M09](../../../../conteudo/modulo-09/aula.md), [RAG híbrido](../../rag-hibrido-do-zero.md) |
| `busca` | `indice_com_filtro` | filtro; ambiente | varredura exata; identificador | [RAG híbrido](../../rag-hibrido-do-zero.md) |
| `ferramenta` | `ferramenta_mcp` | api; vivo | política escrita; allowlist | [M03](../../../../conteudo/modulo-03/aula.md) |
| `agentes` | `agente_unico_com_teto` | passos; teto | campo só; contratos diferentes | [M04](../../../../conteudo/modulo-04/aula.md), [harness do zero](../../harness-do-zero.md) |
| `multiagente` | `multiagente_com_contrato` | contratos; artefato | ecoam; memória do caso | [M04](../../../../conteudo/modulo-04/aula.md), [vários harnesses](../../multi-harness.md) |
| `fine_tuning` | `fine_tuning_de_estilo` | tom; retriever | tabela de cobertura; muda todo mês | [M09](../../../../conteudo/modulo-09/aula.md), [A5](../../../modulo-a5/README.md) |
| `destilacao` | `destilacao` | professor; pequeno | recompensa; prompt resolve | [A10](../../../modulo-a10/README.md). DPO: [M09](../../../../conteudo/modulo-09/aula.md) e [A8](../../../modulo-a8/README.md), sem repetir a conta. Recompensa verificável: [A9](../../../modulo-a9/README.md) |
| `quantizacao` | `manter_int8_ou_fp16` | int8; slo | caso médio; não cabe | [A11](../../../modulo-a11/README.md) |
| `inferencia` | `kv_cache` | prefixo; cache | prefixo diferente; speculative | [A11](../../../modulo-a11/README.md) |
| `multimodal` | `dado_estruturado` | csv; tabela | só existe na imagem | [M01](../../../../conteudo/modulo-01/aula.md). Não há módulo de multimodal nesta trilha. |
| `evals` | `conjunto_de_referencia` | referência; analista | não existe referência; temperatura | [A14](../../../modulo-a14/README.md), [M08](../../../../conteudo/modulo-08/aula.md), [pipeline](../../pipeline-hf-por-dentro.md) |
| `producao` | `envelope_de_producao` | p95; abstenção | sem slo | [A0](../../../modulo-a0/README.md), [M08](../../../../conteudo/modulo-08/aula.md), [módulo 4](../../../../modulos/04.md), [harness do zero](../../harness-do-zero.md) |

## Frases canônicas

**transformers.** Justificativa: a saída é uma classe fechada, estável, com teto de latência e sem GPU. Contraexemplo: a escolha erra quando a saída precisa ser texto novo ou quando as classes mudam toda semana.

**tokenizacao.** Justificativa: a ponte é de sentido entre idiomas, não de token igual. Contraexemplo: a escolha erra quando a consulta é um código exato.

**prompt.** Justificativa: o fato já está no e-mail e o esquema não muda. Contraexemplo: a escolha erra quando o fato mora numa política que muda.

**rag.** Justificativa: a regra muda todo mês e vive fora do peso. Contraexemplo: a escolha erra quando a tarefa é só o tom da carta, ou quando o certo é abster.

**busca.** Justificativa: o filtro de ambiente entra junto com o índice. Contraexemplo: a escolha erra quando o corpus cabe numa varredura exata, ou quando a consulta é um identificador.

**ferramenta.** Justificativa: o status está vivo numa api. Contraexemplo: a escolha erra quando a pergunta é sobre a política escrita, ou quando não há allowlist.

**agentes.** Justificativa: há vários passos e um teto. Contraexemplo: a escolha erra quando a tarefa é um campo só, ou quando os papéis têm contratos diferentes.

**multiagente.** Justificativa: são três contratos sobre o mesmo artefato. Contraexemplo: a escolha erra quando os papéis ecoam o mesmo contexto, ou quando o que falta é memória do caso entre dias.

**fine_tuning.** Justificativa: o fato já vem do retriever; o que falta é o tom. Contraexemplo: a escolha erra quando o treino grava a tabela de cobertura que muda todo mês.

**destilacao.** Justificativa: existe um professor e o aluno é pequeno. Contraexemplo: a escolha erra quando um teste fecha a recompensa, ou quando um prompt resolve. O DPO não é refeito aqui.

**quantizacao.** Justificativa: INT8 cabe e o código raro é o SLO. Contraexemplo: a escolha erra quando o SLO é o caso médio e INT8 já não cabe.

**inferencia.** Justificativa: o prefixo estável pede cache. Contraexemplo: a escolha erra com prefixo diferente a cada pedido, ou quando o speculative decoding discorda quase sempre.

**multimodal.** Justificativa: o dado já está no CSV, que é a tabela. Contraexemplo: a escolha erra quando o dado só existe na imagem.

**evals.** Justificativa: oitenta casos com a resposta do analista são a referência. Contraexemplo: a escolha erra quando não existe referência e a temperatura é lida como verdade.

**producao.** Justificativa: o contrato é p95, teto e abstenção. Contraexemplo: a escolha erra num experimento sem SLO.
