# NOTICE — Trilha Avançada

Obra nova desta pasta: © 2026 Leandro França de Mello. Todos os direitos reservados (ver [`LICENSE.md`](./LICENSE.md)). Material de terceiros abaixo segue as respectivas licenças.

Este produto inclui referências, trechos curtos de adaptação e dependências de terceiros. Esses trabalhos **mantêm as próprias licenças** e não são relicenciados pela trilha nem pelo tronco UniPDS.

## Jane Street — tutor socrático (MIT)

O arquivo [`tutor/tutor-socratico-ptbr.md`](./tutor/tutor-socratico-ptbr.md) é uma adaptação em português da skill `socratic-tutor` de Jane Street (`https://github.com/janestreet/agent_skills`, pasta `socratic-tutor/`).

```
The MIT License

Copyright (c) 2026 Jane Street Group, LLC <opensource-contacts@janestreet.com>
```

O texto MIT completo está no próprio arquivo do tutor. Esta adaptação **não** é um produto oficial da Jane Street.

## Luciano de Oliveira Nunes — llm-course (Apache-2.0)

Leitura extra opcional, **não vendored nesta pasta**:

- Upstream: https://github.com/lucianoon/llm-course
- Fork usado no repo: https://github.com/leanderdulac/curso-de-engenharia-de-IA
- Recorte já presente no clone: [`referencia/llm-course/`](../../referencia/llm-course/) (módulos 06, 13, 19 + tools)
- Crédito: [`curso/ATRIBUICOES-llm-course.md`](../ATRIBUICOES-llm-course.md)
- SPDX e NOTICE originais: [`referencia/llm-course/LICENSE`](../../referencia/llm-course/LICENSE), [`referencia/llm-course/NOTICE`](../../referencia/llm-course/NOTICE)

O módulo A2 aponta o **módulo 02** desse curso (atenção) como aprofundamento. A11 pode apontar módulos de quantização/serving do mesmo curso. A8 pode apontar alinhamento. A9 pode apontar RL. A10 pode apontar destilação. A1 pode apontar tokenização/amostragem. A3/A4 podem apontar treino e dados. Esses módulos **não** estão no recorte vendored; quem quiser lê no repositório B. O texto, os labs e os testes de A0–A14 (publicados nesta pasta) são originais desta trilha. A6 aponta o módulo 06 do llm-course (LoRA) sem copiá-lo. O ADR do A12 não copia o do M09. A13 não copia labs sklearn de terceiros.

## Modelos e tokenizers (Hugging Face)

Os labs baixam pesos em tempo de execução. Cada modelo traz a licença no card:

| Modelo | Card | Licença lida no card (nov/2026) | Onde |
| --- | --- | --- | --- |
| `HuggingFaceTB/SmolLM2-135M` | https://huggingface.co/HuggingFaceTB/SmolLM2-135M | Apache-2.0 | A2, A11 (PTQ/KV), A8 (DPO/LoRA), A9 (GRPO/LoRA), A10 (aluno), A1 (tokenizer + amostragem), A0 (bancada), A4 (tokenizer / máscara), A5 (SFT / π_SFT), A13 (mean-pool opcional) |
| `HuggingFaceTB/SmolLM2-360M` | https://huggingface.co/HuggingFaceTB/SmolLM2-360M | Apache-2.0 | A10 (professor) |
| `Qwen/Qwen2.5-0.5B` (opcional, `TRILHA_A2_MODELO=...`) | https://huggingface.co/Qwen/Qwen2.5-0.5B | Apache-2.0 | A2 (pesos opcionais); A1 (**só tokenizer**) |
| `ibm-granite/granite-3.1-1b-a400m-instruct` | https://huggingface.co/ibm-granite/granite-3.1-1b-a400m-instruct | Apache-2.0 | A11 (MoE real) |
| `allenai/OLMoE-1B-7B-0924-Instruct` | https://huggingface.co/allenai/OLMoE-1B-7B-0924-Instruct | Apache-2.0 | A11 (só config nesta CPU) |

## scikit-learn (BSD-3-Clause)

O lab A13 importa `sklearn` (`SVC`, `LogisticRegression`, `MLPClassifier`, `TfidfVectorizer`, `make_blobs`). O lab A14 reusa `sklearn` (`Pipeline`, `StandardScaler`, `PolynomialFeatures`, `Ridge`, `KNeighborsClassifier`, `StratifiedKFold`). Licença: BSD-3-Clause, https://github.com/scikit-learn/scikit-learn/blob/main/COPYING. Os algoritmos são citados nos `referencias.md`; o código dos labs é original desta trilha.

## Google Research — Antigravity `/teamwork` (citação, não código)

A caixa [`caixas/antigravity-teamwork.md`](./caixas/antigravity-teamwork.md) comenta o post de Vahab Mirrokni no blog Google Research (13/11/2026) e o post em X do mesmo dia. Texto da caixa é original desta trilha (paráfrase pedagógica). Números e nomes de produto permanecem alegações da fonte:

- https://research.google/blog/advancing-science-engineering-with-antigravitys-teamwork-feature/ (acesso 2026-11-14)
- https://x.com/mirrokni/status/2121351383236436247 (13/11/2026 21:15 UTC)

Não há código, pesos nem suítes do Google nesta pasta. Citar o post **não** transfere licença nem implica endosso.

## @0xTrackmind — harness engineering (citação, não código)

A caixa [`caixas/harness-engineering.md`](./caixas/harness-engineering.md) comenta o artigo «Harness Engineering: How to Fix Your Agent Without Changing the Model» (@0xTrackmind, 21/11/2026). Texto da caixa, templates e a simulação em `caixas/harness/` são originais desta trilha. Os números 40/11/39 do artigo permanecem alegação da fonte (`ilustrativo_nao_medido`). A simulação offline não é medição de LLM (`llm_real` = `nao_calibrado`).

- https://x.com/0xTrackmind/status/2124105677748527453 (21/11/2026; acesso 2026-11-23)
- Anthropic, «Effective harnesses for long-running agents», 26/11/2025: https://www.anthropic.com/research/effective-harnesses-for-long-running-agents (acesso 2026-11-23)
- Anthropic, «Harness design for long-running application development», 24/03/2026: https://www.anthropic.com/research/harness-design-long-running-apps (acesso 2026-11-23)
- OpenAI, Ryan Lopopolo, «Harness engineering: leveraging Codex in an agent-first world», 11/02/2026: https://openai.com/index/harness-engineering/ (acesso 2026-11-23)

Não há código, pesos nem produto dessas fontes nesta pasta. Citar **não** transfere licença nem implica endosso.

## @WillDobrev — harness do zero (citação, não código)

A caixa [`caixas/harness-do-zero.md`](./caixas/harness-do-zero.md) comenta o post de Will Dobrev (@WillDobrev, 04/12/2026) que resume um workshop de Tejas Kumar (IBM). Texto da caixa, templates e o loop em `caixas/harness-zero/` são originais desta trilha. Os números do demo (25 passos, 300 mil tokens, 2 centavos em 28.072 tokens, cache 2 a 3 vezes mais barato, 120 passos) permanecem alegação da fonte (`ilustrativo_nao_medido`). A simulação offline não é medição de LLM (`llm_real` = `nao_calibrado`). Custo de cache com modelo real e modelo local contra API também ficam `nao_calibrado`. Não vimos o workshop. Não há cópia do post nesta pasta.

- https://x.com/WillDobrev/status/2128892587247383006 (04/12/2026; acesso 2026-12-06)

Citar **não** transfere licença nem implica endosso.

## Cinder Zhang — FIN 43900, semana 11 (citação do endereço, sem cópia)

A caixa [`caixas/numero-no-codigo.md`](./caixas/numero-no-codigo.md) aponta a semana 11 de FIN 43900, AI in Finance, de Cinder Zhang (Purdue). O repositório não tem arquivo de licença: todos os direitos reservados a quem os detém. Esta trilha não copia texto, lab, slide nem página daquele repositório. O domínio da caixa é um parecer de serviço (cobertura, latência, churn, incidentes), não o material do curso. Skill, script, verificador, personas e a simulação em `caixas/parecer-numero/` são originais. Um LLM real no parecer ou no painel fica `nao_calibrado`.

- https://github.com/CinderZhang/FIN43900-Fall2026/tree/main/lessons/week-11 (acesso 2026-12-06)

Citar o endereço **não** transfere licença nem implica endosso.

## Stanford CS329Z e papers de recuperação (citação, não código)

A caixa [`caixas/rag-hibrido-do-zero.md`](./caixas/rag-hibrido-do-zero.md) aponta o curso aberto CS329Z — Engineering AI Agents e papers públicos de RAG, BM25, RRF, DPR, HNSW e ColBERT. Todos os direitos reservados a quem os detém. Esta trilha não copia texto, slide, exercício nem trecho desses materiais. O domínio da caixa é um corpus sintético de runbooks. Projeção, BM25, grafo, fusão e o passo do agente em `caixas/rag-hibrido/` são originais. Embedding neural, ColBERT, cross-encoder, relógio de parede e latência de banco vetorial em produção ficam `nao_calibrado`.

- https://cs329z.stanford.edu
- Lewis et al., 2020: https://arxiv.org/abs/2005.11401
- Robertson e Zaragoza, 2009: https://doi.org/10.1561/1500000019
- Cormack, Clarke e Buettcher, 2009: https://doi.org/10.1145/1571941.1572114
- Karpukhin et al., 2020: https://arxiv.org/abs/2004.04906
- Malkov e Yashunin: https://arxiv.org/abs/1603.09320
- Khattab e Zaharia, 2020: https://arxiv.org/abs/2004.12832

Citar o endereço **não** transfere licença nem implica endosso.

## Wang et al. — CodeAct, CS329Z e AgentCore (citação, não código)

A caixa [`caixas/runtime-codeact.md`](./caixas/runtime-codeact.md) aponta o paper de CodeAct (ICML 2024), o curso aberto CS329Z — Engineering AI Agents e a documentação pública do Amazon Bedrock AgentCore Code Interpreter. Todos os direitos reservados a quem os detém. Esta trilha não copia texto, slide, código, benchmark nem exercita a nuvem. O domínio da caixa é um conjunto sintético de logs, métricas e tabelas. Catálogo fixo, emissor determinístico, prelude e a medição em `caixas/runtime-codeact/` são originais. Geração de código por modelo de linguagem, custo, relógio de parede, Firecracker, gVisor, microVM e o isolamento do AgentCore ficam `nao_calibrado`.

- Wang et al., 2024: https://arxiv.org/abs/2402.01030
- https://cs329z.stanford.edu
- https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/code-interpreter-tool.html
- https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/code-interpreter-session-characteristics.html

Citar o endereço **não** transfere licença nem implica endosso.

## Lindholm et al. — livro CUP (citação / leitura, não obra derivada)

Lindholm, Wahlström, Lindsten & Schön, *Machine Learning — A First Course for Engineers and Scientists*, Cambridge University Press, 2022, ISBN 9781108843607. Site: https://smlbook.org.

O aviso de uso pessoal do rascunho/PDF (o aluno deve reler na cópia que baixar) restringe a **uso pessoal**: sem redistribuição, revenda ou uso em **obras derivadas**. Esta pasta **não** contém o PDF, **não** traduz capítulos, **não** copia figuras, exercícios, notação nem a ordem do livro. [`leituras.md`](./leituras.md) aponta o site para o aluno baixar. Aula e lab do A14 são texto original da trilha.

## Hugging Face — LLM Course (citação do endereço, sem cópia)

A caixa [`caixas/pipeline-hf-por-dentro.md`](./caixas/pipeline-hf-por-dentro.md) aponta o curso aberto LLM Course, da Hugging Face, como desenho pedagógico (começar pelo `pipeline()`, depois abrir a caixa). O curso é Apache-2.0; esta trilha não copia texto, notebook nem exercício dele. Texto, lab e testes da caixa são originais desta trilha — autor Leandro França de Mello, lançamento EXP Codes. Modelo real da Hugging Face, tokenizer BPE real e acurácia em dado real ficam `nao_calibrado`.

- https://huggingface.co/learn/llm-course/chapter1/1 (acesso 2026-12-15)

Citar o endereço **não** transfere licença nem implica endosso.

## Entrevista — quando usar e quando não usar (texto original)

A caixa [`caixas/entrevista-quando-usar.md`](./caixas/entrevista-quando-usar.md) é exercício original desta trilha: quinze cenários, gabarito com o módulo que sustenta cada resposta e um verificador offline. Não há cópia de banca, post ou lista de entrevista. Taxa de aprovação de entrevista, candidato humano e juiz por modelo de linguagem ficam `nao_calibrado`. O JSON mede só folhas sintéticas.

## Inferência — prefill, decode e speculative decoding (citação, sem cópia)

A caixa [`caixas/inferencia-prefill-decode.md`](./caixas/inferencia-prefill-decode.md) conta prefill, KV cache e speculative decoding num brinquedo determinístico. Não copia texto nem tabela dos papers. GPU, vLLM, PagedAttention, relógio e tokens por segundo ficam `nao_calibrado`. O relógio de KV cache do A11 não é reescrito aqui.

- Leviathan, Kalman e Matias, 2023: https://arxiv.org/abs/2211.17192
- Chen et al., 2023: https://arxiv.org/abs/2302.01318
- Kwon et al., 2023: https://arxiv.org/abs/2309.06180

Citar o endereço **não** transfere licença nem implica endosso.

## Destilação e RLHF de brinquedo (citação, sem cópia)

A caixa [`caixas/destilacao-rlhf.md`](./caixas/destilacao-rlhf.md) mede um professor tabular ensinando um aluno com menos parâmetros, e uma política de três ações com prêmio verdadeiro ou prêmio de comprimento. Não copia texto nem número dos papers. Não reimplementa o DPO: o cheatsheet continua no M09, o treino no A8, a referência no A9, e a destilação com modelo de linguagem no A10. Modelo de linguagem, reward model neural, GPU e custo ficam `nao_calibrado`.

- Hinton, Vinyals e Dean, 2015: https://arxiv.org/abs/1503.02531
- Ouyang et al., 2022: https://arxiv.org/abs/2203.02155

Citar o endereço **não** transfere licença nem implica endosso.

## Injeção de prompt — documento e ferramenta (citação, sem cópia)

A caixa [`caixas/injecao-de-prompt.md`](./caixas/injecao-de-prompt.md) mede uma regra local sobre uma apólice fictícia e um catálogo fictício. Não copia prompt, usuário nem texto do lab 05 do M02, nem texto da OWASP, nem o paper de injeção indireta. Modelo de linguagem, taxa de jailbreak, MCP real e rede ficam `nao_calibrado`.

- OWASP, LLM01 Prompt Injection: https://genai.owasp.org/llmrisk/llm01-prompt-injection/
- Greshake et al., 2023: https://arxiv.org/abs/2302.12173

Citar o endereço **não** transfere licença nem implica endosso.

## Evals — erro dito com confiança (citação, sem cópia)

A caixa [`caixas/evals-confianca.md`](./caixas/evals-confianca.md) mede uma tabela de confiança e três juízes de regra. Não copia texto nem número de Zheng et al., 2023. Juiz que seja um modelo de linguagem, modelo de linguagem e conjunto de produção ficam `nao_calibrado`.

- Zheng et al., 2023: https://arxiv.org/abs/2306.05685

Citar o endereço **não** transfere licença nem implica endosso.

## @undefinedKi — Second Brain OS (MIT; cópia com aviso)

O guia Second Brain OS (@undefinedKi, repositório undefined-ui/second-brain-os, site https://secondbrainos.dev/) é distribuído sob a licença MIT. Commit conferido: 53aea8231aff3024352e21839dc08668f7ecc0b9. A cópia está em [`caixas/second-brain-os/fonte-mit/`](./caixas/second-brain-os/fonte-mit/INDICE.md), com o [LICENSE](./caixas/second-brain-os/fonte-mit/LICENSE-original/LICENSE) ao lado. A caixa [`caixas/second-brain-os.md`](./caixas/second-brain-os.md) é texto nosso e aponta para essas cópias. As cópias mantêm a licença MIT e não são relicenciadas pela trilha nem pelo tronco UniPDS (CC BY-NC-ND 4.0). O aviso de copyright do original não traz nome de titular; fica como está.

```
MIT License

Copyright (c) 2026

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

Números citados pelo guia (benchmarks, preços, alegações de fornecedores) são alegações das fontes que ele aponta, marcadas `ilustrativo_nao_medido` na caixa, não medições desta trilha. Papers, whitepapers do Google e o gist do Karpathy entram só como link, dentro das cópias.

- Site: https://secondbrainos.dev/
- Repositório: https://github.com/undefined-ui/second-brain-os
- Divulgação no X pelo MIT CSAIL: https://x.com/MIT_CSAIL/status/2132158665675112644 (o guia não é do MIT; o autor é @undefinedKi)

## Faria — Recursive Self-Improvement (citação, sem cópia)

A caixa [`caixas/rsi-autoaperfeicoamento.md`](./caixas/rsi-autoaperfeicoamento.md) aponta o paper de Samuel Faria (BTG Pactual), *Recursive Self-Improvement: The Foundations of Self-Transforming Intelligence*, alphaXiv, 23 de dezembro de 2026. Todos os direitos reservados a quem os detém. Esta trilha não copia texto, figura, tabela nem número desse paper. O resumo na caixa e em [`leituras.md`](./leituras.md) é autoral. O laboratório em `caixas/rsi-autoaperfeicoamento/` é original: solucionador de uma dimensão, melhorador de regra, aceite ruidoso, avaliador arquivado e limiar de amortização. RSI em modelo de linguagem, melhorador neural, aceleração em pesquisa real, custo de treino e avaliador humano ficam `nao_calibrado`. Curvas analíticas do paper e resultados publicados de otimização de prompt ficam `ilustrativo_nao_medido`.

- https://www.alphaxiv.org/abs/2612.recursive-self-improvement-intelligence (acesso 2026-12-27)

Citar o endereço **não** transfere licença nem implica endosso.

## Papers (citação acadêmica, não código)

Ver os `referencias.md` de cada módulo publicado. Citar um paper não transfere a licença do artigo para esta pasta.

## Tronco UniPDS (CC BY-NC-ND 4.0)

A trilha **cita** pastas e checkpoints de M01–M09 (por exemplo o lab de temperature do M01 e o LoRA do M09) sem copiar nem editar esses arquivos. O caso Amplitude Seguros é o mesmo da pós; datasets JSONL do M09 não são republicados aqui.
