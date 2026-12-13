# Orçamento

Dois tetos, os dois param limpo. Estourar não é «seguir e entregar pela metade».

| Teto | Valor |
| --- | ---: |
| passos do catálogo fixo | 6 |
| tentativas CodeAct (emissão + execução) | 2 |

Um passo do catálogo é uma chamada (`listar`, `ler`, `filtrar` ou `somar`). Um passo CodeAct é uma execução na sandbox. A varredura prevista gasta `1 + n_servicos` chamadas. Com `n_servicos = 4 + (seed % 4)`, o teto 6 corta a varredura quando a tabela tem 6 ou 7 serviços.

O teto é o mesmo espírito do [harness do zero](../../harness-do-zero.md) e do orçamento por seção do [módulo 4](../../../../modulos/04.md), unidade 5 de [aula.md](../../../../conteudo/modulo-04/aula.md). A caixa desta pasta está em [runtime CodeAct](../../runtime-codeact.md).
