# Caixa — Pipeline da Hugging Face, por dentro

Leitura opcional, ~30–45 min. Sem CA. Não entra nas 78 h de A0–A12, nas +4 h do A13, nas +4 h do A14 nem nas 240 h. Índice: [../README.md](../README.md).

Autor: Leandro França de Mello. Lançamento: EXP Codes.

Ponte entre o [M01](../../conteudo/modulo-01/aula.md) (você usou modelo pronto no navegador e mexeu em temperature) e o [A1](../modulo-a1/README.md)/[A2](../modulo-a2/README.md) (tokens, logits, o bloco). Quem já fez A1 pode ler como revisão de 15 min.

## 0. Honestidade

O curso aberto **LLM Course**, da Hugging Face (<https://huggingface.co/learn/llm-course/chapter1/1>), entra só como endereço e como desenho pedagógico: começar pelo `pipeline()` e só depois abrir a caixa. Não copiamos texto, notebook nem exercício. O curso é Apache-2.0; mesmo assim, o texto e o lab desta caixa são originais desta trilha. Não há endosso. Registro em [../NOTICE.md](../NOTICE.md).

O que **nós** medimos está em [`pipeline-hf/execucao/medicao.json`](./pipeline-hf/execucao/medicao.json). É um lab determinístico, offline, só biblioteca padrão: um classificador de sentimento de brinquedo (léxico fixo, sem Transformer, sem download) com a mesma *forma* de um pipeline — tokenizar, truncar, codificar, logits, softmax, rótulo. A forma é a lição; os pesos, não.

Ficam `nao_calibrado`, e o JSON repete o rótulo:

- `llm_real` e `transformers_hf_real` — nenhum modelo da Hugging Face rodou aqui
- `tokenizer_bpe_real` — o tokenizer do lab é regex de palavra/pontuação, não BPE/WordPiece
- `acuracia_em_dado_real` — as frases são inventadas e o léxico foi escrito para elas
- `latencia_relogio` — relógio de parede não reproduz entre máquinas

## 1. O que o pipeline esconde

Na Hugging Face, o primeiro contato é uma linha:

```python
from transformers import pipeline
classificador = pipeline("sentiment-analysis")
classificador("this is good")
# [{'label': 'POSITIVE', 'score': 0.99...}]
```

Entra texto, sai rótulo e score. Entre um e outro aconteceram, nesta ordem:

1. **Tokenização** — texto vira tokens (minúsculas, subpalavras, pontuação).
2. **Truncamento** — se passar do comprimento máximo do modelo, o resto é descartado. Em silêncio.
3. **Codificação** — token vira id; o que o vocabulário não conhece vira `[UNK]` (ou é quebrado em subpalavras, no BPE real).
4. **O modelo** — ids viram logits, um número por rótulo. É aqui que mora o A2.
5. **Softmax** — logits viram probabilidades que somam 1. É o mesmo softmax do A1, com temperature.
6. **Mapa índice → rótulo** — o modelo devolve posição 0/1; quem diz que 1 é `POSITIVE` é a configuração do modelo, não o modelo.

Nenhum desses passos aparece na saída. O lab desta caixa reproduz os seis, em [`pipeline-hf/lab/modelo.py`](./pipeline-hf/lab/modelo.py): `pipeline()` é a caixa-preta, `manual()` é o mesmo caminho com cada passo exposto.

Primeira medição, 22 frases curtas inventadas (12 EN, 10 PT): pipeline e manual concordam em `1.0` dos rótulos. Tinha de ser assim — é o mesmo código. O ponto não é discordar; é que o manual **mostra** tokens, ids, `[UNK]`, truncados e logits, e o pipeline não mostra nada. A acurácia do brinquedo nas 22 é `0.8636`, e ela não significa nada fora daqui (`acuracia_em_dado_real` = `nao_calibrado`).

## 2. Truncamento: o erro que não avisa

Quatro frases longas em que o sentimento decisivo está depois do token 8, e o pipeline do lab trunca em `max_len=8` (o modelo real trunca no comprimento dele; o mecanismo é o mesmo):

| Caso | Tokens | Descartados | Pipeline | Manual sem truncar | Esperado |
| --- | ---: | ---: | --- | --- | --- |
| "the start was good and fast and easy but then it broke terrible worst" | 14 | 6 | POSITIVO | NEGATIVO | NEGATIVO |
| "it was slow and bad and broken at first but now excellent great best" | 14 | 6 | NEGATIVO | POSITIVO | POSITIVO |
| "good" ×8 + "terrible" ×3 | 11 | 3 | POSITIVO | POSITIVO | NEGATIVO |
| "bad" ×8 + "excellent" ×3 | 11 | 3 | NEGATIVO | NEGATIVO | POSITIVO |

O pipeline erra **4 de 4** — ele classificou só o começo da frase e devolveu o score com a mesma cara de sempre. Nenhum aviso, nenhum campo `truncado: true` na saída.

Abrir a caixa resolve **2 de 4**: sem truncar, os dois primeiros casos acertam. Os dois últimos continuam errando, porque aí o problema não é o pipeline — é o modelo de brinquedo somando repetição como se fosse evidência. Lição dupla: parte do erro mora na tubulação (e some quando você a inspeciona), parte mora nos pesos (e não some).

Em produção, a pergunta que esta caixa deixa é operacional: **qual é o `max_len` do seu modelo, e o que acontece com o texto que passa dele?** Se a resposta for "não sei", o pipeline está decidindo por você.

## 3. Padding e máscara: o lote não pode mudar a resposta

Para processar frases de tamanhos diferentes em lote, completa-se com `[PAD]` até o maior comprimento e entrega-se uma máscara de atenção dizendo onde é padding. No lab, 6 frases em lote com padding e máscara: diferença máxima na probabilidade de POSITIVO contra rodar uma a uma é `0.0`. É o comportamento exigido — se o seu lote muda a resposta da frase, a máscara está errada ou não está sendo passada. (No Transformer real a máscara entra na atenção do A2; aqui ela só zera a contribuição do `[PAD]`. A invariância cobrada é a mesma.)

## 4. Temperature: confiança não é decisão

O M01 mexeu em temperature como slider de geração. Aqui ela aparece no softmax de classificação, sobre as mesmas 22 frases:

| Temperature | Score médio do rótulo vencedor |
| ---: | ---: |
| 0.5 | `0.884` |
| 1.0 | `0.834` |
| 2.0 | `0.7442` |

O argmax não muda em nenhuma frase (`argmax_estavel: true`): temperature estica ou comprime a confiança sem trocar a decisão. Quem lê `score: 0.99` como "o modelo tem certeza" está lendo um número que um parâmetro de calibração move sem tocar nos pesos. Score alto é uma afirmação sobre a distribuição, não sobre o mundo — o A14 volta nisso com intervalo de confiança.

## 5. Vocabulário: o idioma que o modelo não viu

O léxico do brinquedo é majoritariamente inglês, de propósito — é a versão em miniatura de um modelo treinado sobretudo em EN sendo usado em PT:

| Idioma | Frases | Tokens | `[UNK]` | Taxa de `[UNK]` | Acurácia do pipeline |
| --- | ---: | ---: | ---: | ---: | ---: |
| EN | 12 | 34 | 2 | `0.0588` | `0.9167` |
| PT | 10 | 27 | 16 | `0.5926` | `0.8` |

Em português, 59% dos tokens caem em `[UNK]` e simplesmente não contribuem: "funciona perfeitamente" e "adorei o resultado" são frases positivas em que o modelo não enxerga palavra nenhuma. O pipeline devolve rótulo e score do mesmo jeito. No BPE real não há `[UNK]` tão cru — a palavra desconhecida é quebrada em subpalavras —, mas o custo aparece do mesmo jeito: mais tokens por palavra em PT do que em EN, que é a medição do A1. Tokenizer é decisão de treino, e ela cobra de quem escreve fora do idioma majoritário.

## 6. Números medidos

```bash
cd curso/trilha-avancada
python caixas/pipeline-hf/lab/simular.py
```

O script reescreve o JSON. As mesmas frases produzem o mesmo arquivo.

Exercício de saída (10 min, sem nota): pegue um pipeline real da Hugging Face no Colab, rode uma frase longa com a virada de sentimento no fim, e responda por escrito — qual o `max_len`, quantos tokens foram descartados, e o score mudou quando você encurtou a frase? Se você não consegue responder, você ainda está do lado de fora da caixa.

Nada disso calibra um modelo real da Hugging Face, um tokenizer BPE nem acurácia em dado de verdade. Trocar o brinquedo por `transformers` e esperar a mesma tabela seria outro experimento, e ele não está neste JSON.
