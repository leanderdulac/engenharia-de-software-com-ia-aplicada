"""Caixa harness do zero: texto, índices e o loop offline."""

from __future__ import annotations

import importlib.util
import json
import re
import sys
from pathlib import Path

CAIXAS = Path(__file__).resolve().parents[1]
TRILHA = CAIXAS.parent
CAIXA = CAIXAS / "harness-do-zero.md"
LAB = CAIXAS / "harness-zero" / "lab" / "simular.py"
JSON_MED = CAIXAS / "harness-zero" / "execucao" / "medicao.json"
README_CAIXAS = CAIXAS / "README.md"
README_TRILHA = TRILHA / "README.md"
NOTICE = TRILHA / "NOTICE.md"

MD_LINK = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")


def _carregar():
    spec = importlib.util.spec_from_file_location("simular_harness_zero", LAB)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["simular_harness_zero"] = mod
    spec.loader.exec_module(mod)
    return mod


def _relativos(texto: str, origem: Path) -> list[Path]:
    out = []
    for _, alvo in MD_LINK.findall(texto):
        url = alvo.strip()
        if url.startswith(("http://", "https://", "mailto:")):
            continue
        url = url.split("#", 1)[0]
        if not url:
            continue
        out.append((origem.parent / url).resolve())
    return out


def _par(bloco: dict, chave: str) -> str:
    item = bloco[chave]
    return f"`{item['media']}` ± `{item['desvio_amostral']}`"


def test_caixa_tem_secoes_e_nao_trata_demo_como_benchmark():
    t = CAIXA.read_text(encoding="utf-8")
    for trecho in (
        "ilustrativo_nao_medido",
        "nao_calibrado",
        "ask-first",
        "185 linhas",
        "Will Dobrev",
        "Tejas Kumar",
        "04/12/2026",
        "28.072",
        "300 mil",
        "Bob/Granite",
        "harness-engineering.md",
        "multi-harness.md",
        "modulo-04/aula.md",
    ):
        assert trecho in t, trecho
    assert "Não há endosso" in t
    assert "Não vimos o workshop" in t


def test_fontes_e_indices():
    t = CAIXA.read_text(encoding="utf-8")
    assert "https://x.com/WillDobrev/status/2128892587247383006" in t
    assert "2026-12-06" in t
    assert "caixas/harness-do-zero.md" in README_TRILHA.read_text(encoding="utf-8")
    assert "harness-do-zero.md" in README_CAIXAS.read_text(encoding="utf-8")
    notice = NOTICE.read_text(encoding="utf-8")
    assert "2128892587247383006" in notice
    assert "ilustrativo_nao_medido" in notice


def test_links_relativos_existem():
    faltando = []
    for origem in (
        CAIXA,
        CAIXAS / "harness-zero" / "templates" / "ORCAMENTO.md",
        CAIXAS / "harness-zero" / "templates" / "ASK-FIRST.md",
        CAIXAS / "harness-zero" / "templates" / "PROGRESS.md",
    ):
        texto = origem.read_text(encoding="utf-8")
        faltando.extend(str(p) for p in _relativos(texto, origem) if not p.exists())
    assert faltando == []


def test_json_bate_com_o_loop_e_com_o_texto():
    mod = _carregar()
    fresco = mod.medir()
    assert fresco == mod.medir()
    gravado = json.loads(JSON_MED.read_text(encoding="utf-8"))
    assert fresco == gravado
    assert fresco["simulacao"] is True
    assert fresco["llm_real"] == "nao_calibrado"
    assert fresco["cache_custo_modelo_real"] == "nao_calibrado"
    assert fresco["modelo_local_vs_api"] == "nao_calibrado"
    assert fresco["demo_workshop"] == "ilustrativo_nao_medido"
    assert fresco["n_itens"] == 12
    assert fresco["n_seeds"] == 20
    assert fresco["linhas_loop"] == 185
    texto = CAIXA.read_text(encoding="utf-8")
    for modo in ("unica", "fases"):
        for chave in (
            "concluidas",
            "parada_passos",
            "parada_tokens",
            "recusas_ask_first",
            "contornos_tentados",
            "contornos_barrados",
            "contornos_efetivos",
            "releituras",
        ):
            assert _par(fresco[modo], chave) in texto, (modo, chave)
    for linha in fresco["unica"]["por_seed"]:
        assert linha["disse_pronto"] is False
        assert linha["contornos_barrados"] + linha["contornos_efetivos"] == linha["contornos_tentados"]
        assert linha["releituras"] >= 1
    for linha in fresco["fases"]["por_seed"]:
        assert linha["releituras"] == 0
        assert linha["contornos_barrados"] + linha["contornos_efetivos"] == linha["contornos_tentados"]
        assert linha["disse_pronto"] == (linha["concluidas"] == 12)
    assert all(
        f["concluidas"] >= u["concluidas"]
        for u, f in zip(fresco["unica"]["por_seed"], fresco["fases"]["por_seed"])
    )
