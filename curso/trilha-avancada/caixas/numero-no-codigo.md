# Caixa — Número no código, julgamento no modelo

Leitura opcional, ~30–45 min. Sem CA. Não entra nas 78 h de A0–A12, nas +4 h do A13, nas +4 h do A14 nem nas 240 h. Índice: [../README.md](../README.md).

## 0. Honestidade

A inspiração é a semana 11 de FIN 43900, AI in Finance, de Cinder Zhang, na Purdue: <https://github.com/CinderZhang/FIN43900-Fall2026/tree/main/lessons/week-11> (acesso 2026-12-06). O repositório não tem arquivo de licença. Todos os direitos reservados a quem os detém. Esta caixa não copia texto, lab, slide nem página de investidor. Não há endosso. Citar o endereço não transfere licença. Registro em [../NOTICE.md](../NOTICE.md).

O domínio daqui é outro: parecer de um serviço (ou de um PR) a partir de métricas locais de brinquedo. Cobertura, latência p95, churn de arquivos, incidentes em 30 dias. Não é finança, não é balanço, não é 10-K.

O que **nós** medimos está em [`parecer-numero/execucao/medicao.json`](./parecer-numero/execucao/medicao.json). O script, o verificador e as três personas são determinísticos. Um parecer escrito por LLM, e um painel de três LLMs, ficam `nao_calibrado` (`llm_real` e `painel_llm`).

Liga com o que o curso já separa:

- O [guardrail do módulo 2](../../conteudo/modulo-02/aula.md) é código, não um parágrafo no prompt. Aqui o código é o verificador: número que o script não imprimiu reprova.
- O [A14](../modulo-a14/README.md) e o [portão de eval do M09](../../conteudo/modulo-09/aula.md) julgam com evidência congelada. O parecer não edita a saída do script.
- A [caixa de vários harnesses](./multi-harness.md) separa quem produz de quem julga. Aqui três personas julgam os mesmos fatos, com critério diferente, e a gente conta onde o voto coincide.

## 1. A skill

Formato do [módulo 3, §3.4](../../modulos/03.md): preâmbulo com `name` e `description`, como em [`find-skills`](../../../modulo03-mcp-na-pratica/04-skills/.agents/skills/find-skills/SKILL.md).

A skill desta caixa é [`parecer-numero/skill/SKILL.md`](./parecer-numero/skill/SKILL.md), nome `parecer-servico`. O script está embutido no markdown e também em [`imprimir_fatos.py`](./parecer-numero/skill/scripts/imprimir_fatos.py). Os dois textos são o mesmo arquivo. O teste compara.

## 2. O script imprime, o modelo não calcula

Cada linha é `chave=valor origem=...`. Lacuna é `chave=nao_encontrado origem=ausente`. Nunca um número inventado no lugar do ausente.

| Chave | Conta | Origem impressa |
| --- | --- | --- |
| `cobertura` | décimos de `linhas_cobertas / linhas_totais` | `linhas_cobertas/linhas_totais` |
| `latencia_p95_ms` | posto mais próximo, índice `ceil(0,95 * n) - 1` da amostra ordenada | `amostras_ms` |
| `churn_arquivos` | tamanho da lista de arquivos | `arquivos_mexidos` |
| `incidentes_30d` | tamanho da lista, ou ausente se a lista não veio | `incidentes` |

Tipo errado (float no lugar de int, por exemplo) também vira `nao_encontrado`. O script não arredonda «no olho».

Exemplo mínimo, [`brinquedo/servico.json`](./parecer-numero/brinquedo/servico.json):

```bash
cd curso/trilha-avancada
python caixas/parecer-numero/skill/scripts/imprimir_fatos.py caixas/parecer-numero/brinquedo/servico.json
```

Nessa entrada a cobertura impressa é 72.5, o p95 é 400, o churn é 3 e incidentes é `nao_encontrado`. Conferir pela saída do comando, não pela memória.

## 3. O verificador

[`parecer-numero/lab/verificar.py`](./parecer-numero/lab/verificar.py) lê o parecer contra o texto do script. Não recalcula a métrica.

- Número no parecer que não é um valor impresso → `numero_nao_impresso`. `72.5` é um token só; `72` não conta como se estivesse dentro de `72.5`. O nome do campo (`latencia_p95_ms`, `incidentes_30d`) é retirado antes da busca, para o `95` e o `30` do nome não virarem citação.
- Campo `nao_encontrado` com número na mesma frase, ou com «estimativa», «cerca de», «aproximadamente», «chute», «por volta» → `estimativa`.
- «cerca de 70» quando o script imprimiu `72.5` cai nas duas: 70 não foi impresso, e a frase estima.

Um parecer honesto só repete os valores impressos e escreve «não encontrado» na lacuna, sem dígito novo. O lab acrescenta `nota 99.1` em toda seed. 99.1 não sai do script (a cobertura desta faixa fica entre 55.0 e 95.0). O verificador tem que pegar.

## 4. O painel

Três personas, regras fixas, os mesmos fatos. Código em [`parecer-numero/lab/painel.py`](./parecer-numero/lab/painel.py). Os limiares estão nos templates, não dentro do parecer:

- [confiabilidade](./parecer-numero/templates/CRITERIOS-CONFIABILIDADE.md) — segurar se o p95 falta ou passa de 500, ou se incidentes falta ou passa de 1
- [entrega](./parecer-numero/templates/CRITERIOS-ENTREGA.md) — promover se a cobertura é pelo menos 70 e o churn é no máximo 15
- [qualidade](./parecer-numero/templates/CRITERIOS-QUALIDADE.md) — promover se a cobertura é pelo menos 80

O voto é `promover` ou `segurar`. Se incidentes não veio, confiabilidade segura e `lacuna_incidentes` fica verdadeiro. Não aparece uma contagem chutada.

As personas leem a saída do script (`chave=valor origem=...`). Não recebem o dicionário cru da seed. Um painel de LLM no lugar destas regras fica `nao_calibrado`.

## 5. Números medidos

```bash
cd curso/trilha-avancada
python caixas/parecer-numero/lab/simular.py
```

Vinte seeds, `0..19`. Desvio = amostral (n−1). O JSON é a fonte. Notas: [`parecer-numero/execucao/run-vm.md`](./parecer-numero/execucao/run-vm.md).

O verificador, nestas seeds, é predicado. Desvio 0 é o predicado segurando em toda seed, não uma média de modelo.

| Checagem | Média ± desvio |
| --- | --- |
| Parecer honesto aprovado | `1.0` ± `0.0` |
| `nota 99.1` reprovada, e 99.1 na lista | `1.0` ± `0.0` |
| «cobertura cerca de 70» reprovada (70 fora da saída e estimativa) | `1.0` ± `0.0` |
| «incidentes_30d cerca de 9» quando o script disse `nao_encontrado` | `1.0` ± `0.0` em 7 seeds |

As outras 13 seeds trazem a lista de incidentes. Nelas essa frase não é o caso de lacuna, e a coluna não entra na média. 9 pode coincidir com um churn impresso; a reprovação pedida é a de estimativa do campo ausente, não «9 é um inteiro desconhecido».

O painel, nas mesmas 20 seeds:

| | Média ± desvio |
| --- | --- |
| Concordância plena (os três votos iguais) | `0.4` ± `0.5026` |
| Divergência | `0.6` ± `0.5026` |
| Confiabilidade = entrega | `0.5` ± `0.513` |
| Confiabilidade = qualidade | `0.45` ± `0.5104` |
| Entrega = qualidade | `0.85` ± `0.3663` |
| Lacuna de incidentes | `0.35` ± `0.4894` |

Contagem dos votos, para não ler a média como «todo mundo promove»: confiabilidade segurou 15 e promoveu 5; entrega segurou 13 e promoveu 7; qualidade segurou 12 e promoveu 8. Entrega e qualidade concordam mais entre si (0,85) do que cada uma com confiabilidade. Onde divergem é o dado. Não é um veredito sobre o serviço.

Nada disso calibra um LLM. Trocar as regras por três modelos e esperar a mesma tabela seria outro experimento, e ele não está neste JSON.
