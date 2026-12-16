"""Verificador offline da folha de entrevista. Só biblioteca padrão.

A folha é um JSON:

    {"aluno": "...", "respostas": [
        {"id": "transformers", "tecnica": "...", "justificativa": "...", "quando_errada": "..."}
    ]}

Cada cenário precisa dos três campos. A técnica tem de ser o id do gabarito.
A justificativa e o contraexemplo têm de conter os trechos da rubrica
(substring, sem diferenciar maiúsculas). Não há rede e não há modelo.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from banco import CENARIOS, GABARITO, ids  # noqa: E402


def _norm(texto: str) -> str:
    return " ".join(texto.casefold().split())


def _contem(texto: str, trechos: list[str]) -> bool:
    base = _norm(texto)
    return all(_norm(trecho) in base for trecho in trechos)


def avaliar_folha(folha: dict) -> dict:
    if not isinstance(folha, dict) or not isinstance(folha.get("respostas"), list):
        raise ValueError("folha precisa de uma lista respostas")
    por_id = {}
    for item in folha["respostas"]:
        if not isinstance(item, dict) or "id" not in item:
            raise ValueError("cada resposta precisa de id")
        por_id[item["id"]] = item
    faltando = [cena_id for cena_id in ids() if cena_id not in por_id]
    extras = sorted(set(por_id) - set(ids()))
    itens = []
    for cena in CENARIOS:
        g = GABARITO[cena["id"]]
        item = por_id.get(cena["id"], {})
        tecnica = str(item.get("tecnica", "")).strip()
        just = str(item.get("justificativa", ""))
        contra = str(item.get("quando_errada", ""))
        tecnica_ok = tecnica == g["tecnica"]
        just_ok = tecnica_ok and _contem(just, g["stems_justificativa"])
        contra_ok = _contem(contra, g["stems_contra"])
        itens.append({
            "id": cena["id"],
            "tecnica_ok": tecnica_ok,
            "justificativa_ok": just_ok,
            "contra_ok": contra_ok,
            "completo": tecnica_ok and just_ok and contra_ok,
            "tecnica_entregue": tecnica,
        })
    n = len(CENARIOS)
    return {
        "aluno": folha.get("aluno", ""),
        "n": n,
        "faltando": faltando,
        "extras": extras,
        "tecnica_certa": sum(1 for item in itens if item["tecnica_ok"]),
        "justificativa_ok": sum(1 for item in itens if item["justificativa_ok"]),
        "contra_ok": sum(1 for item in itens if item["contra_ok"]),
        "completo": sum(1 for item in itens if item["completo"]),
        "aprovada": (
            not faltando
            and not extras
            and all(item["completo"] for item in itens)
        ),
        "itens": itens,
    }


def ler_folha(caminho: Path) -> dict:
    return json.loads(caminho.read_text(encoding="utf-8"))


def main() -> None:
    if len(sys.argv) != 2:
        print("uso: python caixas/entrevista/lab/verificar.py CAMINHO.json", file=sys.stderr)
        raise SystemExit(2)
    resultado = avaliar_folha(ler_folha(Path(sys.argv[1])))
    print(
        f"tecnica {resultado['tecnica_certa']}/{resultado['n']}  "
        f"justificativa {resultado['justificativa_ok']}/{resultado['n']}  "
        f"contra {resultado['contra_ok']}/{resultado['n']}  "
        f"completo {resultado['completo']}/{resultado['n']}  "
        f"aprovada {resultado['aprovada']}"
    )
    for item in resultado["itens"]:
        if not item["completo"]:
            print(
                f"  {item['id']}: tecnica={item['tecnica_ok']} "
                f"justificativa={item['justificativa_ok']} contra={item['contra_ok']}"
            )


if __name__ == "__main__":
    main()
