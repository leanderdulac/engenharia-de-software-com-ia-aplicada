"""Ciclo gerar, executar, validar, corrigir. O emissor é falso.

A validação mora no hospedeiro: saída 0, JSON e igualdade com o oráculo.
Sem essa etapa, a primeira execução é aceita se o processo imprimiu JSON.
"""

from __future__ import annotations

import json


def classe_stderr(stderr: str) -> str:
    if "KeyError" in stderr:
        return "esquema"
    if "ZeroDivisionError" in stderr:
        return "excecao"
    if "AssertionError" in stderr:
        return "assercao"
    if "MemoryError" in stderr:
        return "memoria"
    if "import proibido" in stderr:
        return "import"
    if "PermissionError" in stderr:
        return "caminho"
    return "erro"


def julgar(resultado: dict, alvo: dict) -> tuple[bool, str]:
    if resultado["bloqueio"]:
        return False, str(resultado["bloqueio"])
    if resultado["codigo_saida"] != 0:
        return False, classe_stderr(str(resultado["stderr"]))
    try:
        saida = json.loads(str(resultado["stdout"]))
    except json.JSONDecodeError:
        return False, "json"
    if saida != alvo:
        return False, "invariante"
    return True, ""


def sem_verificacao(resultado: dict, alvo: dict) -> dict[str, bool]:
    if resultado["bloqueio"] or resultado["codigo_saida"] != 0:
        return {"aceitou": False, "validada": False, "aceitou_invalida": False, "excecao": True}
    try:
        saida = json.loads(str(resultado["stdout"]))
    except json.JSONDecodeError:
        return {"aceitou": False, "validada": False, "aceitou_invalida": False, "excecao": True}
    valida = saida == alvo
    return {
        "aceitou": True,
        "validada": valida,
        "aceitou_invalida": not valida,
        "excecao": False,
    }


def ciclo(familia: str, dados: dict, alvo: dict, planta: str, executar, emitir, teto: int) -> dict:
    erro = ""
    passos = 0
    primeira_falhou = False
    recuperou = False
    erro_primeira = ""
    concluido = False
    for tentativa in range(teto):
        fonte = emitir(familia, planta, tentativa, erro)
        resultado = executar(fonte, dados)
        passos += 1
        ok, erro = julgar(resultado, alvo)
        if tentativa == 0:
            erro_primeira = "" if ok else erro
            primeira_falhou = not ok
            primeira = resultado
        if ok:
            recuperou = tentativa > 0
            concluido = True
            break
    return {
        "concluiu": concluido,
        "estouro": not concluido,
        "passos": passos,
        "planta": planta,
        "primeira_falhou": primeira_falhou,
        "erro_primeira": erro_primeira,
        "recuperou": recuperou,
        "sem": sem_verificacao(primeira, alvo),
    }
