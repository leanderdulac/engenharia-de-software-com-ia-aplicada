# Trilha Avançada: Customização de LLMs

Trilha **opcional**, fora das 240 h de M01–M09. Não altera a grade, os checkpoints C01–C09, o progresso do LMS nem o app em `curso/ead`.

Você já treinou LoRA na Amplitude (M09) e já mexeu em temperature (M01). Esta trilha abre a caixa: o bloco Transformer, o treino token a token, preferências, RL com recompensa verificável, destilação, MoE e serving. Hardware: CPU, Colab gratuito (T4) ou Mac Apple Silicon — modelos de 0,1B a ~1,7B. O curso **não** fornece GPU.

**Pré-requisito da trilha:** M09 concluído (C09.3 e C09.4). Sem isso, os labs posteriores que reusam o harness Amplitude não fazem sentido.

**Licença:** © 2026 Leandro França de Mello. Todos os direitos reservados. Veja [`LICENSE.md`](./LICENSE.md) e [`NOTICE.md`](./NOTICE.md). Material de terceiros no NOTICE segue as próprias licenças. O tronco continua CC BY-NC-ND 4.0; esta trilha **não** altera essa licença e cita M01–M09 sem editá-los.

## Por que existe

No tronco, embeddings de *sentença* e RAG aparecem no M01; LoRA em `q_proj`/`v_proj` aparece no M09; o bloco em si (Q, K, V, máscara causal, RoPE, RMSNorm) **não é aula**. Uma comparação interna de tópicos de customização de LLMs mediu essa lacuna em 0% no bloco Transformer. A trilha fecha isso com texto original e lab executável — sem copiar ementa externa.

O que o tronco já cobre bem (dados, SFT, LoRA/QLoRA, harness, governança, decisão de *não* treinar) **não é reescrito aqui**. Cada módulo aponta para a pasta de M01–M09 correspondente.

## Relação com M01–M09

| Você viu no tronco | Esta trilha acrescenta |
| --- | --- |
| M01: temperature/top-K como sliders; embedding de sentença no Neo4j; “o LLM amostra o próximo token” | A1: tokenização e custo PT/EN; logits→softmax; o laço token a token. A2: o bloco que *produz* esses logits. |
| M04: ReAct / plan-and-execute como **agente** | A7: raciocínio como **dado e treino** (CoT, self-consistency, verificador). |
| M08: tiering, eval gate, “MoE ≠ multiagente” numa nota | A11: MoE de verdade (router, experts, quantização, KV cache, serving). |
| M09: decision framework, JSONL, LoRA/QLoRA, harness, GRPO *sem* atualizar pesos | A3–A6, A8–A10, A12: treino por dentro, máscara do assistant, LoRA de produção, DPO/família, GRPO que treina, destilação, capstone da trilha. |

Rota mínima (~45 h, quando os módulos existirem): A0 → A1 → A2 → A5 → A6 → A8 → A11 → A12 (versão curta). Quem só quer a maior lacuna faz **A2 agora**. A5 produz π_SFT; A8/A9/A10 o reusam se o adapter existir (`TRILHA_PI_SFT=0` desliga). A trilha completa (A0–A12) está publicada nesta pilha. A13 e A14 são módulos **opcionais extra**. Lista de leitura: [`leituras.md`](./leituras.md).

## Índice dos 15 módulos

Checkpoints da trilha usam o prefixo **CA** para não colidir com C01–C09. Horas = estudo + lab do aluno, não horas de vídeo.

| # | Módulo | Horas | Pré-req. | Status | Fecha (interno) |
| --- | --- | ---: | --- | --- | --- |
| [A0](./modulo-a0/README.md) | Bancada: ambiente, medição e orçamento de GPU | 2 | M09 (C09.3, C09.4) | **publicado** | versões, memória, `bancada.json` |
| [A1](./modulo-a1/README.md) | Por dentro do LLM: tokens, logits e amostragem | 4 | A0 (ver nota) | **publicado** | tokenização, softmax, top-p |
| [A2](./modulo-a2/README.md) | O bloco Transformer, peça por peça | 6 | A1 (ver nota) | **publicado** | atenção, QKV, máscaras, bloco, decoder-only |
| [A3](./modulo-a3/README.md) | Treino por dentro | 6 | A2 | **publicado** | shift, CE, LR, accumulation, precisão |
| [A4](./modulo-a4/README.md) | Dados para SFT no nível do token | 4 | A1 + M09 M2 | **publicado** | chat template, máscara, EOS |
| [A5](./modulo-a5/README.md) | SFT sério | 6 | A3, A4 | **publicado** | assistant-only, esquecimento, tracking |
| [A6](./modulo-a6/README.md) | LoRA na prática de produção | 5 | A5 | **publicado** | alvos, merge, multi-adapter, GGUF |
| [A7](./modulo-a7/README.md) | Raciocínio treinável | 5 | A1, M04 U2 | **publicado** | CoT, self-consistency, verificadores |
| [A8](./modulo-a8/README.md) | Alinhamento por preferências | 7 | A5, A6 (ver nota) | **publicado** | DPO e família |
| [A9](./modulo-a9/README.md) | RL com recompensa verificável | 8 | A7, A8 (ver nota) | **publicado** | REINFORCE → GRPO |
| [A10](./modulo-a10/README.md) | Destilação | 6 | A5, A7 (ver nota) | **publicado** | professor/aluno, logits, licença |
| [A11](./modulo-a11/README.md) | MoE, quantização e serving | 9 | A2, A6 (ver nota) | **publicado** | experts, PTQ/QAT, KV cache |
| [A12](./modulo-a12/README.md) | Projeto final da trilha | 10 | A5 + dois de A8–A11 | **publicado** | capstone sobre o ADR do M09 |
| [A13](./modulo-a13/README.md) | Generalização clássica: Vapnik, VC e SVM — e onde ela falha em LLMs | 4 | A5 | **publicado** (opcional extra) | ERM, VC, SVM, Zhang 2017, bound vácuo |
| [A14](./modulo-a14/README.md) | Medindo generalização na prática | 4 | A5 (A13 recom.) | **publicado** (opcional extra) | hold-out, vazamento, k-fold, IC, viés–variância |

**Total previsto A0–A12:** 78 h. **A13:** +4 h. **A14:** +4 h. Ambos **fora** das 78 h e das 240 h obrigatórias.

## Caixas de estudo de caso (opcional, ~30 min)

Não são módulo. Sem CA. **Fora** das 78 h, das horas do A13/A14 e das 240 h. Índice: [`caixas/README.md`](./caixas/README.md). Leitura: [`leituras.md`](./leituras.md).

| Caixa | Tempo | Liga |
| --- | ---: | --- |
| [Antigravity `/teamwork` (Google Research, 13/11/2026)](./caixas/antigravity-teamwork.md) | ~30 min | A7, A12, A13; eval do M09 só como referência conceitual |
| [Harness engineering (consertar o agente sem trocar o modelo)](./caixas/harness-engineering.md) | ~30–45 min | M09; A4, A5, A7, A12, A13, A14 |
| [Programação tática e estratégica](./caixas/programacao-tatica-vs-estrategica.md) | ~30–45 min | A7, A12, A14; caixa de harness |
| [Vários harnesses (produtor, revisor, falsificador)](./caixas/multi-harness.md) | ~30–45 min | A7, A14, M09; caixas de harness e tática |
| [Harness do zero](./caixas/harness-do-zero.md) | ~30–45 min | módulo 4 (orçamento por seção); caixas de harness e multi-harness |
| [Número no código, julgamento no modelo](./caixas/numero-no-codigo.md) | ~30–45 min | módulo 3 (§3.4, skill); guardrail do módulo 2; A14; M09; caixa multi-harness |
| [RAG híbrido do zero](./caixas/rag-hibrido-do-zero.md) | ~30–45 min | M01 (buscar antes de gerar); A14; caixa número no código |
| [Execução de código em runtime e CodeAct](./caixas/runtime-codeact.md) | ~30–45 min | caixa harness do zero (teto e laço); A7 (verificador); módulo 4 |
| [Pipeline da Hugging Face, por dentro](./caixas/pipeline-hf-por-dentro.md) | ~30–45 min | M01 (temperature, modelo pronto); A1 (tokens/logits); A2 (o bloco); A14 (score ≠ certeza) |
| [Entrevista: quando usar e quando não usar](./caixas/entrevista-quando-usar.md) | ~45 min | M01–M04, M08, M09; A0, A1, A2, A5, A8, A9, A10, A11, A14; caixas de RAG híbrido, harness do zero, multi-harness e pipeline |
| [Inferência: prefill, decode, KV cache e speculative decoding](./caixas/inferencia-prefill-decode.md) | ~30–45 min | A11 (KV cache); A2 (o bloco); entrevista, cenário de inferência |
| [Destilação e RLHF, no brinquedo](./caixas/destilacao-rlhf.md) | ~30–45 min | A10 (destilação); A8 e M09 (DPO, só referência); A9 (recompensa verificável) |
| [Injeção de prompt: documento e ferramenta](./caixas/injecao-de-prompt.md) | ~30–45 min | M02 lab 05 (safeguard por API, não copiado); M03 (MCP); entrevista, cenário de ferramenta |
| [Evals: o erro dito com confiança](./caixas/evals-confianca.md) | ~30–45 min | A14 (hold-out); M08 (eval); caixa do pipeline (score ≠ certeza); entrevista, cenário de evals |
| [Second Brain OS: lacunas que o guia mostra](./caixas/second-brain-os.md) | ~30–45 min | cópia MIT em `second-brain-os/fonte-mit/`; M02 lab 01; harness do zero; evals; RAG híbrido |
| [Autoaperfeiçoamento recursivo (RSI)](./caixas/rsi-autoaperfeicoamento.md) | ~30–45 min | A14 (hold-out); evals; destilação; persistência, recursão, ponte e amortização |

### Nota sobre A2 ter saído antes de A1

A ordem de *construção* (A2 → A11 → A8 → A9 → A10 → A1 → A0) entregou primeiro a lacuna maior. A0 agora existe: versões, p50/p95, envelope. A1 já preenchia o sampler sem `bancada.json`; quem cursar na ordem pedagógica começa pelo A0.

A11 oficialmente pede A6; A6 agora está publicado (alvos/merge/multi-adapter; GGUF `nao_calibrado`). CA11.3 **executa** LoRA experts vs router no brinquedo; Granite packed 3D inspecionado em meta; treino Granite/T4/`vLLM` `nao_calibrado`.

A8 oficialmente pede A5/A6; ambos publicados (π_SFT opcional). DPO parte do adapter A5 se existir. Pares originais no padrão do M09 (sem copiar o JSONL). T4/harness/IC não calibrados.

A9 oficialmente pede A7 e A8; A7 publicado (CoT/SC no 135M; GSM8K `nao_calibrado`). GRPO parte de π_SFT se existir (testes usam `TRILHA_PI_SFT=0`). Demo GRPO do M09 citado e **não** copiado. T4 / G grande / IC = `nao_calibrado`.

A10 oficialmente pede A5 e A7; ambos publicados. Aluno = π_SFT + LoRA novo (ou base). Professor = SmolLM2-360M (Apache-2.0, mesmo tokenizer). T4 / custo/1k = `nao_calibrado`. A queda dos logits (0,383) foi reinvestigada: máscara/shift/T² certos; perda mista α=0,5 chega a 0,567 e ainda não vence a CE.

A1 oficialmente pede A0; A0 agora está publicado (CPU, SmolLM2-135M, T4 `nao_calibrado`). Qwen2.5-0.5B no A1 entra só como tokenizer.

A4 oficialmente pede A1 + M09 M2. JSONL do tronco e oasst1 não são lidos: diálogos originais no espírito Amplitude; template ASCII declarado (o base SmolLM2 não traz `chat_template`).

## Como rodar o que já existe (A0–A14)

```bash
cd curso/trilha-avancada
pip install -r requirements.txt          # CPU; no Colab, veja o README do módulo
python modulo-a2/lab/lab_a2.py           # A2.1 + A2.2 → modulo-a2/saidas/ca2.json
python modulo-a11/lab/lab_a11.py         # A11.1–A11.6 → modulo-a11/saidas/ca11.json
python modulo-a8/lab/lab_a8.py           # A8.1–A8.5 → modulo-a8/saidas/ca8.json
python modulo-a9/lab/lab_a9.py           # A9.1–A9.5 → modulo-a9/saidas/ca9.json
python modulo-a10/lab/lab_a10.py         # A10.1–A10.6 → modulo-a10/saidas/ca10.json
python modulo-a1/lab/lab_a1.py           # A1.1–A1.2 → modulo-a1/saidas/ca1.json
python modulo-a0/lab/lab_a0.py           # A0.1 → modulo-a0/saidas/ca0.json
python modulo-a3/lab/lab_a3.py           # A3.1–A3.3 → modulo-a3/saidas/ca3.json
python modulo-a4/lab/lab_a4.py           # A4.1–A4.4 → modulo-a4/saidas/ca4.json
python modulo-a5/lab/lab_a5.py           # A5.1–A5.4 → modulo-a5/saidas/ca5.json + execucao/pi_sft/
python modulo-a6/lab/lab_a6.py           # A6.1–A6.4 → modulo-a6/saidas/ca6.json
python modulo-a7/lab/lab_a7.py           # A7.1 → modulo-a7/saidas/ca7.json
python modulo-a12/lab/lab_a12.py         # A12.1–A12.2 → modulo-a12/saidas/ca12.json
python modulo-a13/lab/lab_a13.py         # A13.1–A13.5 → modulo-a13/saidas/ca13.json
python modulo-a14/lab/lab_a14.py         # A14.1–A14.6 → modulo-a14/saidas/ca14.json
python -m pytest -q                      # inclui modelos pequenos (marca `modelo`)
python -m pytest -q -m "not modelo"      # só CPU, sem baixar pesos de 135M / configs HF
python -m pytest caixas/testes -q        # links/âncoras das caixas /teamwork, harness, tática, multi-harness, harness do zero, número no código, RAG híbrido, runtime CodeAct, pipeline HF, entrevista, inferência, destilação, injeção, evals, Second Brain OS e RSI
```

Detalhes, Colab e checkpoints: [`modulo-a2/README.md`](./modulo-a2/README.md), [`modulo-a11/README.md`](./modulo-a11/README.md), [`modulo-a8/README.md`](./modulo-a8/README.md), [`modulo-a9/README.md`](./modulo-a9/README.md), [`modulo-a10/README.md`](./modulo-a10/README.md), [`modulo-a1/README.md`](./modulo-a1/README.md), [`modulo-a0/README.md`](./modulo-a0/README.md), [`modulo-a3/README.md`](./modulo-a3/README.md), [`modulo-a4/README.md`](./modulo-a4/README.md), [`modulo-a5/README.md`](./modulo-a5/README.md), [`modulo-a6/README.md`](./modulo-a6/README.md), [`modulo-a7/README.md`](./modulo-a7/README.md), [`modulo-a12/README.md`](./modulo-a12/README.md), [`modulo-a13/README.md`](./modulo-a13/README.md), [`modulo-a14/README.md`](./modulo-a14/README.md), caixas [`caixas/antigravity-teamwork.md`](./caixas/antigravity-teamwork.md), [`caixas/harness-engineering.md`](./caixas/harness-engineering.md), [`caixas/programacao-tatica-vs-estrategica.md`](./caixas/programacao-tatica-vs-estrategica.md) e [`caixas/multi-harness.md`](./caixas/multi-harness.md), [`caixas/harness-do-zero.md`](./caixas/harness-do-zero.md), [`caixas/numero-no-codigo.md`](./caixas/numero-no-codigo.md), [`caixas/rag-hibrido-do-zero.md`](./caixas/rag-hibrido-do-zero.md) e [`caixas/runtime-codeact.md`](./caixas/runtime-codeact.md), [`caixas/entrevista-quando-usar.md`](./caixas/entrevista-quando-usar.md), [`caixas/inferencia-prefill-decode.md`](./caixas/inferencia-prefill-decode.md), [`caixas/destilacao-rlhf.md`](./caixas/destilacao-rlhf.md), [`caixas/injecao-de-prompt.md`](./caixas/injecao-de-prompt.md), [`caixas/evals-confianca.md`](./caixas/evals-confianca.md), [`caixas/second-brain-os.md`](./caixas/second-brain-os.md), [`caixas/rsi-autoaperfeicoamento.md`](./caixas/rsi-autoaperfeicoamento.md), leituras [`leituras.md`](./leituras.md). A11.2 tenta o Granite 1B-A400M; se não couber, o JSON traz `nao_coube` e a config ainda vale. A8.5, A9.5 e A10.6 (T4 / harness / IC / G grande / custo/1k) ficam `nao_calibrado` nesta CPU. A13.3 tenta mean-pool SmolLM2; se falhar, declara TF-IDF.

## Tutor socrático (opcional)

Não vale nota. Não substitui CA*. Copie [`tutor/tutor-socratico-ptbr.md`](./tutor/tutor-socratico-ptbr.md) **e** o mapa do módulo em `modulo-a*/tutor/` no assistente. Origem MIT: Jane Street; ver NOTICE.

## Leitura extra (Apache-2.0, isolada)

O fork `leanderdulac/curso-de-engenharia-de-IA` (upstream `lucianoon/llm-course`) tem módulos 01–12 sobre temas parecidos. Neste clone só estão 06, 13 e 19, em [`referencia/llm-course/`](../../referencia/llm-course/). Crédito: [`curso/ATRIBUICOES-llm-course.md`](../ATRIBUICOES-llm-course.md). Cada A# pode apontar o módulo correspondente de lá; o texto da trilha continua nosso. **Não** executamos os labs 01–05/07–12 desse fork neste PR.

## O que vem depois deste PR

Trilha A0–A14 nesta pilha, caixas `/teamwork`, [harness](./caixas/harness-engineering.md), [tática](./caixas/programacao-tatica-vs-estrategica.md), [multi-harness](./caixas/multi-harness.md), [harness do zero](./caixas/harness-do-zero.md), [número no código](./caixas/numero-no-codigo.md), [RAG híbrido](./caixas/rag-hibrido-do-zero.md) e [runtime CodeAct](./caixas/runtime-codeact.md), [pipeline HF](./caixas/pipeline-hf-por-dentro.md), [entrevista](./caixas/entrevista-quando-usar.md), [inferência](./caixas/inferencia-prefill-decode.md), [destilação](./caixas/destilacao-rlhf.md), [injeção](./caixas/injecao-de-prompt.md), [evals](./caixas/evals-confianca.md), [Second Brain OS](./caixas/second-brain-os.md), [RSI](./caixas/rsi-autoaperfeicoamento.md), e [`leituras.md`](./leituras.md).
