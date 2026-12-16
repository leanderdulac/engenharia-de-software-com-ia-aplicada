"""Caixa entrevista: rubrica, folhas sintéticas e os índices."""

from __future__ import annotations

import ast
import importlib.util
import json
import re
import sys
from pathlib import Path

CAIXAS = Path(__file__).resolve().parents[1]
TRILHA = CAIXAS.parent
CAIXA = CAIXAS / "entrevista-quando-usar.md"
RAIZ = CAIXAS / "entrevista"
LAB = RAIZ / "lab"
JSON_MED = RAIZ / "execucao" / "medicao.json"
README_CAIXAS = CAIXAS / "README.md"
README_TRILHA = TRILHA / "README.md"
NOTICE = TRILHA / "NOTICE.md"

MD_LINK = re.compile(r"\[([^\]]*)\]\(([^)]+)\)")
PROIBIDOS = {"urllib", "requests", "httpx", "socket", "openai", "numpy", "sklearn", "torch", "transformers"}


def _carregar(nome: str, arquivo: str):
    spec = importlib.util.spec_from_file_location(nome, LAB / arquivo)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[nome] = mod
    spec.loader.exec_module(mod)
    return mod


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


def _par(bloco: dict) -> str:
    return f"`{bloco['media']}` ± `{bloco['desvio_amostral']}`"


def test_links_e_enunciados():
    banco = _carregar("entrevista_banco_teste", "banco.py")
    texto = CAIXA.read_text(encoding="utf-8")
    gabarito = (RAIZ / "gabarito" / "gabarito.md").read_text(encoding="utf-8")
    for cena in banco.CENARIOS:
        assert cena["enunciado"] in texto, cena["id"]
        assert f"`{cena['id']}`" in texto
        assert f"`{cena['id']}`" in gabarito
        assert f"`{banco.GABARITO[cena['id']]['tecnica']}`" in gabarito
    faltando = []
    for origem in (CAIXA, RAIZ / "gabarito" / "gabarito.md", RAIZ / "execucao" / "run-vm.md"):
        faltando.extend(str(p) for p in _relativos(origem.read_text(encoding="utf-8"), origem) if not p.exists())
    assert faltando == []


def test_json_deterministico_e_no_texto():
    simular = _carregar("entrevista_simular_teste", "simular.py")
    fresco = simular.medir()
    assert fresco == simular.medir()
    gravado = json.loads(JSON_MED.read_text(encoding="utf-8"))
    assert fresco == gravado
    assert fresco["n_seeds"] == 20
    assert fresco["n_cenarios"] == 15
    assert fresco["referencia"]["taxa_completa"] == 1.0
    assert fresco["sempre_tentadora"]["taxa_tecnica"] == 0.0
    assert fresco["folha_vazia"]["taxa_completa"] == 0.0
    assert fresco["apressada_aprovada"]["media"] == 0.0
    texto = CAIXA.read_text(encoding="utf-8")
    for chave in (
        "apressada_taxa_tecnica",
        "apressada_taxa_contra",
        "apressada_taxa_completa",
        "apressada_aprovada",
    ):
        assert _par(fresco[chave]) in texto, chave
    for rotulo in fresco["nao_calibrado"]:
        assert rotulo in texto
    assert "transformers" in fresco["exemplo"]["0"]["errou_tecnica"]
    assert "0.6667" in texto
    por0 = fresco["por_seed"][0]
    assert por0["seed"] == 0
    assert por0["taxa_tecnica"] == 0.8
    assert por0["taxa_completa"] == 0.6667


def test_verificador_folha_modelo_e_referencia():
    simular = _carregar("entrevista_simular_folha", "simular.py")
    verificar = sys.modules["verificar"]
    modelo = json.loads((RAIZ / "respostas" / "modelo.json").read_text(encoding="utf-8"))
    assert verificar.avaliar_folha(modelo)["completo"] == 0
    assert verificar.avaliar_folha(simular.folha_referencia())["aprovada"] is True
    assert verificar.avaliar_folha(simular.folha_tentadora())["tecnica_certa"] == 0


def test_lab_nao_importa_rede_nem_modelo():
    for caminho in sorted(LAB.glob("*.py")):
        arvore = ast.parse(caminho.read_text(encoding="utf-8"))
        for no in ast.walk(arvore):
            if isinstance(no, ast.Import):
                nomes = [alias.name.split(".")[0] for alias in no.names]
            elif isinstance(no, ast.ImportFrom) and no.module:
                nomes = [no.module.split(".")[0]]
            else:
                continue
            assert not (set(nomes) & PROIBIDOS), caminho.name


def test_indices_e_notice():
    assert "caixas/entrevista-quando-usar.md" in README_TRILHA.read_text(encoding="utf-8")
    assert "entrevista-quando-usar.md" in README_CAIXAS.read_text(encoding="utf-8")
    notice = NOTICE.read_text(encoding="utf-8")
    assert "entrevista-quando-usar.md" in notice
    assert "nao_calibrado" in notice
    assert "banca" in notice
