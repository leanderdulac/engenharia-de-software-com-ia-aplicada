# Política da sandbox

O filho é um subprocesso com `python -I`. O prelude está em [`../lab/runner.py`](../lab/runner.py). A caixa explica o que foi medido: [runtime CodeAct](../../runtime-codeact.md).

Recusado, com erro no processo:

| Pedido | Resposta |
| --- | --- |
| `socket`, `subprocess`, `ctypes`, `multiprocessing`, `pty` | `ImportError: import proibido` |
| `urllib.request`, `http.client`, `http.server`, `ssl`, `asyncio` | `ImportError: import proibido` |
| `ftplib`, `smtplib`, `telnetlib`, `webbrowser`, `pickle`, `shelve`, `xmlrpc` | `ImportError: import proibido` |
| `open` / `os.open` fora da pasta de trabalho | `PermissionError: fora da sandbox` |
| escrita fora da pasta, `os.system`, `fork`, `exec` | `PermissionError` |
| loop que passa de `0.35` s | `SIGKILL` no grupo, bloqueio `tempo` |
| stdout acima de 4096 bytes | bloqueio `saida` |
| `RLIMIT_AS` de 134217728 bytes | `MemoryError` num `bytearray` de 200 MiB |

`urllib.parse` fica liberado: `pathlib` só usa o quote, e o quote não abre socket. A leitura da biblioteca padrão também fica liberada, senão o `import json` não carrega. O canário do experimento mora fora desses dois prefixos.

Este prelude divide o interpretador com o hospedeiro. Container endurecido, gVisor, Firecracker e o Code Interpreter do AgentCore são outro isolamento. Como medir lá sem medir agora: [`../execucao/run-vm.md`](../execucao/run-vm.md).
