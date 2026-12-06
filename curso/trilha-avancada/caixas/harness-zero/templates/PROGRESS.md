# PROGRESS

Fora da janela. A compactação troca o contexto por `resumo: alguns itens mexidos` e os ids somem.

Na conversa única ninguém regrava esta lista. O cursor volta ao início da conversa e reescreve rota que já estava verde (`ja escrito`). Isso conta como releitura.

Em fases, cada compactação reescreve a linha:

```text
PROGRESS done=0,1,2
```

O loop só pula um id se ele está nesta linha **e** no conjunto verde. Recusa ask-first não viaja para o próximo id.
