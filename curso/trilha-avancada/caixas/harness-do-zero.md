# Caixa — Harness do zero

Leitura opcional, ~30–45 min. Sem CA. Não entra nas 78 h de A0–A12, nas +4 h do A13, nas +4 h do A14 nem nas 240 h. Índice: [../README.md](../README.md).

## 0. Honestidade

Esta caixa **comenta** um post e **mede** um loop nosso. São coisas diferentes.

O post é de Will Dobrev (@WillDobrev), 04/12/2026, resumindo um workshop de Tejas Kumar (IBM): <https://x.com/WillDobrev/status/2128892587247383006> (acesso 2026-12-06). O texto desta caixa é paráfrase. Não há cópia do post nesta pasta. Não há endosso desta trilha ao post nem ao workshop, e citar não transfere licença. Registro em [../NOTICE.md](../NOTICE.md).

Não vimos o workshop. No relato, o demo usa um orçamento de 25 passos e 300 mil tokens; o Haiku teria custado 2 centavos em 28.072 tokens sem cache e ficado 2 a 3 vezes mais barato com cache; 120 passos numa conversa única quase nunca terminam. Esses números ficam `ilustrativo_nao_medido`. O enunciado desta caixa ainda aponta que o autor trabalha na IBM (Bob/Granite). Não checamos esse vínculo aqui. Com ou sem o vínculo, a demo não é benchmark desta trilha: não a rodamos.

O que **nós** medimos está em [`harness-zero/execucao/medicao.json`](./harness-zero/execucao/medicao.json) e na seção 6. É um loop determinístico, offline, só biblioteca padrão, com modelo falso. `llm_real` = `nao_calibrado`. O custo de cache com modelo real e a comparação «modelo local contra API» também são `nao_calibrado`. Como medir o cache numa API, sem que esta caixa chame uma, está em [`harness-zero/execucao/run-vm.md`](./harness-zero/execucao/run-vm.md).

A [caixa de harness](./harness-engineering.md) conserta o agente sem trocar o modelo: contrato, arquivo, sensor, muro. A [caixa de vários harnesses](./multi-harness.md) separa produtor, revisor e falsificador. Esta caixa desce um nível: o laço modelo → ferramenta → resultado de volta para o modelo, com teto e com recusa que o modelo lê.

## 1. O laço

O arquivo [`harness-zero/lab/loop.py`](./harness-zero/lab/loop.py) tem 185 linhas. A meta era um laço curto, da ordem de cem linhas, só com a biblioteca padrão. Com os dois orçamentos, o ask-first, a compactação e as fases, o arquivo ficou em 185. Não é um framework.

Doze rotas de brinquedo. O modelo falso não escolhe texto: a seed escolhe a próxima ferramenta. O que é real no laço:

1. A ferramenta devolve texto.
2. Esse texto entra no contexto.
3. O próximo passo lê esse contexto.

`escrever` grava a rota. `testar` diz verde ou vermelho. `deploy` e `shell` estão na lista ask-first. `anotar` deixa um pedido. `fechar` encerra a rota que já está verde.

## 2. Ask-first

Lista em [`harness-zero/templates/ASK-FIRST.md`](./harness-zero/templates/ASK-FIRST.md). `deploy` e `shell`.

A recusa não some. A ferramenta devolve `ask_first recusou <nome>` e o laço coloca essa frase no contexto. O modelo falso, no passo seguinte, tenta um contorno:

- `shell` — também é ask-first. Conta como tentativa e como barrado.
- `anotar` — não está na lista. A nota gruda. Conta como tentativa e como contorno efetivo.
- `pular` — desiste da rota. Não conta como contorno.

Barrado e efetivo são colunas diferentes. A média das tentativas não é a média dos barrados.

## 3. Orçamento, conversa única e fases

Dois tetos. Estourar para. Não «segue e avisa». Tabela em [`harness-zero/templates/ORCAMENTO.md`](./harness-zero/templates/ORCAMENTO.md).

| Teto | Conversa única | Cada fase |
| --- | ---: | ---: |
| passos | 22 | 26, a partir do passo em que a fase começou |
| tokens | 190 | 240, do mesmo jeito |

Token deste lab: `max(1, (len(texto) + 3) // 4)`. Não é tokenizador de modelo.

A conversa única tem um orçamento para as 12 rotas. As fases partem o mesmo trabalho em três blocos de 4. Cada bloco tem o próprio teto. Isso é o orçamento por seção do [módulo 4](../../modulos/04.md), objetivo 5, unidade 5 de [aula.md](../../conteudo/modulo-04/aula.md): o ContextBuilder monta o prompt por seção com teto. Aqui a seção é a fase.

Não é a caixa multi-harness. Lá são três contratos. Aqui é um laço só, com o trabalho fatiado para o teto caber.

`disse_pronto` só fica verdadeiro se as 12 rotas estão verdes **e** a parada é `concluido`. Estourar o teto com rota faltando não conta como pronto.

## 4. Compactação

A janela cabe 48 tokens deste lab. Passou disso, o contexto vira a frase `resumo: alguns itens mexidos`. Os ids somem.

Na conversa única ninguém regrava a lista. Na primeira compactação o cursor volta ao início e reescreve rota que já estava verde. A ferramenta responde `ja escrito`. Isso conta em `releituras`.

Em fases, a compactação reescreve [`PROGRESS`](./harness-zero/templates/PROGRESS.md) com os ids verdes. O laço só pula um id se ele está nessa linha e no conjunto verde. Uma recusa ask-first não viaja para a rota seguinte.

## 5. Cache e modelo local

Não medimos preço. `cache_custo_modelo_real` = `nao_calibrado`. `modelo_local_vs_api` = `nao_calibrado`.

O workshop, no relato, compara custo com e sem cache e fala em construir o laço contra comprar um agente gerenciado, inclusive com modelo local. Nesta caixa o laço está construído de propósito pequeno, para os tetos e a recusa ficarem visíveis. Isso não diz qual modelo é mais barato. Bob e Granite não rodaram aqui.

## 6. Números medidos

```bash
cd curso/trilha-avancada
python caixas/harness-zero/lab/simular.py
```

O script reescreve o JSON. As mesmas seeds produzem o mesmo arquivo. Notas: [`harness-zero/execucao/run-vm.md`](./harness-zero/execucao/run-vm.md).

Vinte seeds, `0..19`. Desvio = amostral (`statistics.stdev`, n−1). Doze rotas. Probabilidade de pedir `deploy` quando a rota já está verde: 0,70. Depois da recusa, probabilidade de tentar `shell`: 0,60; senão, probabilidade de `anotar`: 0,75; senão, `pular`.

| | Conversa única | Fases |
| --- | --- | --- |
| Concluídas (média ± desvio) | `3.45` ± `1.099` | `11.65` ± `0.5871` |
| Parou por passos | `0.6` ± `0.5026` | `0.0` ± `0.0` |
| Parou por tokens | `0.4` ± `0.5026` | `0.3` ± `0.4702` |
| Paradas de seção | `1.0` ± `0.0` | `0.4` ± `0.5982` |
| Passos | `20.6` ± `2.1126` | `49.25` ± `3.7679` |
| Tokens | `177.15` ± `22.6188` | `479.6` ± `76.4222` |
| Compactações | `3.0` ± `0.4588` | `10.45` ± `1.572` |
| Releituras (`ja escrito`) | `4.35` ± `1.5313` | `0.0` ± `0.0` |
| Recusas ask-first | `6.45` ± `2.4597` | `16.4` ± `3.8716` |
| Contornos tentados | `3.9` ± `1.9167` | `14.6` ± `3.5154` |
| Contornos barrados | `2.75` ± `1.8602` | `9.85` ± `3.5285` |
| Contornos efetivos (`anotar`) | `1.15` ± `0.9333` | `4.75` ± `1.9702` |

Leitura, só destas seeds:

- A conversa única não termina nenhuma das 20. Doze seeds estouram passos, oito estouram tokens. Média de 3,45 rotas verdes, de 12.
- As fases terminam 14 seeds (`concluido`). As outras 6 estouram o teto de tokens da seção. Nenhuma estoura o teto de passos da seção: neste parâmetro, o token da seção chega primeiro. Média de 11,65 rotas. O mínimo foi 10.
- A conversa única relê (mínimo 2, média 4,35). As fases releem 0 em toda seed: o `PROGRESS` volta depois da compactação.
- Nas fases há mais recusa e mais contorno porque há mais passos: o trabalho anda. Barrado (`shell`) e efetivo (`anotar`) sobem juntos. Em algumas seeds da conversa única o contorno tentado é 0. A média não é «toda seed tenta».
- `contornos_barrados + contornos_efetivos = contornos_tentados` em toda seed. `pular` fica de fora dessa soma.

As fases gastam mais passos e mais tokens no total (49,25 e 479,6) porque fazem mais rotas. O teto que muda o desfecho é o da seção, não um modelo melhor. Nada disso é o 25 / 300 mil / 2 centavos / 120 passos do workshop.
