# Caixa — Autoaperfeiçoamento recursivo (RSI)

Leitura opcional, ~30–45 min. Sem CA. Não entra nas 78 h de A0–A12, nas +4 h do A13, nas +4 h do A14 nem nas 240 h. Índice: [../README.md](../README.md).

Autor: Leandro França de Mello. Lançamento: EXP Codes.

Um sistema que só entrega uma resposta melhor ainda não mostrou que o procedimento que produz a próxima resposta melhorou. Esta caixa separa quatro afirmações que o uso comum da sigla RSI mistura, e mede as quatro num brinquedo. O [A14](../modulo-a14/README.md) mede generalização com hold-out. A [caixa de evals](./evals-confianca.md) já mostrou o score alto do lado errado. A [caixa de destilação](./destilacao-rlhf.md) mostrou um aluno que não ganha o parâmetro que falta. Aqui o objeto é a linhagem: o que sobrevive, o que é reusado, o que de fato rende sucessor melhor, e o que só parece progresso porque o avaliador mudou.

## 0. Honestidade

Não há modelo de linguagem, não há melhorador neural e não há pesquisa autônoma. O artefato é um inteiro `theta`. A qualidade verdadeira é a proximidade de um alvo. O melhorador propõe vizinhos, avalia e retém. A unidade de custo é uma avaliação do brinquedo, não um token e não um segundo de GPU.

O paper entra só como endereço e como resumo nosso. Não copiamos trecho, figura, tabela nem número:

- Samuel Faria (BTG Pactual). *Recursive Self-Improvement: The Foundations of Self-Transforming Intelligence*. alphaXiv, 23 de dezembro de 2026. <https://www.alphaxiv.org/abs/2612.recursive-self-improvement-intelligence> (acesso 2026-12-27).

Todos os direitos reservados a quem os detém. Não há endosso. Citar não transfere licença. Registro em [../NOTICE.md](../NOTICE.md). A lista de leitura está em [../leituras.md](../leituras.md).

O resumo autoral, em uma frase: o texto trata RSI como família de afirmações condicionais sobre capacidade de melhoria herdada, e pede evidência distinta para persistência, recursão, ganho efetivo e aceleração. Curvas analíticas e resultados publicados de otimização de prompt ficam `ilustrativo_nao_medido`. Esta caixa não os reproduz.

O que **nós** medimos está em [`rsi-autoaperfeicoamento/execucao/medicao.json`](./rsi-autoaperfeicoamento/execucao/medicao.json). Vinte seeds, `0..19`. Desvio = amostral (n−1). O alvo é `20 + (seed % 5)`. A qualidade é `max(0, 1 − |theta − alvo| / 32)`.

Ficam `nao_calibrado`: `rsi_em_modelo_de_linguagem`, `melhorador_neural`, `aceleracao_em_pesquisa_real`, `custo_de_treino`, `avaliador_humano`.

Ficam `ilustrativo_nao_medido`: `curvas_analiticas_do_paper`, `resultados_publicados_de_otimizacao_de_prompt`.

## 1. Quatro afirmações, dois objetos

Persistência: a mudança sobrevive ao episódio em que nasceu. Recursão estrutural: a mudança herdada altera o procedimento que gera, avalia ou retém o sucessor seguinte. Recursão efetiva: esse procedimento alterado produz sucessor melhor sob uma comparação dita de antemão — mesma tarefa, mesmo avaliador congelado, mesmo tipo de orçamento. Aceleração: o ganho por unidade de recurso sobe de uma rodada para a seguinte.

Melhorar o *artefato* (o solucionador, o prompt, o programa da tarefa) pode cumprir persistência e ainda deixar o melhorador intacto. Melhorar o *melhorador* é outra conta.

Duas linhagens partem de `theta = 0`. Oito gerações. O melhorador `v0` dá passo 1 e olha dois vizinhos. O melhorador `v1` dá passo 3 e olha três vizinhos. Na linhagem só-artefato, `v0` nunca muda. Na linhagem meta, a geração 1 testa `v1` contra `v0` no mesmo artefato; se `v1` rende qualidade maior, as gerações seguintes herdam `v1`.

| Conta | 20 seeds |
| --- | --- |
| persistência, só artefato | `1.0` ± `0.0` |
| qualidade final, só artefato | `0.5625` ± `0.0454` |
| ganho total, só artefato | `0.25` ± `0.0` |
| ganho da rodada 1, só artefato | `0.0312` ± `0.0` |
| ganho da rodada final, só artefato | `0.0312` ± `0.0` |
| aceleração, só artefato | `0.0` ± `0.0` |
| meta aceitou `v1` | `1.0` ± `0.0` |
| recursão estrutural, linhagem meta | `1.0` ± `0.0` |
| qualidade final, linhagem meta | `0.975` ± `0.0128` |
| ganho total, linhagem meta | `0.6625` ± `0.0471` |
| recursão efetiva | `1.0` ± `0.0` |
| ganho por avaliação, início da meta | `0.0104` ± `0.0` |
| ganho por avaliação, depois da meta | `0.0469` ± `0.0` |
| aceleração, linhagem meta | `1.0` ± `0.0` |

A linhagem só-artefato persiste: as vinte seeds terminam com qualidade maior do que no início, e o ganho total é `0.25` em todas. O melhorador continua `v0`. O ganho por rodada não sobe: `0.0312` na primeira e na última. Persistência sem aceleração.

A linhagem meta herda `v1` nas vinte seeds. A qualidade final média é `0.975`, contra `0.5625` da linhagem que só mexeu no artefato. A comparação usa o mesmo ponto de partida e o mesmo avaliador verdadeiro. Isso é recursão efetiva neste brinquedo. O ganho por avaliação sobe de `0.0104` para `0.0469` depois da herança. Isso é aceleração local. Na seed 0 a trilha da meta chega a `0.9688` na quarta geração e o ganho da última rodada cai a `0.0`: acelerar um trecho não autoriza curva infinita.

Há ainda um contraexemplo de recursão estrutural sem ganho. Duas linhagens buscam os mesmos vizinhos. Uma mantém a ordem. A outra inverte a ordem a cada geração e herda a inversão. A retenção escolhe o mesmo máximo, independente da ordem.

| Conta | 20 seeds |
| --- | --- |
| trilhas iguais, ordem fixa e ordem herdada | `1.0` ± `0.0` |
| recursão efetiva nesse contraexemplo | `0.0` ± `0.0` |

O procedimento mudou e foi reusado. O sucessor não ficou melhor. Recursão estrutural, sozinha, não fecha a palavra “melhoria”.

## 2. Aceite ruidoso acumula erro

O artefato começa no alvo: qualidade verdadeira `1.0`. Dezesseis gerações. O critério ingênuo propõe um vizinho e aceita se o score com ruído do candidato passa o score com ruído do atual. O ruído é uniforme em `[-0.28, 0.28]`, sorteado de forma determinística pela seed. O critério controlado olha a qualidade verdadeira e só aceita o vizinho que sobe essa qualidade. No alvo, o controlado recusa os dois vizinhos.

| Conta | 20 seeds |
| --- | --- |
| delta verdadeiro, aceite ingênuo | `-0.0328` ± `0.0372` |
| delta observado, aceite ingênuo | `-0.0438` ± `0.2107` |
| delta verdadeiro, aceite controlado | `0.0` ± `0.0` |
| quedas da qualidade verdadeira, ingênuo | `4.45` ± `1.7313` |
| aceites falsos | `4.45` ± `1.7313` |
| qualidade verdadeira caiu no fim, ingênuo | `0.65` ± `0.4894` |
| controlado não caiu | `1.0` ± `0.0` |
| observado sobe e verdadeiro cai | `0.2` ± `0.4104` |

O máximo do delta verdadeiro ingênuo é `0.0`: nenhuma seed termina acima do ponto de partida. O mínimo é `-0.1562`. Em treze das vinte seeds a qualidade verdadeira termina abaixo de `1.0`. Em todas as vinte há pelo menos duas quedas no caminho (`min` `2.0`, média `4.45`). O aceite controlado permanece em `1.0` nas vinte seeds. A média do delta observado ingênuo também é negativa; em quatro seeds o observado sobe enquanto o verdadeiro cai. Confiança numa avaliação isolada não é confiança numa linhagem. Cada aceite falso entra no estado que julga o aceite seguinte.

Na seed 0 o ingênuo termina de novo em `1.0`, depois de três quedas e três aceites falsos. Voltar ao alvo no fim não apaga o passeio. Na seed 6 o verdadeiro cai `0.0312` e o observado cai `0.4281`.

## 3. Avaliador que deriva, ponte com o arquivo

Dois experimentos. No primeiro o artefato fica congelado. O avaliador da geração `k` soma `0.08 · k` à qualidade verdadeira. Seis gerações. O score reportado sobe. A ponte reavalia o mesmo artefato com o avaliador da geração 0, arquivado.

| Conta | 20 seeds |
| --- | --- |
| ganho reportado, artefato congelado | `0.48` ± `0.0` |
| ganho na ponte, artefato congelado | `0.0` ± `0.0` |
| ilusão no artefato congelado | `1.0` ± `0.0` |

Na seed 0 o score reportado vai de `0.875` a `1.355`. A ponte devolve `0.875`. O artefato não mudou. O número mudou porque o avaliador mudou.

No segundo experimento o melhorador otimiza contra o avaliador da geração. Esse avaliador paga um prêmio por `theta` menor. A qualidade verdadeira continua medindo a distância ao alvo, que está acima do ponto de partida `16 + (seed % 3)`.

| Conta | 20 seeds |
| --- | --- |
| ganho verdadeiro, otimização contra a deriva | `-0.1875` ± `0.0` |
| ganho reportado, otimização contra a deriva | `5.1165` ± `0.786` |
| ponte desmente o ganho reportado | `1.0` ± `0.0` |

O reportado sobe em todas as seeds (`min` `3.6525`, `max` `6.5325`). O verdadeiro cai `0.1875` em todas. Na seed 0 a qualidade verdadeira vai de `0.875` a `0.6875`, e o score da geração chega a `5.4875`. Sem o avaliador arquivado, a linhagem parece ter melhorado. Com a ponte, o sucessor piorou na tarefa que a comparação original media.

Trocar o avaliador no meio da linhagem pode ser necessário. O que a troca exige é uma ponte, um artefato retido, ou outro modelo explícito de medida. Sem isso, o histórico deixa de ser comparável.

## 4. Limiar de amortização da meta-melhoria

Melhorar o melhorador custa propor, testar e reter a mudança. Esse custo só se paga se o horizonte de usos futuros devolver benefício suficiente. A identidade da conta, com benefício `Δ` constante por uso e custo `C`, é `N(H) = H·Δ − C`. O limiar é `H > C/Δ`. Os valores `C = 8` e `Δ = 2` são unidades do brinquedo, declaradas no JSON. Não são preço de GPU.

| Conta | 20 seeds |
| --- | --- |
| limiar `H` | `4.0` ± `0.0` |
| líquido no horizonte 3 | `-2.0` ± `0.0` |
| líquido no horizonte longo | `5.9` ± `1.6512` |
| paga no horizonte 3 | `0.0` ± `0.0` |
| paga no horizonte longo | `1.0` ± `0.0` |
| benefício de qualidade, meta menos só-artefato | `0.4125` ± `0.0471` |
| líquido medido no brinquedo | `5.2013` ± `1.5081` |
| paga no brinquedo | `1.0` ± `0.0` |

Horizonte 3 fica abaixo do limiar 4: líquido `-2.0`, e a meta-melhoria não se paga. O horizonte longo é `6 + (seed % 3)`, entre 6 e 8. O líquido médio é `5.9` (`min` `4.0`, `max` `8.0`) e as vinte seeds pagam. A mesma mudança de procedimento é investimento ruim num horizonte e investimento bom noutro.

A conta medida no brinquedo usa o ganho de qualidade da linhagem meta sobre a linhagem só-artefato, vezes a escala 32, menos o custo `C` quando `v1` foi aceito. O benefício médio de qualidade é `0.4125`. O líquido medido médio é `5.2013`. Isso descreve oito gerações deste laboratório. Não descreve o horizonte de um time real.

## 5. Como repetir

```bash
cd curso/trilha-avancada
python caixas/rsi-autoaperfeicoamento/lab/simular.py
```

O script reescreve o JSON. As mesmas seeds produzem o mesmo arquivo. Notas: [`rsi-autoaperfeicoamento/execucao/run-vm.md`](./rsi-autoaperfeicoamento/execucao/run-vm.md).

Nada disso calibra RSI em modelo de linguagem, nem aceleração de pesquisa real. Um otimizador de prompt que sobe a nota da tarefa continua sendo, até prova em contrário, melhoria de artefato.

## 6. Para ir além, sem inventar número

Três perguntas para o caderno. Responda com o JSON, ou declare `nao_calibrado`.

1. Se a linhagem só-artefato ganhar mais gerações e o passo continuar 1, em que ponto o ganho por rodada deixa de ser `0.0312`? Isso seria aceleração, saturação, ou as duas coisas em trechos diferentes?
2. Se o aceite controlado passar a usar o mesmo ruído do ingênuo, a qualidade verdadeira ainda fica monótona? Rode a variante você mesmo; não copie um número daqui.
3. Um paper publica que o prompt novo venceu o prompt velho. Quais das quatro afirmações essa tabela autoriza, e quais ela deixa em aberto?
