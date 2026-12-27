# Leituras opcionais da Trilha Avançada

Não valem nota. Não substituem CA*. **Nenhum PDF de livro está neste repositório.** O aluno baixa o que quiser, na licença de cada fonte.

## Lindholm, Wahlström, Lindsten & Schön (CUP)

- Andreas Lindholm, Niklas Wahlström, Fredrik Lindsten, Thomas B. Schön. *Machine Learning — A First Course for Engineers and Scientists*. Cambridge University Press, 1ª ed. impressa **2022**, ISBN **9781108843607**. Site oficial: <https://smlbook.org> (acesso 2026-11-18).
- Rascunho PDF: o site aponta um draft da 2ª ed. A numeração abaixo segue os **títulos** publicados na tabela de conteúdos do site em 2026-11-18 (2ª ed. em preparação). Um rascunho datado **4/mar/2026** pode diferir; a 2ª ed. impressa pode mudar de novo. Cite por **tema**, não por página.
- **Licença (crítico):** o material do livro/rascunho é para visualização e download de **uso pessoal**. **Não** redistribuir, **não** revender, **não** usar em obras derivadas. Esta trilha **não** copia texto, figura, exercício, notação nem estrutura de capítulo. Aula e lab do A14 são originais. Confira o aviso na cópia que *você* baixar.

Temas (títulos no site, não no nosso texto de aula):

| Onde na trilha | Tema no livro (site smlbook.org) |
| --- | --- |
| [A3](./modulo-a3/README.md) treino por dentro | “Learning parametric models” — loss, regularização, dados grandes |
| [A13](./modulo-a13/README.md) VC/SVM | “Nonlinear input transformations and kernels” — SVM; o A13 **não** substitui o capítulo |
| [A14](./modulo-a14/README.md) medição empírica | “Understanding, evaluating and improving the performance” — erro em dados novos, estimativa, hiato treino–teste, viés–variância |
| M08 (não editar) | “User aspects of machine learning” / confiança no modelo — paralelo conceitual ao eval gate; leia no tronco M08 |
| M09 (não editar) | mesmo bloco “user aspects” + harness: decisão de *não* treinar; leia no tronco M09 |

## ISLR / ISLP (PDF gratuito oficial)

James, Witten, Hastie, Tibshirani (e Taylor na ed. Python). *An Introduction to Statistical Learning*. Site: <https://www.statlearning.com/> (acesso 2026-11-18). Edição Python (ISLP, 2023): Springer <https://link.springer.com/book/10.1007/978-3-031-38747-0>. Recursos Python: <https://www.statlearning.com/resources-python>. Um PDF da 1ª ed. R (seventh printing) resolveu HTTP 200 em <https://www.statlearning.com/s/ISLRSeventhPrinting.pdf> (2026-11-18); prefira o botão atual do site. Capítulos úteis ao A14, por tema: resampling; linear model selection and regularization; classification.

## Papers abertos (já ligados aos módulos)

| Paper | Link verificado (2026-11-18) | Módulo |
| --- | --- | --- |
| Zhang et al., 2017, *Understanding deep learning requires rethinking generalization* | [arXiv 1611.03530](https://arxiv.org/abs/1611.03530) | A13, A14 |
| Belkin, Hsu, Ma & Mandal, 2019 | [arXiv 1812.11118](https://arxiv.org/abs/1812.11118) | A14 (double descent; **sem** reproduzir figura) |
| Nakkiran et al., 2019, *Deep Double Descent* | [arXiv 1912.02292](https://arxiv.org/abs/1912.02292) | A14 |
| Vapnik & Chervonenkis, 1971 | DOI [10.1137/1116025](https://doi.org/10.1137/1116025) | A13 |
| Cortes & Vapnik, 1995 | DOI [10.1007/BF00994018](https://doi.org/10.1007/BF00994018) | A13 |

## llm-course (Apache-2.0)

Leitura extra isolada: [`NOTICE.md`](./NOTICE.md). Não substitui A3/A13/A14.

## Faria — Recursive Self-Improvement (citação, sem cópia)

Leitura opcional, não vale nota. Samuel Faria (BTG Pactual). *Recursive Self-Improvement: The Foundations of Self-Transforming Intelligence*. alphaXiv, 23 de dezembro de 2026. <https://www.alphaxiv.org/abs/2612.recursive-self-improvement-intelligence> (acesso 2026-12-27). Todos os direitos reservados a quem os detém. Esta trilha não copia trecho, figura nem número. Resumo autoral: o texto trata autoaperfeiçoamento recursivo como família de afirmações condicionais sobre capacidade de melhoria herdada, e separa persistência, recursão estrutural, recursão efetiva e aceleração. A caixa que mede essas distinções no brinquedo é [`caixas/rsi-autoaperfeicoamento.md`](./caixas/rsi-autoaperfeicoamento.md).

## Second Brain OS (MIT)

Leitura opcional, não vale nota. Guia em inglês de @undefinedKi: <https://secondbrainos.dev/> (repositório <https://github.com/undefined-ui/second-brain-os>). Licença MIT, commit conferido `53aea8231aff3024352e21839dc08668f7ecc0b9`. As páginas que copiamos estão em [`caixas/second-brain-os/fonte-mit/`](./caixas/second-brain-os/fonte-mit/INDICE.md). A caixa que aponta as lacunas é [`caixas/second-brain-os.md`](./caixas/second-brain-os.md).

| Tema | Página do guia (commit 53aea82) | Liga no curso |
| --- | --- | --- |
| Mapa: agente ou workflow | <https://github.com/undefined-ui/second-brain-os/blob/53aea8231aff3024352e21839dc08668f7ecc0b9/docs/course-0-map/agents-or-workflows.md> | M04; caixas de harness |
| Contexto: lost in the middle, cache, quatro lugares | [cópia](./caixas/second-brain-os/fonte-mit/course-1-context/how-models-read.md) | M04 unidade 5; [harness do zero](./caixas/harness-do-zero.md) |
| Laço: quatro partes | <https://github.com/undefined-ui/second-brain-os/blob/53aea8231aff3024352e21839dc08668f7ecc0b9/docs/course-2-loop/the-four-parts.md> | [harness do zero](./caixas/harness-do-zero.md); [runtime CodeAct](./caixas/runtime-codeact.md) |
| Condições de parada | [cópia](./caixas/second-brain-os/fonte-mit/track-loop/stop-conditions.md) | [harness do zero](./caixas/harness-do-zero.md) (teto); [caixa](./caixas/second-brain-os.md) (repetição e ratchet) |
| Gate barato, falha fechada | [cópia](./caixas/second-brain-os/fonte-mit/course-3-gate/cheap-decisions.md) | M02 lab 01; [número no código](./caixas/numero-no-codigo.md) |
| Harness: quatro anéis | <https://github.com/undefined-ui/second-brain-os/blob/53aea8231aff3024352e21839dc08668f7ecc0b9/docs/course-4-harness/the-four-rings.md> | caixas de harness |
| Ferramentas e MCP | <https://github.com/undefined-ui/second-brain-os/blob/53aea8231aff3024352e21839dc08668f7ecc0b9/docs/track-harness/tools-and-mcp.md> | [injeção de prompt](./caixas/injecao-de-prompt.md) |
| Evals de resultado e de caminho | [checagens](./caixas/second-brain-os/fonte-mit/course-5-evals/two-kinds-of-checks.md), [juiz](./caixas/second-brain-os/fonte-mit/track-evals/llm-as-judge.md) | [evals](./caixas/evals-confianca.md); A14 |
| Grafos: quando usar | <https://github.com/undefined-ui/second-brain-os/blob/53aea8231aff3024352e21839dc08668f7ecc0b9/docs/track-graph/why-graphs.md> | [RAG híbrido](./caixas/rag-hibrido-do-zero.md); [entrevista](./caixas/entrevista-quando-usar.md) |
| Wiki e RAG | [cópia](./caixas/second-brain-os/fonte-mit/second-brain/wiki-vs-rag.md) | [RAG híbrido](./caixas/rag-hibrido-do-zero.md) |
| Produção | <https://github.com/undefined-ui/second-brain-os/blob/53aea8231aff3024352e21839dc08668f7ecc0b9/docs/course-6-production/operating-agents.md> | M06; M08 |
| Lista de leituras do guia | <https://secondbrainos.dev/resources.html> | — |
