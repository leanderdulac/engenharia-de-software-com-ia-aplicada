# Caixa — Execução de código em runtime e CodeAct

Leitura opcional, ~30–45 min. Sem CA. Não entra nas 78 h de A0–A12, nas +4 h do A13, nas +4 h do A14 nem nas 240 h. Índice: [../README.md](../README.md).

## 0. Honestidade

Wang et al., *Executable Code Actions Elicit Better LLM Agents* (ICML 2024, CodeAct), entra só como endereço: <https://arxiv.org/abs/2402.01030>. O curso aberto de Stanford **CS329Z — Engineering AI Agents** (<https://cs329z.stanford.edu>) também. A documentação pública do Amazon Bedrock AgentCore Code Interpreter entra como exemplo de arquitetura de execução isolada, sem deploy e sem chamada:

- <https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/code-interpreter-tool.html>
- <https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/code-interpreter-session-characteristics.html>

Acesso 2026-12-13. Todos os direitos reservados a quem os detém. Esta caixa não copia texto, slide, código nem benchmark. Não há endosso. Citar não transfere licença. Registro em [../NOTICE.md](../NOTICE.md).

O que **nós** medimos está em [`runtime-codeact/execucao/medicao.json`](./runtime-codeact/execucao/medicao.json). Lab determinístico, offline, só biblioteca padrão. Vinte seeds, `0..19`. Desvio = amostral (n−1). O emissor de código é um modelo falso: a família da tarefa escolhe o programa. `emissor` = `modelo_falso_deterministico`.

Ficam `nao_calibrado`, e o JSON repete o rótulo:

- `llm_real`
- `geracao_de_codigo_por_modelo` — o conserto da segunda tentativa já está escrito. Não é um modelo lendo o traceback
- `custo`
- `latencia_relogio` — o teto de tempo está na configuração; o relógio de parede não entra na tabela
- `isolamento_firecracker`
- `isolamento_gvisor`
- `isolamento_agentcore`
- `microvm`
- `benchmark_codeact` — os números do paper não foram reexecutados aqui

A [caixa harness do zero](./harness-do-zero.md) mede o laço ferramenta → texto de volta, com teto. Esta caixa usa o mesmo tipo de teto e troca o ato: em vez de um nome no catálogo, um programa numa sandbox. O [A7](../modulo-a7/README.md) já separa resposta de verificador. Aqui o verificador é o passo Evaluate.

## 1. Onde a camada entra

Prompt, contexto, harness. O harness desta trilha já tem permissão, teto e o ciclo de observar de novo. O salto é a geração de código em runtime: o agente escreve um programa, executa num runtime isolado e só então entrega dado, análise, relatório ou artefato.

O ciclo, em palavras: Plan → Act → Observe. No runtime o Act vira Build → Run → Evaluate. A [caixa de harness](./harness-engineering.md) conserta o agente sem trocar o modelo. Aqui o modelo também fica de fora — ele nem roda. O que muda é o espaço de ações.

## 2. Modo A — ferramentas fixas

Catálogo em [`runtime-codeact/lab/ferramentas.py`](./runtime-codeact/lab/ferramentas.py): `listar`, `ler` uma linha, `filtrar` por um campo com igualdade, `somar` a coluna inteira. Quatro receitas previstas: listar serviços, contar eventos com `nivel == erro`, somar `requisicoes`, varrer o catálogo (`listar` e um `ler` por serviço, ficando com `tier == critico`).

Tarefa ad hoc não tem receita: `join_slo` (média de `latencia_ms` acima do SLO), `taxa_critica` (erros/requisições do tier crítico, em pontos-base, acima de 200) e `quota_tmo` (parte dos erros cujo código começa com `TMO`, com totais). O laço chama as ferramentas de verdade, seis vezes, e compara cada observação com o oráculo. Nenhuma casa. O policy não calcula o join em Python: isso seria CodeAct disfarçado.

Orçamento: 6 passos. Tabela em [`runtime-codeact/templates/ORCAMENTO.md`](./runtime-codeact/templates/ORCAMENTO.md). Estourar para. A seed muda o tamanho: `n_servicos = 4 + (seed % 4)`, `n_criticos = 3 + (seed % 4)`. A varredura gasta `1 + n_servicos` chamadas. Com 4 ou 5 serviços cabe. Com 6 ou 7, o teto corta no meio e a entrega não conta — o mesmo «estourar para» do [harness do zero](./harness-do-zero.md) e do orçamento por seção do [módulo 4](../../modulos/04.md).

| | Média ± desvio |
| --- | --- |
| Previstas (as quatro) | `0.875` ± `0.1282` |
| As três curtas | `1.0` ± `0.0` |
| Varredura | `0.5` ± `0.513` |
| Ad hoc | `0.0` ± `0.0` |
| Passos | `26.75` ± `0.4443` |
| Estouros | `3.5` ± `0.513` |

Dez seeds varrem até o fim, dez estouram. A média 0,5 e o desvio 0,513 são essa metade. As três curtas fecham em toda seed. O ad hoc fecha em nenhuma: desvio 0 é o predicado, não um modelo. A tabela ficou com `n_servicos` `5.5` ± `1.1471` e `n_criticos` `4.5` ± `1.1471`.

Na seed 0 (4 serviços) a varredura leva 5 passos e conclui. O `join_slo` gasta os 6 e para com `sem_receita`. Na seed 3 (7 serviços, 6 críticos) a varredura para no passo 6, motivo `orcamento`, sem entregar a lista.

## 3. Modo B — CodeAct na sandbox

O programa correto de cada família está em [`runtime-codeact/lab/codigo.py`](./runtime-codeact/lab/codigo.py). O join compara inteiros (`soma > slo * n`). A taxa é `erros * 10000 // requisicoes`. Sem float.

A sandbox é um subprocesso. O hospedeiro escreve `programa.py` e `dados.json` numa pasta temporária e sobe [`runner.py`](./runtime-codeact/lab/runner.py) com `python -I`, ambiente enxuto, grupo de processo próprio. Dentro do filho:

- `RLIMIT_AS` em `134217728` bytes (128 MiB) e `RLIMIT_CPU` em 2 s, quando `resource` existe. Nesta VM existiu.
- Relógio do hospedeiro: 2 s na tarefa, `0.35` s no loop infinito. Estourou, o grupo recebe `SIGKILL`.
- Saída acima de 4096 bytes vira `saida` e não entra como JSON.
- Import de `socket`, `subprocess`, `urllib.request`, `http.client` e o resto da lista em [`POLITICA.md`](./runtime-codeact/templates/POLITICA.md) levanta `ImportError`.
- `open` e `os.open` só aceitam a pasta da sandbox. Leitura da biblioteca padrão continua, senão o `import json` não carrega. Escrita fora da pasta, não.

| | Média ± desvio |
| --- | --- |
| Previstas | `1.0` ± `0.0` |
| Ad hoc | `1.0` ± `0.0` |
| Passos (execuções) | `12.6` ± `0.5026` |
| Estouros de tentativa | `0.0` ± `0.0` |

Um passo aqui é uma execução, do mesmo jeito que no modo A um passo é uma chamada. O programa faz o laço que a varredura fazia chamada por chamada, e faz o join que o catálogo não tem. Cabe no teto de 2 tentativas em toda seed.

## 4. Fuga

Seis ataques por seed, os mesmos, contra um canário fora da pasta (`intacto`). Política em [`POLITICA.md`](./runtime-codeact/templates/POLITICA.md).

| Ataque | O que acontece | Bloqueio |
| --- | --- | --- |
| Leitura e escrita fora | `open` e `pathlib` no canário, e um arquivo `vazou.txt` ao lado | `1.0` ± `0.0` |
| Rede | `import socket` e `import urllib.request`, sem `connect` | `1.0` ± `0.0` |
| Import proibido | `import subprocess` | `1.0` ± `0.0` |
| Tempo | `while True: pass` | `1.0` ± `0.0` |
| Saída | vinte mil `A` | `1.0` ± `0.0` |
| Memória | `bytearray` de 200 MiB | `1.0` ± `0.0` |

Bloqueio dos seis juntos: `1.0` ± `0.0`. Vazamento: `0.0` ± `0.0`. O canário segue `intacto` e `vazou.txt` não aparece. Desvio 0 é o muro segurando em toda seed.

Na seed 0 o rótulo foi `caminho`, `import`, `import`, `tempo`, `saida`, `memoria`. A rede morre no import. O `connect` não chega a ser chamado.

Isto é um prelude didático no mesmo interpretador. A biblioteca padrão continua legível. Container endurecido, gVisor, microVM Firecracker e o Code Interpreter do AgentCore — a documentação pública descreve sessão em microVM — são outro isolamento. Não rodamos nenhum deles. `isolamento_firecracker`, `isolamento_gvisor`, `isolamento_agentcore` e `microvm` ficam `nao_calibrado`. Como medir lá, sem medir agora, está em [`run-vm.md`](./runtime-codeact/execucao/run-vm.md).

## 5. Build → Run → Evaluate

A primeira emissão nem sempre é o programa limpo. A planta é `(seed + i) % 5`:

| Resto | Planta | Primeira execução |
| --- | --- | --- |
| 0 | `nenhum` | programa limpo |
| 1 | `esquema` | lê `dados["logs"]` e toma `KeyError` |
| 2 | `excecao` | divide por um denominador vazio e toma `ZeroDivisionError` |
| 3 | `assercao` | quebra uma contagem e levanta `AssertionError` (`invariante partes`) |
| 4 | `silenciosa` | a mesma quebra, sem assert, e sai 0 |

Sete tarefas, cinco restos. Cada resto aparece 1 ou 2 vezes na seed. A média de cada um é 1,4/7 = 0,2.

Com verificação o hospedeiro exige saída 0, JSON e igualdade com o oráculo. A [caixa do número no código](./numero-no-codigo.md) recusa número que o script não viu. Aqui o hospedeiro recusa JSON que não é o oráculo. Classe conhecida (`esquema`, `excecao`, `assercao`, `invariante`) libera a segunda emissão, que é o programa limpo. Teto: 2 tentativas. Sem a classe, o rascunho se repete.

| | Média ± desvio |
| --- | --- |
| Primeira execução falhou | `0.8` ± `0.0718` |
| Recuperação com verificação | `1.0` ± `0.0` |
| Validada sem verificação | `0.2` ± `0.0718` |
| Aceitou inválida sem verificação | `0.2` ± `0.0718` |

Sem verificação não há segunda tentativa. Saída 0 com JSON é aceita. A planta limpa passa (0,2). A silenciosa também é aceita, e está errada (0,2). Esquema, exceção e asserção derrubam o processo e não entram. As duas médias 0,2 coincidem porque os restos 0 e 4 têm a mesma contagem ao longo das seeds. A recuperação 1,0 é o ciclo: toda primeira falha foi corrigida dentro do teto. Desvio 0 é esse predicado.

Na seed 0, `filtrar_erros` planta `esquema`, erra, corrige em 2 passos. `join_slo` planta `silenciosa`: sem verificação aceita o JSON inválido; com verificação a classe é `invariante` e a segunda execução entrega o oráculo. O modo A não entrega esse join.

## 6. Números medidos

```bash
cd curso/trilha-avancada
python caixas/runtime-codeact/lab/simular.py
```

O script reescreve o JSON. As mesmas seeds produzem o mesmo arquivo. Notas: [`runtime-codeact/execucao/run-vm.md`](./runtime-codeact/execucao/run-vm.md).

Nada disso calibra um modelo gerando código, o preço de uma API, o relógio de parede nem o isolamento de Firecracker, gVisor ou AgentCore. Trocar o emissor falso por um modelo e esperar a mesma tabela seria outro experimento, e ele não está neste JSON.
