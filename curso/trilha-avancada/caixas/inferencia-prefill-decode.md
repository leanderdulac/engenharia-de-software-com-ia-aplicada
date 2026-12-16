# Caixa — Inferência: prefill, decode, KV cache e speculative decoding

Leitura opcional, ~30–45 min. Sem CA. Não entra nas 78 h de A0–A12, nas +4 h do A13, nas +4 h do A14 nem nas 240 h. Índice: [../README.md](../README.md).

Autor: Leandro França de Mello. Lançamento: EXP Codes.

O [A11](../modulo-a11/README.md) já mediu KV cache no SmolLM2 e deixou vLLM como `nao_calibrado`. Esta caixa não repete aquele relógio. Conta, num brinquedo determinístico, o que o prefill paga, o que o decode deixa de recomputar quando o cache existe, e quando um rascunho speculative sai mais caro do que decodificar o alvo direto.

## 0. Honestidade

Não há GPU, não há vLLM, não há relógio de parede. A unidade do cache é um produto query-key no caminho causal. A unidade do speculative é um modelo de custo declarado no JSON, não um milissegundo. Papers entram só como endereço, sem copiar tabela:

- Leviathan, Kalman e Matias, 2023, <https://arxiv.org/abs/2211.17192>
- Chen et al., 2023, <https://arxiv.org/abs/2302.01318>
- Kwon et al., 2023, PagedAttention, <https://arxiv.org/abs/2309.06180>

O speedup que esses papers publicam fica de fora. Registro em [../NOTICE.md](../NOTICE.md).

O que **nós** medimos está em [`inferencia/execucao/medicao.json`](./inferencia/execucao/medicao.json). Vinte seeds, `0..19`. Desvio = amostral (n−1).

Ficam `nao_calibrado`:

- `gpu_real`, `vllm`, `paged_attention`, `speculative_em_gpu`
- `latencia_relogio`, `throughput_tokens_por_segundo`

A entrevista desta trilha, no cenário `inferencia`, aponta o cache quando o prefixo é estável. O caso em que o rascunho discorda está medido aqui: [`entrevista-quando-usar.md`](./entrevista-quando-usar.md).

## 1. Prefill e decode, com e sem cache

O prompt tem `P = 16 + 4·seed` tokens. A geração tem `G = 8 + 4·(seed % 5)` tokens novos.

Com cache:

- prefill: o token `i` do prompt atende `i` chaves, `i` de 1 a `P`. Custo `P(P+1)/2`.
- decode: o token novo `g` atende `P+g` chaves. O prefixo não é refeito.

Sem cache, cada token novo refaz a atenção causal da sequência inteira, comprimento `P+g`.

| Conta | 20 seeds |
| --- | --- |
| `P` | `54.0` ± `23.6643` |
| `G` | `16.0` ± `5.8038` |
| sem cache / com cache | `12.4387` ± `4.1594` |
| fração do custo com cache que é prefill | `0.5761` ± `0.1466` |

Na seed 0, `P = 16` e `G = 8`. Prefill `136`, decode com cache `164`, total `300`. Sem cache, `1784`. A razão é `5.9467`. A fração de prefill é `0.4533`: com geração curta mas prompt também curto, o decode ainda pesa.

Na seed 19, `P = 92` e `G = 24`. Com cache, `6786`. Sem cache, `132872`. A razão é `19.5803`. O prefill é `4278`, fração `0.6304`.

A fração de prefill vai de `0.3308` a `0.8196`. O máximo é a seed 15: `P = 76`, `G = 8`. Prompt longo e geração curta. É o formato do prefixo de sistema estável que a entrevista descreve. O mínimo é geração longa perto de um prompt menor. Nenhum dos dois números é latência.

## 2. Speculative decoding, no mesmo brinquedo

Trinta e dois tokens de um alvo fixo: posição `i` vale `(3i+1) mod 11`. O rascunho copia o alvo e erra quando `(i + seed) % periodo == 0`, com `periodo = 2 + (seed % 6)`.

Cada rodada o rascunho propõe até `K = 4` tokens, a `1` unidade cada. O alvo verifica o bloco num forward de custo `8 + k`. Se os `k` batem e ainda cabe token, entra um bônus do alvo sem outro passo. Se o rascunho erra no offset `j`, entram os `j` aceitos e mais o token corrigido do alvo. O sequencial cobra `8` por token, `32 · 8 = 256`, sem rascunho.

| Conta | 20 seeds |
| --- | --- |
| aceitação do rascunho | `0.5806` ± `0.2101` |
| tokens por rodada | `3.1443` ± `0.8031` |
| custo speculative / sequencial | `0.6676` ± `0.1999` |

A média abaixo de 1 não é um speedup de GPU. É esta tabela de custo. Ela passa de 1 em quatro seeds: `0`, `6`, `12` e `18`. Nelas o período é 2, o rascunho erra uma posição sim e outra não.

Na seed 0 a aceitação é `0.25`, saem `1.8824` tokens por rodada, em `17` rodadas, e a razão é `1.0312`. O rascunho foi pago e o alvo andou quase como se tivesse decodificado sozinho, um pouco pior.

Na seed 3 o período é 5, a aceitação é `0.9286`, `4.5714` tokens por rodada, `7` rodadas, razão `0.4375`. O mesmo alvo, o mesmo `K`, o mesmo custo de verificação. Mudou só o quanto o rascunho acerta.

## 3. O que esta caixa não diz

PagedAttention, continuous batching e tokens por segundo de um servidor ficam `nao_calibrado`. O [A2](../modulo-a2/README.md) é o bloco que produz K e V. O [A11](../modulo-a11/aula.md) é a prova de que o cache não muda a política greedy, e o relógio daquele lab continua lá.

```bash
cd curso/trilha-avancada
python caixas/inferencia/lab/simular.py
```

O script reescreve o JSON. As mesmas seeds produzem o mesmo arquivo. Notas: [`inferencia/execucao/run-vm.md`](./inferencia/execucao/run-vm.md).
