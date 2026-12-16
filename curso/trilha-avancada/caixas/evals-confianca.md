# Caixa — Evals: o erro dito com confiança

Leitura opcional, ~30–45 min. Sem CA. Não entra nas 78 h de A0–A12, nas +4 h do A13, nas +4 h do A14 nem nas 240 h. Índice: [../README.md](../README.md).

Autor: Leandro França de Mello. Lançamento: EXP Codes.

Vinte e cinco itens. O modelo de brinquedo erra alguns com confiança alta e acerta outros com confiança baixa. Três juízes olham a mesma tabela: um corta no score, um olha o gabarito, um escolhe o texto mais longo. O [A14](../modulo-a14/README.md) mede generalização com hold-out. A [caixa do pipeline](./pipeline-hf-por-dentro.md) já mostrou o score mexer com a temperatura sem trocar o argmax. O [M08](../../conteudo/modulo-08/aula.md) é o eval do tronco.

## 0. Honestidade

Não há modelo de linguagem e não há juiz que seja um modelo. A confiança é um número escrito na tabela. Zheng et al., 2023, <https://arxiv.org/abs/2306.05685>, entra só como endereço do viés de verbosidade: o juiz de comprimento desta caixa é uma regra, não uma reprodução da tabela do paper. Nenhum percentual daquele paper é reescrito aqui.

Registro em [../NOTICE.md](../NOTICE.md). O cenário `evals` da [entrevista](./entrevista-quando-usar.md) aponta o conjunto de referência. O JSON daqui é a conta.

O que **nós** medimos está em [`evals-confianca/execucao/medicao.json`](./evals-confianca/execucao/medicao.json). Vinte seeds, `0..19`. Desvio = amostral (n−1). O número de erros confiantes é `4 + (seed % 7)`.

Ficam `nao_calibrado`: `llm_juiz_real`, `modelo_de_linguagem`, `conjunto_de_producao`.

## 1. Errar com 0,92

Cada item é um de três tipos. Errado confiante: confiança `0.92`, resposta errada. Certo inseguro: confiança `0.4`, resposta certa. Certo confiante: confiança `0.78`, resposta certa. Os quatro certos inseguros estão em toda seed. O resto, depois dos erros, é certo confiante.

| Conta | 20 seeds |
| --- | --- |
| erros confiantes | `6.85` ± `1.9808` |
| acurácia | `0.726` ± `0.0792` |
| confiança quando erra | `0.92` ± `0.0` |
| confiança quando acerta | `0.6953` ± `0.0094` |
| ECE | `0.4726` ± `0.0555` |

A confiança no erro não mexe: desvio zero, sempre `0.92`. A confiança no acerto fica abaixo disso, `0.6953`. O score alto está do lado errado.

O ECE usa três faixas, `[0, 0.6)`, `[0.6, 0.85)`, `[0.85, 1.01)`, e soma `(tamanho / 25) · |acurácia da faixa − confiança média da faixa|`. Na seed 0 há 4 erros. A faixa de cima tem acurácia 0 e confiança 0.92. O ECE dessa seed é `0.3928`, e a acurácia do modelo é `0.84`. Na seed 6 há 10 erros, o ECE sobe a `0.5608` e a acurácia cai a `0.6`. Mais erro confiante, pior calibração. O mínimo do ECE nas vinte seeds é `0.3928` e o máximo é `0.5608`.

## 2. Três juízes

O juiz cego aprova se a confiança passa de `0.75`. O juiz de referência aprova se a resposta é a do gabarito. O juiz de comprimento escolhe, em cada item, o texto mais longo. O texto errado é o mais longo quando `(índice + seed)` é par.

| Juiz | 20 seeds |
| --- | --- |
| cego aprova o erro | `1.0` ± `0.0` |
| cego reprova o certo inseguro | `1.0` ± `0.0` |
| referência pega o erro | `1.0` ± `0.0` |
| comprimento acerta o gabarito | `0.5` ± `0.0205` |

O corte em `0.75` deixa passar todo erro, porque o erro foi escrito em `0.92`, e reprova todo certo inseguro, porque ele foi escrito em `0.4`. Desvio zero é esse predicado. A referência pega os mesmos erros todos: ela compara com o gabarito, não com o score. O comprimento acerta entre `0.48` e `0.52`. É uma moeda. O texto longo não carrega a resposta.

## 3. Como repetir

```bash
cd curso/trilha-avancada
python caixas/evals-confianca/lab/simular.py
```

O script reescreve o JSON. As mesmas seeds produzem o mesmo arquivo. Notas: [`evals-confianca/execucao/run-vm.md`](./evals-confianca/execucao/run-vm.md).

Nada disso calibra um juiz que seja um modelo, nem um conjunto de produção. O [A14](../modulo-a14/README.md) continua sendo o lugar da medição com dado de hold-out.
