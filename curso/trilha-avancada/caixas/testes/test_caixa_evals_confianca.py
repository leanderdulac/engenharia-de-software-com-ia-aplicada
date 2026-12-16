"""Caixa de evals: erro confiante, juiz cego e calibração."""

from __future__ import annotations

import ast
import importlib.util
import json
import re
import sys
from pathlib import Path

CAIXAS = Path(__file__).resolve().parents[1]
TRILHA = CAIXAS.parent
CAIXA = CAIXAS / "evals-confianca.md"
RAIZ = CAIXAS / "evals-confianca"
LAB = RAIZ / "lab" / "simular.py"
JSON_MED = RAIZ / "execucao" / "medicao.json"
MD_LINK = re.compile(r"\[([^\]]*)\]\(([^)]+)\)")
PROIBIDOS = {"urllib", "requests", "httpx", "socket", "openai", "numpy", "sklearn", "torch", "transformers"}


def _carregar():
    spec = importlib.util.spec_from_file_location("evals_confianca_simular_teste", LAB)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["evals_confianca_simular_teste"] = mod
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
    assert fresco["n_itens"] == 25
    assert fresco["confianca_quando_erra"]["desvio_amostral"] == 0.0
    assert fresco["juiz_cego_aprova_erro"]["media"] == 1.0
    assert fresco["juiz_referencia_pega_erro"]["media"] == 1.0
    assert fresco["exemplo"]["0"]["ece"] == 0.3928
    assert fresco["exemplo"]["6"]["n_errado_confiante"] == 10
    assert fresco["exemplo"]["0"]["confianca_quando_erra"] > fresco["exemplo"]["0"]["confianca_quando_acerta"]
    texto = CAIXA.read_text(encoding="utf-8")
    for chave in (
        "n_errado_confiante",
        "acuracia_modelo",
        "confianca_quando_erra",
        "confianca_quando_acerta",
        "ece",
        "juiz_cego_aprova_erro",
        "juiz_cego_reprova_certo_inseguro",
        "juiz_referencia_pega_erro",
        "juiz_comprimento_acerta",
    ):
        assert _par(fresco[chave]) in texto, chave
    for rotulo in fresco["nao_calibrado"]:
        assert rotulo in texto
    assert "2306.05685" in texto
    assert "0.3928" in texto
    assert "0.5608" in texto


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
    assert "caixas/evals-confianca.md" in (TRILHA / "README.md").read_text(encoding="utf-8")
    assert "evals-confianca.md" in (CAIXAS / "README.md").read_text(encoding="utf-8")
    notice = (TRILHA / "NOTICE.md").read_text(encoding="utf-8")
    assert "evals-confianca.md" in notice
    assert "2306.05685" in notice
