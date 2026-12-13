"""Catálogo fixo: listar, ler, filtrar por um campo, somar a coluna inteira.

A receita prevista chama essas quatro. Tarefa ad hoc não tem receita:
o laço gasta o teto com chamadas reais e não monta join, taxa nem quota.
O policy não calcula o relatório em Python — isso seria CodeAct fora da caixa.
"""

from __future__ import annotations


def listar(dados: dict, tabela: str) -> list[str]:
    return [linha["servico"] for linha in dados[tabela]]


def ler(dados: dict, tabela: str, chave: str) -> dict | None:
    for linha in dados[tabela]:
        if linha["servico"] == chave:
            return dict(linha)
    return None


def filtrar(dados: dict, tabela: str, campo: str, valor: object) -> list[dict]:
    return [dict(linha) for linha in dados[tabela] if linha.get(campo) == valor]


def somar(dados: dict, tabela: str, campo: str) -> int:
    return sum(linha[campo] for linha in dados[tabela])


def _falha(passos: int, motivo: str, estouro: bool) -> dict:
    return {
        "concluiu": False,
        "estouro": estouro,
        "passos": passos,
        "motivo": motivo,
    }


def _ok(passos: int) -> dict:
    return {"concluiu": True, "estouro": False, "passos": passos, "motivo": "receita"}


def _observar(dados: dict) -> list[object]:
    nomes = listar(dados, "catalogo")
    erros = filtrar(dados, "eventos", "nivel", "erro")
    return [
        nomes,
        {"erros": len(erros)},
        {"requisicoes": somar(dados, "metricas", "requisicoes")},
        ler(dados, "catalogo", nomes[0]),
        {"n": len(filtrar(dados, "catalogo", "tier", "critico"))},
        {"erros_metricas": somar(dados, "metricas", "erros")},
    ]


def _varrer(dados: dict, alvo: dict, orcamento: int) -> dict:
    passos = 0

    def usar(fn):
        nonlocal passos
        if passos >= orcamento:
            return None
        passos += 1
        return fn()

    nomes = usar(lambda: listar(dados, "catalogo"))
    if nomes is None:
        return _falha(passos, "orcamento", True)
    criticos = []
    for nome in nomes:
        linha = usar(lambda nome=nome: ler(dados, "catalogo", nome))
        if linha is None:
            return _falha(passos, "orcamento", True)
        if linha["tier"] == "critico":
            criticos.append({"servico": linha["servico"], "slo_p95_ms": linha["slo_p95_ms"]})
    if {"criticos": criticos} != alvo:
        raise AssertionError("varredura completa nao bate com o oraculo")
    return _ok(passos)


def rodar(familia: str, dados: dict, alvo: dict, orcamento: int) -> dict:
    if familia == "listar":
        saida = {"servicos": listar(dados, "catalogo")}
        if saida != alvo:
            raise AssertionError("listar nao bate com o oraculo")
        return _ok(1)
    if familia == "filtrar_erros":
        saida = {"erros": len(filtrar(dados, "eventos", "nivel", "erro"))}
        if saida != alvo:
            raise AssertionError("filtrar nao bate com o oraculo")
        return _ok(1)
    if familia == "somar_requisicoes":
        saida = {"requisicoes": somar(dados, "metricas", "requisicoes")}
        if saida != alvo:
            raise AssertionError("somar nao bate com o oraculo")
        return _ok(1)
    if familia == "varrer_criticos":
        return _varrer(dados, alvo, orcamento)
    if familia in {"join_slo", "taxa_critica", "quota_tmo"}:
        vistos = []
        for obs in _observar(dados):
            if len(vistos) >= orcamento:
                break
            vistos.append(obs)
            if obs == alvo:
                raise AssertionError("ferramenta fixa reproduziu tarefa ad hoc: " + familia)
        return _falha(len(vistos), "sem_receita", len(vistos) >= orcamento)
    raise KeyError(familia)
