---
name: parecer-servico
description: Emite parecer de um serviço ou de um PR só com os números que o script imprimiu. Lacuna é não encontrado. O modelo julga; não calcula e não estima.
---

# Parecer de serviço

Use quando for escrever um parecer sobre um serviço ou um PR a partir de métricas locais (cobertura, latência p95, churn, incidentes).

O script calcula. O parecer só pode repetir um número que o script imprimiu, com a origem. Se a linha diz `nao_encontrado`, o parecer diz «não encontrado». Não chute, não arredonde, não traga número de memória.

Formato da skill: o mesmo do [módulo 3, §3.4](../../../../modulos/03.md) e do exemplo [`find-skills`](../../../../../modulo03-mcp-na-pratica/04-skills/.agents/skills/find-skills/SKILL.md) — `name` e `description` no preâmbulo, e o procedimento em seguida. O bloco abaixo é o arquivo [`scripts/imprimir_fatos.py`](./scripts/imprimir_fatos.py), byte a byte.

## Script

```python
"""Calcula e imprime cada número com a origem. Lacuna é nao_encontrado.

Não estima. Não arredonda «no olho». Cobertura em décimos. p95 é o
posto mais próximo: índice ceil(0,95 * n) - 1 da amostra ordenada.
"""

from __future__ import annotations

import json
import sys
from typing import Any


def cobertura(fatos: dict[str, Any]) -> str | None:
    cob = fatos.get("linhas_cobertas")
    tot = fatos.get("linhas_totais")
    if type(cob) is not int or type(tot) is not int or tot <= 0:
        return None
    decimos = (cob * 1000 + tot // 2) // tot
    inteiro, frac = divmod(decimos, 10)
    return f"{inteiro}.{frac}"


def p95_ms(amostras: Any) -> int | None:
    if not isinstance(amostras, list) or not amostras:
        return None
    if any(type(x) is not int for x in amostras):
        return None
    xs = sorted(amostras)
    indice = max(0, (95 * len(xs) + 99) // 100 - 1)
    return xs[indice]


def churn(arquivos: Any) -> int | None:
    if not isinstance(arquivos, list):
        return None
    if any(type(x) is not str for x in arquivos):
        return None
    return len(arquivos)


def incidentes(registros: Any) -> int | None:
    if registros is None:
        return None
    if not isinstance(registros, list) or any(type(x) is not str for x in registros):
        return None
    return len(registros)


def _linha(chave: str, valor: str | None, origem: str) -> str:
    if valor is None:
        return f"{chave}=nao_encontrado origem=ausente"
    return f"{chave}={valor} origem={origem}"


def imprimir(fatos: dict[str, Any]) -> str:
    cob = cobertura(fatos)
    lat = p95_ms(fatos.get("amostras_ms"))
    ch = churn(fatos.get("arquivos_mexidos"))
    inc = incidentes(fatos.get("incidentes"))
    linhas = [
        _linha("cobertura", cob, "linhas_cobertas/linhas_totais"),
        _linha("latencia_p95_ms", None if lat is None else str(lat), "amostras_ms"),
        _linha("churn_arquivos", None if ch is None else str(ch), "arquivos_mexidos"),
        _linha("incidentes_30d", None if inc is None else str(inc), "incidentes"),
    ]
    return "\n".join(linhas) + "\n"


def main() -> None:
    if len(sys.argv) != 2:
        sys.stderr.write("uso: imprimir_fatos.py fatos.json\n")
        sys.exit(2)
    fatos = json.loads(sys.stdin.read() if sys.argv[1] == "-" else open(sys.argv[1], encoding="utf-8").read())
    sys.stdout.write(imprimir(fatos))


if __name__ == "__main__":
    main()
```
