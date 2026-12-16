"""Caixa de inferência: contagem de prefill, cache e speculative."""

from __future__ import annotations

import ast
import importlib.util
import json
import re
import sys
from pathlib import Path

CAIXAS = Path(__file__).resolve().parents[1]
TRILHA = CAIXAS.parent
CAIXA = CAIXAS / "inferencia-prefill-decode.md"
RAIZ = CAIXAS / "inferencia"
LAB = RAIZ / "lab" / "simular.py"
JSON_MED = RAIZ / "execucao" / "medicao.json"
README_CAIXAS = CAIXAS / "README.md"
README_TRILHA = TRILHA / "README.md"
NOTICE = TRILHA / "NOTICE.md"
MD_LINK = re.compile(r"\[([^\]]*)\]\(([^)]+)\)")
PROIBIDOS = {"urllib", "requests", "httpx", "socket", "openai", "numpy", "sklearn", "torch", "transformers"}


def _carregar():
    spec = importlib.util.spec_from_file_location("inferencia_simular_teste", LAB)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["inferencia_simular_teste"] = mod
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


def test_json_e_invariantes():
    mod = _carregar()
    fresco = mod.medir()
    assert fresco == mod.medir()
    assert fresco == json.loads(JSON_MED.read_text(encoding="utf-8"))
    assert fresco["n_seeds"] == 20
    assert fresco["k_draft"] == 4
    assert fresco["custo_alvo_sequencial"] == 8
    assert fresco["speculativo_mais_caro_que_sequencial"] == [0, 6, 12, 18]
    for linha in fresco["por_seed"]:
        assert linha["custo_sem_cache"] > linha["custo_com_cache"]
        assert 0 < linha["fracao_prefill_com_cache"] < 1
    assert fresco["exemplo"]["0"]["razao_speculativo_sobre_sequencial"] == 1.0312
    assert fresco["exemplo"]["0"]["custo_prefill"] == 136
    assert fresco["exemplo"]["3"]["razao_speculativo_sobre_sequencial"] == 0.4375
    assert fresco["exemplo"]["19"]["razao_sem_cache_sobre_com_cache"] == 19.5803
    assert fresco["exemplo"]["15"]["fracao_prefill_com_cache"] == 0.8196
    texto = CAIXA.read_text(encoding="utf-8")
    for chave in (
        "razao_sem_cache_sobre_com_cache",
        "fracao_prefill_com_cache",
        "taxa_aceitacao_rascunho",
        "razao_speculativo_sobre_sequencial",
        "tokens_por_rodada",
    ):
        assert _par(fresco[chave]) in texto, chave
    for rotulo in fresco["nao_calibrado"]:
        assert rotulo in texto
    assert "2211.17192" in texto
    assert "2302.01318" in texto
    assert "2309.06180" in texto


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
    assert "caixas/inferencia-prefill-decode.md" in README_TRILHA.read_text(encoding="utf-8")
    assert "inferencia-prefill-decode.md" in README_CAIXAS.read_text(encoding="utf-8")
    notice = NOTICE.read_text(encoding="utf-8")
    assert "inferencia-prefill-decode.md" in notice
    assert "2211.17192" in notice
    assert "nao_calibrado" in notice
