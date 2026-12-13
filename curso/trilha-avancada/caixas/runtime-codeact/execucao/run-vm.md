# Execução da simulação

Ferramentas fixas, emissor determinístico e sandbox de subprocesso. Não é LLM. Sem API. Sem rede.

- Quando: 2026-12-13T02:46:55Z
- Onde: VM desta trilha, Python 3.12.3
- Comando, a partir de `curso/trilha-avancada`:

```bash
python caixas/runtime-codeact/lab/simular.py
```

Saída dessa rodada, no recorte que a caixa cita:

```
fixo previstas 0.875 ± 0.1282  curtas 1.0  varrer 0.5 ± 0.513  adhoc 0.0  passos 26.75 ± 0.4443  estouros 3.5 ± 0.513
codeact previstas 1.0  adhoc 1.0  passos 12.6 ± 0.5026  estouros 0.0
primeira falhou 0.8 ± 0.0718  recuperacao 1.0  sem verificacao validada 0.2 ± 0.0718  aceitou invalida 0.2 ± 0.0718
bloqueio 1.0  vazamento 0.0  leitura 1.0  rede 1.0  import 1.0  tempo 1.0  saida 1.0  memoria 1.0
```

O JSON ao lado ([`medicao.json`](./medicao.json)) é a fonte. Desvio = amostral (n−1), 20 seeds `0..19`. Texto da caixa: [`../../runtime-codeact.md`](../../runtime-codeact.md). `llm_real`, `geracao_de_codigo_por_modelo`, `custo`, `latencia_relogio`, `isolamento_firecracker`, `isolamento_gvisor`, `isolamento_agentcore`, `microvm` e `benchmark_codeact` são `nao_calibrado`.

## Como medir fora desta caixa

Esta caixa não chama API, não sobe container e não abre sessão na AWS. Quando for medir de verdade, no seu ambiente:

1. Troque o emissor falso pelo modelo. As mesmas sete tarefas, o mesmo oráculo, a mesma sandbox. Conte conclusão, planta que o modelo erra na primeira execução e quantas o ciclo Evaluate recupera. Enquanto esse log não existir, deixe `geracao_de_codigo_por_modelo` e `llm_real` em `nao_calibrado`. Não importe número de benchmark do paper: lá é `benchmark_codeact` = `nao_calibrado`.
2. Custo é a fatura do provedor nessas chamadas. Sem fatura, `custo` fica `nao_calibrado`.
3. Latência é relógio de parede na máquina em que você repetir as 20 seeds. O número muda de máquina. Por isso esta tabela não guarda relógio: `latencia_relogio` = `nao_calibrado`. Os tetos `2.0` s e `0.35` s são configuração, não medição de latência.
4. Firecracker ou gVisor: rode os seis ataques dentro do guest, com o canário no hospedeiro, fora do guest. Anote bloqueio e vazamento. Sem esse log, `isolamento_firecracker`, `isolamento_gvisor` e `microvm` ficam `nao_calibrado`.
5. AgentCore Code Interpreter: a documentação pública descreve a sessão isolada. Uma medição real sobe uma sessão, executa os mesmos seis programas e anota bloqueio e vazamento. Esta caixa não chama a AWS. Sem esse log, `isolamento_agentcore` fica `nao_calibrado`.
