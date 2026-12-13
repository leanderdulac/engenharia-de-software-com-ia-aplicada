"""Emissor determinístico. Não é um modelo de linguagem.

Cada família tem um programa correto. A planta estraga a primeira
emissão. A segunda emissão, se a avaliação devolveu uma classe
conhecida, é o programa limpo. Sem a classe, o rascunho se repete.
"""

from __future__ import annotations

CABECA = 'import json\ndados = json.load(open("dados.json", encoding="utf-8"))\n'
CAUDA = "print(json.dumps(saida, ensure_ascii=False))\n"
CLASSES = frozenset({"esquema", "excecao", "assercao", "invariante"})

QUEBRAR = """
def _quebrar(saida):
    if isinstance(saida.get("erros"), int):
        saida["erros"] = saida["erros"] + 1
        return saida
    if isinstance(saida.get("requisicoes"), int):
        saida["requisicoes"] = saida["requisicoes"] + 1
        return saida
    for chave, valor in list(saida.items()):
        if isinstance(valor, list):
            saida[chave] = list(valor) + ["fantasma"]
            return saida
    saida["fantasma"] = 1
    return saida
saida = _quebrar(saida)
"""


def _programa(corpo: str) -> str:
    return CABECA + corpo + "\n" + CAUDA


def _listar() -> str:
    return _programa('saida = {"servicos": [linha["servico"] for linha in dados["catalogo"]]}\n')


def _filtrar() -> str:
    return _programa(
        'saida = {"erros": sum(1 for ev in dados["eventos"] if ev["nivel"] == "erro")}\n'
    )


def _somar() -> str:
    return _programa(
        'saida = {"requisicoes": sum(linha["requisicoes"] for linha in dados["metricas"])}\n'
    )


def _varrer() -> str:
    return _programa(
        "saida = {\n"
        '    "criticos": [\n'
        '        {"servico": linha["servico"], "slo_p95_ms": linha["slo_p95_ms"]}\n'
        '        for linha in dados["catalogo"]\n'
        '        if linha["tier"] == "critico"\n'
        "    ]\n"
        "}\n"
    )


def _join() -> str:
    return _programa(
        """somas = {}
for ev in dados["eventos"]:
    item = somas.setdefault(ev["servico"], [0, 0])
    item[0] += ev["latencia_ms"]
    item[1] += 1
slo = {linha["servico"]: linha["slo_p95_ms"] for linha in dados["catalogo"]}
viola = []
for nome, par in somas.items():
    soma, n = par
    if n and soma > slo[nome] * n:
        viola.append(nome)
saida = {"servicos": sorted(viola)}
"""
    )


def _taxa() -> str:
    return _programa(
        """met = {linha["servico"]: linha for linha in dados["metricas"]}
linhas = []
for linha in sorted(dados["catalogo"], key=lambda item: item["servico"]):
    if linha["tier"] != "critico":
        continue
    req = met[linha["servico"]]["requisicoes"]
    taxa = (met[linha["servico"]]["erros"] * 10000) // req if req else 0
    if taxa > 200:
        linhas.append({"servico": linha["servico"], "taxa_bp": taxa})
saida = {"linhas": linhas}
"""
    )


def _quota() -> str:
    return _programa(
        """erros = {}
tmo = {}
for ev in dados["eventos"]:
    if ev["nivel"] != "erro":
        continue
    erros[ev["servico"]] = erros.get(ev["servico"], 0) + 1
    if str(ev["codigo"]).startswith("TMO"):
        tmo[ev["servico"]] = tmo.get(ev["servico"], 0) + 1
por = []
for linha in dados["catalogo"]:
    nome = linha["servico"]
    er = erros.get(nome, 0)
    tm = tmo.get(nome, 0)
    por.append(
        {
            "servico": nome,
            "erros": er,
            "tmo": tm,
            "quota_bp": (tm * 10000) // er if er else 0,
        }
    )
saida = {
    "por_servico": por,
    "total_erros": sum(erros.values()),
    "total_tmo": sum(tmo.values()),
}
"""
    )


FONTES = {
    "listar": _listar,
    "filtrar_erros": _filtrar,
    "somar_requisicoes": _somar,
    "varrer_criticos": _varrer,
    "join_slo": _join,
    "taxa_critica": _taxa,
    "quota_tmo": _quota,
}


def injetar(fonte: str, planta: str) -> str:
    if planta == "nenhum":
        return fonte
    if planta == "esquema":
        return fonte.replace(
            'dados = json.load(open("dados.json", encoding="utf-8"))\n',
            'dados = json.load(open("dados.json", encoding="utf-8"))\ndados = dados["logs"]\n',
            1,
        )
    if planta == "excecao":
        return fonte.replace(
            'dados = json.load(open("dados.json", encoding="utf-8"))\n',
            'dados = json.load(open("dados.json", encoding="utf-8"))\n'
            "_den = len(dados[\"catalogo\"]) - len(dados[\"catalogo\"])\n"
            "_ = 1 / _den\n",
            1,
        )
    if planta == "silenciosa":
        return fonte.replace(CAUDA, QUEBRAR + CAUDA, 1)
    if planta == "assercao":
        return fonte.replace(
            CAUDA,
            QUEBRAR + 'raise AssertionError("invariante partes")\n' + CAUDA,
            1,
        )
    raise KeyError(planta)


def emitir(familia: str, planta: str, tentativa: int, erro: str) -> str:
    base = FONTES[familia]()
    if tentativa == 0:
        return injetar(base, planta)
    if erro in CLASSES:
        return base
    return injetar(base, planta)
