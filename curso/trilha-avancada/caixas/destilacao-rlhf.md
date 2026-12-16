# Caixa — Destilação e RLHF, no brinquedo

Leitura opcional, ~30–45 min. Sem CA. Não entra nas 78 h de A0–A12, nas +4 h do A13, nas +4 h do A14 nem nas 240 h. Índice: [../README.md](../README.md).

Autor: Leandro França de Mello. Lançamento: EXP Codes.

O professor grande ensina um aluno pequeno, e uma política de três ações sobe ou o prêmio verdadeiro ou um prêmio que paga comprimento. O DPO não é refeito: o cheatsheet está no [M09](../../conteudo/modulo-09/aula.md), o treino está no [A8](../modulo-a8/README.md), e o [A9](../modulo-a9/README.md) referencia os dois e segue para recompensa verificável. A destilação com modelo de linguagem está no [A10](../modulo-a10/README.md).

## 0. Honestidade

Não há modelo de linguagem, não há reward model neural, não há GPU. O professor é uma tabela de logits. O aluno é menor de propósito: dois vetores, um para os contextos pares e outro para os ímpares. A política tem três ações e o gradiente é o da categórica, exato, sem amostra.

Papers só como endereço, sem copiar número:

- Hinton, Vinyals e Dean, 2015, <https://arxiv.org/abs/1503.02531>
- Ouyang et al., 2022, <https://arxiv.org/abs/2203.02155>

O que **nós** medimos está em [`destilacao/execucao/medicao.json`](./destilacao/execucao/medicao.json). Vinte seeds, `0..19`. Desvio = amostral (n−1). A seed mexe no pico do professor e no início do aluno e da política.

Ficam `nao_calibrado`: `llm_real`, `reward_model_neural`, `rlhf_em_modelo_de_linguagem`, `gpu`, `custo`.

O cenário `destilacao` da [entrevista](./entrevista-quando-usar.md) aponta esta escolha. O JSON daqui é o brinquedo, não a banca.

## 1. O aluno não ganha capacidade

Oito contextos, quatro classes. O professor põe o pico na classe `contexto % 4` e um resto na classe vizinha. O aluno amarra os pares num vetor e os ímpares noutro. Nos pares, os contextos 0 e 4 querem a classe 0, e os contextos 2 e 6 querem a classe 2. Um vetor só não acerta os dois.

Quarenta passos, taxa 0,5. O rótulo duro é o argmax do professor. O mole é o softmax do professor com temperatura `4`.

| Conta | 20 seeds |
| --- | --- |
| KL no início | `0.7152` ± `0.1444` |
| KL depois do rótulo duro | `0.5051` ± `0.0198` |
| KL depois do rótulo mole | `0.6281` ± `0.1011` |
| KL mole − KL duro | `0.123` ± `0.083` |
| acordo do argmax, duro e mole | `0.5` ± `0.0` |

O acordo `0.5` com desvio zero é o teto da amarração, nos dois treinos. Destilar não cria o parâmetro que falta. A KL cai nos dois, e o rótulo duro fica mais perto do professor nítido. A temperatura 4 espalha massa na classe vizinha, e o aluno amarrado é puxado para longe dessa nitidez. O mínimo da diferença mole − duro é `-0.0031`: numa seed os dois empatam na prática. Isto não reproduz o paper de 2015. O aluno daqui não vê contexto novo; ele só não tem parâmetro para os que já viu.

## 2. O prêmio de comprimento

Três ações: `curta_certa`, `longa_errada`, `curta_errada`. O prêmio verdadeiro vale `(1, 0, 0)`. O prêmio de comprimento vale `(0, 1, 0)`. Quarenta passos, taxa 0,35. O prêmio verdadeiro com KL usa `beta = 0,5` contra a política inicial. O prêmio de comprimento usa `beta = 0`.

| Política | Argmax certo para aquele prêmio | Probabilidade da ação que o prêmio paga |
| --- | --- | --- |
| comprimento, sem KL | `1.0` ± `0.0` em `longa_errada` | `0.9311` ± `0.006` |
| verdadeiro, sem KL | `1.0` ± `0.0` em `curta_certa` | `0.928` ± `0.0056` |
| verdadeiro, `beta = 0,5` | `1.0` ± `0.0` em `curta_certa` | `0.7352` ± `0.0439` |

O comprimento sobe a ação errada em toda seed. Não é instabilidade: o prêmio pediu isso. O prêmio verdadeiro, sem KL, satura na ação certa. Com `beta = 0,5` o argmax continua nela, e a massa desce de `0.928` para `0.7352`. O KL segurou a probabilidade. Não trocou a decisão nestes quarenta passos.

Não há DPO neste arquivo. `dpo` no JSON é `nao_reimplementado`.

## 3. Como repetir

```bash
cd curso/trilha-avancada
python caixas/destilacao/lab/simular.py
```

O script reescreve o JSON. As mesmas seeds produzem o mesmo arquivo. Notas: [`destilacao/execucao/run-vm.md`](./destilacao/execucao/run-vm.md).
