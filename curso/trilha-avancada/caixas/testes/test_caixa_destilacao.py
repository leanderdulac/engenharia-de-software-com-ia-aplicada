"""Caixa de destilação e RLHF de brinquedo."""

from __future__ import annotations

import ast
import importlib.util
import json
import re
import sys
from pathlib import Path

CAIXAS = Path(__file__).resolve().parents[1]
TRILHA = CAIXAS.parent
CAIXA = CAIXAS / "destilacao-rlhf.md"
RAIZ = CAIXAS / "destilacao"
LAB = RAIZ / "lab" / "simular.py"
JSON_MED = RAIZ / "execucao" / "medicao.json"
MD_LINK = re.compile(r"\[([^\]]*)\]\(([^)]+)\)")
PROIBIDOS = {"urllib", "requests", "httpx", "socket", "openai", "numpy", "sklearn", "torch", "transformers"}


def _carregar():
    spec = importlib.util.spec_from_file_location("destilacao_simular_teste", LAB)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["destilacao_simular_teste"] = mod
    spec.loader.exec_module(mod)
    return mod


def _par(bloco: dict) -> str:
    return f"`{bloco['media']}` ± `{bloco['desvio_amostral']}`"


def _relativos(texto: str, origem: Path) -> list[Path]:
    out = []
    for _, alvo in MD_LINK.findall(texto):
        url = alvo.strip().split()[0]
        if url.startswith(("http://", "https://", "mailto:")):
            continue
        url = url.split("#", 1)[0]
        if not url:
            continue
        out.append((origem.parent / url).resolve())
    return out


def test_json_e_texto():
    mod = _carregar()
    fresco = mod.medir()
    assert fresco == mod.medir()
    assert fresco == json.loads(JSON_MED.read_text(encoding="utf-8"))
    assert fresco["n_seeds"] == 20
    assert fresco["dpo"] == "nao_reimplementado"
    assert fresco["temperatura_mole"] == 4.0
    assert fresco["acordo_duro"]["media"] == 0.5
    assert fresco["acordo_duro"]["desvio_amostral"] == 0.0
    assert fresco["proxy_argmax_longa_errada"]["media"] == 1.0
    assert fresco["verdadeiro_argmax_curta_certa"]["media"] == 1.0
    assert fresco["sem_kl_argmax_curta_certa"]["media"] == 1.0
    assert fresco["kl_mole_menos_duro"]["min"] < 0
    texto = CAIXA.read_text(encoding="utf-8")
    for chave in (
        "kl_inicio",
        "kl_duro",
        "kl_mole",
        "kl_mole_menos_duro",
        "acordo_duro",
        "proxy_prob_longa_errada",
        "verdadeiro_prob_curta_certa",
        "sem_kl_prob_curta_certa",
        "sem_kl_argmax_curta_certa",
        "proxy_argmax_longa_errada",
    ):
        assert _par(fresco[chave]) in texto, chave
    for rotulo in fresco["nao_calibrado"]:
        assert rotulo in texto
    assert "nao_reimplementado" in texto
    assert "1503.02531" in texto
    assert "2203.02155" in texto
    assert "DPO" in texto


def test_links_indices_notice_e_stdlib():
    arvore = ast.parse(LAB.read_text(encoding="utf-8"))
    for no in ast.walk(arvore):
        if isinstance(no, ast.Import):
            nomes = [alias.name.split(".")[0] for alias in no.names]
        elif isinstance(no, ast.ImportFrom) and no.module:
            nomes = [no.module.split(".")[0]]
        else:
            continue
        assert not (set(nomes) & PROIBIDOS)
    faltando = []
    for origem in (CAIXA, RAIZ / "execucao" / "run-vm.md"):
        faltando.extend(str(p) for p in _relativos(origem.read_text(encoding="utf-8"), origem) if not p.exists())
    assert faltando == []
    tril = (TRILHA / "README.md").read_text(encoding="utf-8")
    assert "caixas/destilacao-rlhf.md" in tril
    assert "destilacao-rlhf.md" in (CAIXAS / "README.md").read_text(encoding="utf-8")
    notice = (TRILHA / "NOTICE.md").read_text(encoding="utf-8")
    assert "destilacao-rlhf.md" in notice
    assert "1503.02531" in notice
