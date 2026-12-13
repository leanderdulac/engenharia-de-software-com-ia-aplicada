"""Tabelas sintéticas e o oráculo das tarefas. Stdlib. Sem rede.

A seed muda o tamanho da tabela e o resto da planta de erro. O miolo
(nomes, SLO, latência) é função da seed, não de relógio nem de rede.
"""

from __future__ import annotations

BASE = ("pagamentos", "sessao", "fila", "catalogo")
EXTRAS = ("estoque", "observabilidade", "reconciliacao", "notificacao")
PREVISTAS = ("listar", "filtrar_erros", "somar_requisicoes", "varrer_criticos")
ADHOC = ("join_slo", "taxa_critica", "quota_tmo")
PLANTAS = ("nenhum", "esquema", "excecao", "assercao", "silenciosa")
ORCAMENTO_PASSOS = 6
TETO_TENTATIVAS = 2
LIMIAR_TAXA_BP = 200


def montar(seed: int) -> dict:
    n_extra = seed % 4
    servicos = list(BASE + EXTRAS[:n_extra])
    n_criticos = 3 + (seed % 4)
    catalogo = []
    metricas = []
    eventos = []
    for i, nome in enumerate(servicos):
        slo = (20 + 2 * i) if i % 2 == 0 else (50 + 20 * i)
        catalogo.append(
            {
                "servico": nome,
                "dono": "time-" + nome,
                "tier": "critico" if i < n_criticos else "padrao",
                "slo_p95_ms": slo,
            }
        )
        metricas.append(
            {
                "servico": nome,
                "requisicoes": 40 + 5 * i,
                "erros": (i + seed) % 5,
                "p95_ms": slo,
            }
        )
        for k in range(3):
            if k == 0 and i % 2 == 0:
                codigo = "TMO-1"
            elif k == 0:
                codigo = "ERR-9"
            else:
                codigo = "OK-1"
            eventos.append(
                {
                    "servico": nome,
                    "nivel": "erro" if k == 0 else "info",
                    "codigo": codigo,
                    "latencia_ms": 40 + 8 * i + 3 * k,
                }
            )
    return {
        "catalogo": catalogo,
        "metricas": metricas,
        "eventos": eventos,
        "n_servicos": len(servicos),
        "n_criticos": n_criticos,
    }


def tarefas(seed: int) -> list[dict]:
    familias = [(nome, "prevista") for nome in PREVISTAS] + [(nome, "adhoc") for nome in ADHOC]
    saida = []
    for indice, (familia, grupo) in enumerate(familias):
        saida.append(
            {
                "id": familia,
                "familia": familia,
                "grupo": grupo,
                "planta": PLANTAS[(seed + indice) % len(PLANTAS)],
            }
        )
    return saida


def oraculo(familia: str, dados: dict) -> dict:
    if familia == "listar":
        return {"servicos": [linha["servico"] for linha in dados["catalogo"]]}
    if familia == "filtrar_erros":
        return {"erros": sum(1 for ev in dados["eventos"] if ev["nivel"] == "erro")}
    if familia == "somar_requisicoes":
        return {"requisicoes": sum(linha["requisicoes"] for linha in dados["metricas"])}
    if familia == "varrer_criticos":
        return {
            "criticos": [
                {"servico": linha["servico"], "slo_p95_ms": linha["slo_p95_ms"]}
                for linha in dados["catalogo"]
                if linha["tier"] == "critico"
            ]
        }
    if familia == "join_slo":
        somas: dict[str, list[int]] = {}
        for ev in dados["eventos"]:
            item = somas.setdefault(ev["servico"], [0, 0])
            item[0] += ev["latencia_ms"]
            item[1] += 1
        slo = {linha["servico"]: linha["slo_p95_ms"] for linha in dados["catalogo"]}
        viola = [
            nome
            for nome, (soma, n) in somas.items()
            if n and soma > slo[nome] * n
        ]
        return {"servicos": sorted(viola)}
    if familia == "taxa_critica":
        met = {linha["servico"]: linha for linha in dados["metricas"]}
        linhas = []
        for linha in sorted(dados["catalogo"], key=lambda item: item["servico"]):
            if linha["tier"] != "critico":
                continue
            req = met[linha["servico"]]["requisicoes"]
            taxa = (met[linha["servico"]]["erros"] * 10000) // req if req else 0
            if taxa > LIMIAR_TAXA_BP:
                linhas.append({"servico": linha["servico"], "taxa_bp": taxa})
        return {"linhas": linhas}
    if familia == "quota_tmo":
        erros: dict[str, int] = {}
        tmo: dict[str, int] = {}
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
        return {"por_servico": por, "total_erros": sum(erros.values()), "total_tmo": sum(tmo.values())}
    raise KeyError(familia)
