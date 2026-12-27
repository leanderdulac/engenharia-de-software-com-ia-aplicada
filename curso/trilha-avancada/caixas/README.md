# Caixas de estudo de caso

Leituras **opcionais**. **Não** entram nas 78 h de A0–A12, nas +4 h do A13, nas +4 h do A14 nem nas 240 h de M01–M09. Sem checkpoint CA. A caixa `/teamwork` não tem lab. As caixas de harness, tática, multi-harness, harness do zero, número no código, RAG híbrido, runtime CodeAct, pipeline HF, entrevista, inferência, destilação, injeção, evals, Second Brain OS e RSI têm simulação offline (não é LLM; sem API), em `harness/lab/`, `tatica/lab/`, `multi/lab/`, `harness-zero/lab/`, `parecer-numero/lab/`, `rag-hibrido/lab/`, `runtime-codeact/lab/`, `pipeline-hf/lab/`, `entrevista/lab/`, `inferencia/lab/`, `destilacao/lab/`, `injecao/lab/`, `evals-confianca/lab/`, `second-brain-os/lab/` e `rsi-autoaperfeicoamento/lab/`.

| Caixa | Tempo | Liga |
| --- | ---: | --- |
| [Antigravity `/teamwork`](./antigravity-teamwork.md) | ~30 min | A7, A12, A13; eval do M09 só como referência conceitual |
| [Harness engineering](./harness-engineering.md) | ~30–45 min | M09; A4, A5, A7, A12, A13, A14 |
| [Programação tática e estratégica](./programacao-tatica-vs-estrategica.md) | ~30–45 min | A7, A12, A14; caixa de harness |
| [Vários harnesses](./multi-harness.md) | ~30–45 min | A7, A14, M09; caixas de harness e tática |
| [Harness do zero](./harness-do-zero.md) | ~30–45 min | módulo 4 (orçamento por seção); caixas de harness e multi-harness |
| [Número no código, julgamento no modelo](./numero-no-codigo.md) | ~30–45 min | módulo 3 (§3.4, skill); guardrail do módulo 2; A14; M09; caixa multi-harness |
| [RAG híbrido do zero](./rag-hibrido-do-zero.md) | ~30–45 min | M01 (buscar antes de gerar); A14; caixa número no código |
| [Execução de código em runtime e CodeAct](./runtime-codeact.md) | ~30–45 min | caixa harness do zero (teto e laço); A7 (verificador); módulo 4 |
| [Pipeline da Hugging Face, por dentro](./pipeline-hf-por-dentro.md) | ~30–45 min | M01 (temperature, modelo pronto); A1 (tokens/logits); A2 (o bloco); A14 (score ≠ certeza) |
| [Entrevista: quando usar e quando não usar](./entrevista-quando-usar.md) | ~45 min | M01–M04, M08, M09; A0, A1, A2, A5, A8, A9, A10, A11, A14; caixas de RAG híbrido, harness do zero, multi-harness e pipeline |
| [Inferência: prefill, decode, KV cache e speculative decoding](./inferencia-prefill-decode.md) | ~30–45 min | A11 (KV cache); A2 (o bloco); entrevista, cenário de inferência |
| [Destilação e RLHF, no brinquedo](./destilacao-rlhf.md) | ~30–45 min | A10 (destilação); A8 e M09 (DPO, só referência); A9 (recompensa verificável) |
| [Injeção de prompt: documento e ferramenta](./injecao-de-prompt.md) | ~30–45 min | M02 lab 05 (safeguard por API, não copiado); M03 (MCP); entrevista, cenário de ferramenta |
| [Evals: o erro dito com confiança](./evals-confianca.md) | ~30–45 min | A14 (hold-out); M08 (eval); caixa do pipeline (score ≠ certeza); entrevista, cenário de evals |
| [Second Brain OS: lacunas que o guia mostra](./second-brain-os.md) | ~30–45 min | cópia MIT em `second-brain-os/fonte-mit/`; M02 lab 01; harness do zero; evals; RAG híbrido |
| [Autoaperfeiçoamento recursivo (RSI)](./rsi-autoaperfeicoamento.md) | ~30–45 min | A14 (hold-out); evals; destilação; persistência, recursão, ponte e amortização |
