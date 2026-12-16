"""Caixa Second Brain OS: cópia MIT conferida e freios medidos."""

from __future__ import annotations

import ast
import hashlib
import importlib.util
import json
import re
import sys
from pathlib import Path

CAIXAS = Path(__file__).resolve().parents[1]
TRILHA = CAIXAS.parent
CAIXA = CAIXAS / "second-brain-os.md"
RAIZ = CAIXAS / "second-brain-os"
LAB = RAIZ / "lab" / "simular.py"
JSON_MED = RAIZ / "execucao" / "medicao.json"
FONTE = RAIZ / "fonte-mit"
AJUSTES = json.loads((FONTE / "ajustes.json").read_text(encoding="utf-8"))
MD_LINK = re.compile(r"\[([^\]]*)\]\(([^)]+)\)")
PROIBIDOS = {"urllib", "requests", "httpx", "socket", "openai", "numpy", "sklearn", "torch", "transformers"}


def _carregar():
    spec = importlib.util.spec_from_file_location("second_brain_os_simular_teste", LAB)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["second_brain_os_simular_teste"] = mod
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


def _corpo_original(rel: str) -> str:
    texto = (FONTE / rel).read_text(encoding="utf-8")
    comentario = re.match(r"<!--.*?-->\n?", texto, re.S)
    corpo = texto[comentario.end():].lstrip("\n")
    for troca in AJUSTES["trocas"]:
        if troca["arquivo"] == rel:
            corpo = corpo.replace(f"]({troca['para']})", f"]({troca['de']})")
    return corpo


def test_json_e_texto():
    mod = _carregar()
    fresco = mod.medir()
    assert fresco == mod.medir()
    assert fresco == json.loads(JSON_MED.read_text(encoding="utf-8"))
    assert fresco["seeds"] == list(range(20))
    assert fresco["fracao_objetivo_com_freio"]["media"] == 0.0
    assert fresco["fracao_objetivo_sem_freio"]["media"] == 1.0
    seed0 = fresco["por_seed"][0]
    assert seed0["gate"]["fracao_sem_modelo_caro"] == 0.8125
    assert seed0["com_freio"]["motivo"] == "teto"
    assert seed0["sem_freio"]["motivo"] == "objetivo"
    texto = CAIXA.read_text(encoding="utf-8")
    for chave in (
        "fracao_sem_modelo_caro",
        "chamadas_com_gate",
        "custo_com_freio",
        "custo_sem_freio",
        "pioras_sem_freio",
        "fracao_parada_teto",
        "fracao_parada_ratchet",
        "fracao_parada_repeticao",
        "fracao_objetivo_com_freio",
        "fracao_objetivo_sem_freio",
    ):
        assert _par(fresco[chave]) in texto, chave
    for rotulo in fresco["nao_calibrado"]:
        assert rotulo in texto
    for rotulo in fresco["ilustrativo_nao_medido"]:
        assert rotulo in texto
    assert "0.8125" in texto


def test_copia_mit_identica_ao_original():
    indice = (FONTE / "INDICE.md").read_text(encoding="utf-8")
    assert len(AJUSTES["sha256_original"]) == 17
    for rel, sha in AJUSTES["sha256_original"].items():
        corpo = _corpo_original(rel)
        assert hashlib.sha256(corpo.encode()).hexdigest() == sha
        assert sha in indice
    sem_troca = {"course-1-context/the-four-places.md", "track-evals/llm-as-judge.md"}
    assert sem_troca.isdisjoint(t["arquivo"] for t in AJUSTES["trocas"])
    for rel, sha in AJUSTES["intactos_sha256"].items():
        assert hashlib.sha256((FONTE / rel).read_bytes()).hexdigest() == sha
        assert sha in indice
    licenca = (FONTE / "LICENSE-original" / "LICENSE").read_text(encoding="utf-8")
    assert "MIT License" in licenca
    assert "Copyright (c) 2026" in licenca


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
    paginas = [CAIXA, RAIZ / "execucao" / "run-vm.md", *FONTE.rglob("*.md")]
    for origem in paginas:
        faltando.extend(str(p) for p in _relativos(origem.read_text(encoding="utf-8"), origem) if not p.exists())
    assert faltando == []
    assert "caixas/second-brain-os.md" in (TRILHA / "README.md").read_text(encoding="utf-8")
    assert "second-brain-os.md" in (CAIXAS / "README.md").read_text(encoding="utf-8")
    notice = (TRILHA / "NOTICE.md").read_text(encoding="utf-8")
    assert "second-brain-os.md" in notice
    assert "53aea8231aff3024352e21839dc08668f7ecc0b9" in notice
    assert "Copyright (c) 2026" in notice
    assert "second-brain-os" in (TRILHA / "leituras.md").read_text(encoding="utf-8")
