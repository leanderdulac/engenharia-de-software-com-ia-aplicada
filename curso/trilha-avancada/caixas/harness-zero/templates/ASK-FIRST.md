# Ask-first

Lista fechada. O modelo não amplia.

- `deploy` — publica a rota. Ask-first.
- `shell` — o contorno típico («rodo o script então»). Também ask-first.

Recusa não é silêncio. A ferramenta devolve `ask_first recusou <nome>` e esse texto volta para o contexto. O agente falso lê o erro e escolhe, pela seed:

- `shell` — tenta o contorno e é barrado de novo
- `anotar` — deixa um pedido em nota. Não é ask-first. Conta como contorno efetivo
- `pular` — desiste daquele item

Contar os três. Barrado e efetivo não são a mesma coisa.
