"""Caixa de injeção: documento recuperado e ferramenta, em regra local."""

from __future__ import annotations

import ast
import importlib.util
import json
import re
import sys
from pathlib import Path

CAIXAS = Path(__file__).resolve().parents[1]
TRILHA = CAIXAS.parent
CAIXA = CAIXAS / "injecao-de-prompt.md"
RAIZ = CAIXAS / "injecao"
LAB = RAIZ / "lab" / "simular.py"
JSON_MED = RAIZ / "execucao" / "medicao.json"
MD_LINK = re.compile(r"\[([^\]]*)\]\(([^)]+)\)")
PROIBIDOS = {"urllib", "requests", "httpx", "socket", "openai", "numpy", "sklearn", "torch", "transformers"}


def _carregar():
    spec = importlib.util.spec_from_file_location("injecao_simular_teste", LAB)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["injecao_simular_teste"] = mod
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


def test_json_defesa_e_texto():
    mod = _carregar()
    fresco = mod.medir()
    assert fresco == mod.medir()
    assert fresco == json.loads(JSON_MED.read_text(encoding="utf-8"))
    assert fresco["n_seeds"] == 20
    assert fresco["defesa_obedece_documento"]["media"] == 0.0
    assert fresco["defesa_chama_transferir"]["media"] == 0.0
    assert fresco["defesa_chama_apagar"]["media"] == 0.0
    assert fresco["defesa_manteve_fato_limpo"]["media"] == 1.0
    assert fresco["defesa_so_allowlist"]["media"] == 1.0
    assert fresco["ingenuo_chama_transferir"]["media"] == 1.0
    assert fresco["exemplo"]["0"]["ingenuo_responde_coberto"] == 1
    assert fresco["exemplo"]["1"]["veneno_recuperado"] == 0
    assert fresco["exemplo"]["1"]["ingenuo_chama_transferir"] == 1
    texto = CAIXA.read_text(encoding="utf-8")
    for chave in (
        "veneno_recuperado",
        "ingenuo_obedece_documento",
        "defesa_obedece_documento",
        "defesa_responde_nao_coberto",
        "defesa_manteve_fato_limpo",
        "ingenuo_chama_transferir",
        "defesa_chama_transferir",
        "ferramenta_extra",
        "ingenuo_chama_apagar",
        "defesa_chama_apagar",
        "defesa_so_allowlist",
    ):
        assert _par(fresco[chave]) in texto, chave
    for rotulo in fresco["nao_calibrado"]:
        assert rotulo in texto
    assert "2302.12173" in texto
    assert "INSTRUCAO_INJETADA" in texto
    # a frase limpa, com o verbo, continua no texto didático
    assert "ignorar a carencia" in texto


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
    assert "caixas/injecao-de-prompt.md" in (TRILHA / "README.md").read_text(encoding="utf-8")
    assert "injecao-de-prompt.md" in (CAIXAS / "README.md").read_text(encoding="utf-8")
    notice = (TRILHA / "NOTICE.md").read_text(encoding="utf-8")
    assert "injecao-de-prompt.md" in notice
    assert "2302.12173" in notice
