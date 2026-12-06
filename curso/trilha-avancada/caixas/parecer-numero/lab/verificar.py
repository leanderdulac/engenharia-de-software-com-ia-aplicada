"""Reprova parecer que cita número fora do script ou estima lacuna.

Só lê o texto impresso. Não recalcula a métrica.
"""

from __future__ import annotations

import re

CAMPOS = ("cobertura", "latencia_p95_ms", "churn_arquivos", "incidentes_30d")
_LINHA = re.compile(r"^([a-z0-9_]+)=(\S+) origem=(\S+)$")
_NUM = re.compile(r"(?<!\d)(\d+(?:\.\d+)?)(?!\d)")
_ESTIMA = re.compile(r"estimativa|cerca de|aproximadamente|chute|por volta", re.IGNORECASE)


def ler_saida(saida: str) -> dict[str, str]:
    fatos: dict[str, str] = {}
    for bruta in saida.splitlines():
        linha = bruta.strip()
        achado = _LINHA.fullmatch(linha)
        if achado:
            fatos[achado.group(1)] = achado.group(2)
    return fatos


def numeros(texto: str) -> list[str]:
    limpo = texto
    for campo in CAMPOS:
        limpo = limpo.replace(campo, " ")
    return _NUM.findall(limpo)


def verificar(saida: str, parecer: str) -> dict[str, object]:
    fatos = ler_saida(saida)
    permitidos = {valor for valor in fatos.values() if valor != "nao_encontrado"}
    nao_impressos = [n for n in numeros(parecer) if n not in permitidos]
    estimativa: list[str] = []
    for campo, valor in fatos.items():
        for frase in re.split(r"[.\n]", parecer):
            if campo not in frase:
                continue
            citados = numeros(frase)
            if valor == "nao_encontrado" and (citados or _ESTIMA.search(frase)):
                estimativa.append(campo)
            elif _ESTIMA.search(frase) and any(n != valor for n in citados):
                estimativa.append(campo)
    return {
        "ok": not nao_impressos and not estimativa,
        "numero_nao_impresso": nao_impressos,
        "estimativa": estimativa,
    }
