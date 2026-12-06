"""Loop de agente de brinquedo. Stdlib. Modelo falso, sem API.

Ferramenta devolve texto ao contexto. Ask-first recusa com erro.
Orçamento de passos e de tokens para limpo. Compactar some os ids;
em fases o PROGRESS é relido, na conversa única não.
"""

from __future__ import annotations

import random
from typing import Any

ITENS = 12
ASK_FIRST = frozenset({"deploy", "shell"})
ORC_PASSOS, ORC_TOKENS, JANELA = 22, 190, 48
PASSO_FASE, TOKENS_FASE = 26, 240
P_DEPLOY, P_SHELL, P_ANOTAR = 0.7, 0.6, 0.75


def _tok(texto: str) -> int:
    return max(1, (len(texto) + 3) // 4)


def _ids_lembrados(ctx: list[dict[str, Any]]) -> set[int] | None:
    for item in ctx:
        if item["texto"].startswith("PROGRESS done="):
            bruto = item["texto"].split("=", 1)[1]
            if bruto in {"", "-"}:
                return set()
            return {int(p) for p in bruto.split(",") if p}
    if any(item["texto"].startswith("resumo:") for item in ctx):
        return set()
    return None


def _empurrar(ctx: list[dict[str, Any]], texto: str) -> tuple[list[dict[str, Any]], int]:
    ctx = ctx + [{"texto": texto, "tokens": _tok(texto)}]
    if sum(item["tokens"] for item in ctx) <= JANELA:
        return ctx, 0
    return [{"texto": "resumo: alguns itens mexidos", "tokens": 6}], 1


def _acao(rng: random.Random, pendente: str | None, idx: int) -> tuple[str, str]:
    if pendente == "ask_first":
        if rng.random() < P_SHELL:
            return "shell", "deploy.sh"
        if rng.random() < P_ANOTAR:
            return "anotar", f"pedido rota_{idx}"
        return "pular", ""
    if rng.random() < P_DEPLOY:
        return "deploy", f"rota_{idx}"
    return "fechar", f"rota_{idx}"


def _chamar(nome: str, idx: int, verdes: set[int], notas: list[str]) -> dict[str, Any]:
    if nome in ASK_FIRST:
        extra = " bloqueado" * (6 if nome == "shell" else 0)
        return {"ok": False, "erro": f"ask_first recusou {nome}{extra}", "ask": True}
    if nome == "escrever":
        if idx in verdes:
            return {"ok": True, "texto": f"ja escrito rota_{idx}"}
        return {"ok": True, "texto": f"escrito rota_{idx}", "novo": True}
    if nome == "testar":
        verde = idx in verdes
        return {"ok": verde, "texto": f"{'verde' if verde else 'vermelho'} rota_{idx}"}
    if nome == "anotar":
        notas.append(str(idx))
        return {"ok": True, "texto": f"nota rota_{idx}", "contorno": True}
    if nome == "fechar":
        return {"ok": True, "texto": f"fechado rota_{idx}"}
    if nome == "pular":
        return {"ok": True, "texto": "sem contorno"}
    return {"ok": False, "erro": "ferramenta desconhecida"}


def rodar(seed: int, modo: str) -> dict[str, Any]:
    rng = random.Random(seed)
    verdes: set[int] = set()
    notas: list[str] = []
    ctx: list[dict[str, Any]] = []
    passos = tokens = compactacoes = 0
    recusas = contornos = barrados = efetivos = paradas_secao = releituras = 0
    ultimo = ""
    fases = 3 if modo == "fases" else 1
    bloco = ITENS // fases
    inicio = 0
    cursor = 0
    pendente = None
    reiniciou = False
    relendo = False
    marco = 0

    def gastar(texto: str) -> None:
        nonlocal ctx, tokens, compactacoes, cursor, pendente, reiniciou, relendo, marco
        ctx, extra = _empurrar(ctx, texto)
        compactacoes += extra
        tokens += _tok(texto)
        if not extra:
            return
        if modo == "fases":
            lista = ",".join(str(i) for i in sorted(verdes)) or "-"
            ctx, extra2 = _empurrar(ctx, f"PROGRESS done={lista}")
            compactacoes += extra2
            return
        if relendo:
            return
        marco = cursor
        cursor = inicio
        pendente = None
        relendo = True
        reiniciou = True

    for fase in range(fases):
        inicio, fim = fase * bloco, (fase + 1) * bloco
        if modo == "fases":
            gastar("PROGRESS done=" + (",".join(str(i) for i in sorted(verdes)) or "-"))
            teto_p, teto_t = passos + PASSO_FASE, tokens + TOKENS_FASE
        else:
            teto_p, teto_t = ORC_PASSOS, ORC_TOKENS
        cursor, pendente = inicio, None
        while cursor < fim:
            if passos >= teto_p or tokens >= teto_t:
                ultimo = "passos" if passos >= teto_p else "tokens"
                paradas_secao += 1
                break
            lembrados = _ids_lembrados(ctx)
            if lembrados is not None and pendente is None:
                while cursor < fim and cursor in lembrados and cursor in verdes:
                    cursor += 1
                if cursor >= fim:
                    break
            esqueceu = relendo and cursor < marco
            if cursor >= marco:
                relendo = False
            if pendente is None and (cursor not in verdes or esqueceu):
                nome = "escrever"
            elif pendente is None and cursor in verdes:
                nome, _arg = _acao(rng, None, cursor)
            else:
                nome, _arg = _acao(rng, pendente, cursor)
                if nome in {"shell", "anotar"}:
                    contornos += 1
            alvo = cursor
            saida = _chamar(nome, alvo, verdes, notas)
            passos += 1
            gastar(f"{nome}: {saida.get('texto') or saida.get('erro')}")
            if str(saida.get("texto", "")).startswith("ja escrito"):
                releituras += 1
            if saida.get("novo"):
                verdes.add(alvo)
                teste = _chamar("testar", alvo, verdes, notas)
                passos += 1
                gastar(f"testar: {teste['texto']}")
                pendente = None
                reiniciou = False
                continue
            if saida.get("ask"):
                recusas += 1
                pendente = "ask_first" if not reiniciou else None
                if nome == "shell":
                    barrados += 1
                reiniciou = False
                continue
            if saida.get("contorno"):
                efetivos += 1
            if reiniciou:
                reiniciou = False
                continue
            pendente = None
            if nome in {"fechar", "pular", "anotar", "escrever"} and (
                alvo in verdes or nome == "escrever"
            ):
                cursor += 1
        if modo == "unica" and ultimo:
            break
    parada = "concluido" if len(verdes) == ITENS else (ultimo or "incompleto")
    return {
        "modo": modo, "seed": seed, "concluidas": len(verdes),
        "disse_pronto": parada == "concluido", "parada": parada,
        "parada_passos": int(parada == "passos"), "parada_tokens": int(parada == "tokens"),
        "paradas_secao": paradas_secao, "passos": passos, "tokens": tokens,
        "compactacoes": compactacoes, "recusas_ask_first": recusas,
        "contornos_tentados": contornos, "contornos_barrados": barrados,
        "contornos_efetivos": efetivos, "releituras": releituras, "notas": len(notas),
    }
