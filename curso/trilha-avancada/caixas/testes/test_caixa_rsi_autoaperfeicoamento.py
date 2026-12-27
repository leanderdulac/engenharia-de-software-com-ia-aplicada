"""Caixa de RSI: quatro afirmações, erro acumulado, ponte e amortização."""

from __future__ import annotations

import ast
import importlib.util
import json
import re
import sys
from pathlib import Path

CAIXAS = Path(__file__).resolve().parents[1]
TRILHA = CAIXAS.parent
CAIXA = CAIXAS / "rsi-autoaperfeicoamento.md"
RAIZ = CAIXAS / "rsi-autoaperfeicoamento"
LAB = RAIZ / "lab" / "simular.py"
JSON_MED = RAIZ / "execucao" / "medicao.json"
MD_LINK = re.compile(r"\[([^\]]*)\]\(([^)]+)\)")
PROIBIDOS = {"urllib", "requests", "httpx", "socket", "openai", "numpy", "sklearn", "torch", "transformers"}


def _carregar():
    spec = importlib.util.spec_from_file_location("rsi_autoaperfeicoamento_simular_teste", LAB)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["rsi_autoaperfeicoamento_simular_teste"] = mod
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
    assert fresco["seeds"] == list(range(20))
    assert fresco["artefato_persistiu"]["media"] == 1.0
    assert fresco["acelera_artefato"]["media"] == 0.0
    assert fresco["meta_estrutural"]["media"] == 1.0
    assert fresco["efetiva"]["media"] == 1.0
    assert fresco["acelera_meta"]["media"] == 1.0
    assert fresco["estrutural_sem_ganho_trilhas_iguais"]["media"] == 1.0
    assert fresco["estrutural_sem_ganho_efetiva"]["media"] == 0.0
    assert fresco["erro_delta_true_ingenuo"]["max"] == 0.0
    assert fresco["erro_delta_true_ingenuo"]["media"] < 0
    assert fresco["erro_quedas_true_ingenuo"]["min"] >= 2.0
    assert fresco["erro_controlado_nao_caiu"]["media"] == 1.0
    assert fresco["deriva_ganho_ponte_congelado"]["media"] == 0.0
    assert fresco["deriva_ilusao_congelado"]["media"] == 1.0
    assert fresco["deriva_ganho_true_goodhart"]["media"] < 0
    assert fresco["deriva_ganho_reportado_goodhart"]["media"] > 0
    assert fresco["deriva_ponte_desmente_goodhart"]["media"] == 1.0
    assert fresco["amort_paga_no_curto"]["media"] == 0.0
    assert fresco["amort_paga_no_longo"]["media"] == 1.0
    assert fresco["exemplo"]["0"]["artefato_qualidade_final"] == 0.625
    assert fresco["exemplo"]["0"]["meta_qualidade_final"] == 0.9688
    texto = CAIXA.read_text(encoding="utf-8")
    for chave in (
        "artefato_persistiu",
        "artefato_qualidade_final",
        "artefato_ganho_total",
        "artefato_ganho_rodada_1",
        "artefato_ganho_rodada_final",
        "acelera_artefato",
        "meta_aceitou",
        "meta_estrutural",
        "meta_qualidade_final",
        "meta_ganho_total",
        "efetiva",
        "meta_ganho_por_custo_inicio",
        "meta_ganho_por_custo_depois",
        "acelera_meta",
        "estrutural_sem_ganho_trilhas_iguais",
        "estrutural_sem_ganho_efetiva",
        "erro_delta_true_ingenuo",
        "erro_delta_obs_ingenuo",
        "erro_delta_true_controlado",
        "erro_quedas_true_ingenuo",
        "erro_aceites_falsos",
        "erro_true_caiu_ingenuo",
        "erro_controlado_nao_caiu",
        "erro_ilusao",
        "deriva_ganho_reportado_congelado",
        "deriva_ganho_ponte_congelado",
        "deriva_ilusao_congelado",
        "deriva_ganho_true_goodhart",
        "deriva_ganho_reportado_goodhart",
        "deriva_ponte_desmente_goodhart",
        "amort_limiar_h",
        "amort_liquido_curto",
        "amort_liquido_longo",
        "amort_paga_no_curto",
        "amort_paga_no_longo",
        "amort_beneficio_qualidade",
        "amort_liquido_medido",
        "amort_paga_no_brinquedo",
    ):
        assert _par(fresco[chave]) in texto, chave
    for rotulo in fresco["nao_calibrado"]:
        assert rotulo in texto
    for rotulo in fresco["ilustrativo_nao_medido"]:
        assert rotulo in texto
    assert "2612.recursive-self-improvement-intelligence" in texto
    assert "Samuel Faria" in texto
    assert "Todos os direitos reservados" in texto
    assert "-0.1562" in texto
    assert "0.9688" in texto
    assert "1.355" in texto


def test_quatro_niveis_e_artefato_versus_melhorador():
    mod = _carregar()
    artefato = mod.linhagem_artefato(0)
    meta = mod.linhagem_meta(0)
    estrutural = mod.linhagem_estrutural_sem_ganho(0)
    assert artefato["persistiu"] == 1.0
    assert artefato["melhorador_final"] == "v0"
    assert meta["melhorador_final"] == "v1"
    assert meta["qualidade_final"] > artefato["qualidade_final"]
    assert meta["ganho_por_custo_depois_meta"] > meta["ganho_por_custo_inicio"]
    assert artefato["ganho_rodada_final"] == artefato["ganho_rodada_1"]
    assert estrutural["trilhas_iguais"] == 1.0
    assert estrutural["efetiva"] == 0.0
    assert meta["trilha"][-1] == meta["trilha"][-2]


def test_links_indices_notice_leituras_e_stdlib():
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
    assert "caixas/rsi-autoaperfeicoamento.md" in tril
    assert "rsi-autoaperfeicoamento.md" in (CAIXAS / "README.md").read_text(encoding="utf-8")
    notice = (TRILHA / "NOTICE.md").read_text(encoding="utf-8")
    assert "rsi-autoaperfeicoamento.md" in notice
    assert "2612.recursive-self-improvement-intelligence" in notice
    assert "Todos os direitos reservados" in notice
    leituras = (TRILHA / "leituras.md").read_text(encoding="utf-8")
    assert "rsi-autoaperfeicoamento.md" in leituras
    assert "2612.recursive-self-improvement-intelligence" in leituras
