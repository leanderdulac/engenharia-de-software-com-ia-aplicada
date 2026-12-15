"""Testes da caixa pipeline-hf-por-dentro: links, âncoras e números do JSON."""

import json
import re
import sys
from pathlib import Path

CAIXAS = Path(__file__).parent.parent
sys.path.insert(0, str(CAIXAS / "pipeline-hf" / "lab"))

from modelo import manual, pipeline  # noqa: E402
from simular import medir  # noqa: E402

TEXTO = (CAIXAS / "pipeline-hf-por-dentro.md").read_text(encoding="utf-8")
MEDICAO = json.loads(
    (CAIXAS / "pipeline-hf" / "execucao" / "medicao.json").read_text(encoding="utf-8")
)


def test_links_relativos_existem():
    for alvo in re.findall(r"\]\((\.[^)#]+)(?:#[^)]*)?\)", TEXTO):
        assert (CAIXAS / alvo).resolve().exists(), alvo


def test_json_bate_com_a_medicao():
    assert medir() == MEDICAO


def test_pipeline_e_manual_concordam():
    assert MEDICAO["concordancia_pipeline_manual"] == 1.0
    assert pipeline("this is good")[0]["label"] == manual("this is good", max_len=8)["label"]


def test_truncamento_documentado():
    trunc = MEDICAO["truncamento"]
    assert trunc["pipeline_errou_em"] == 4
    assert trunc["manual_acertou_em"] == 2
    assert "4 de 4" in TEXTO and "2 de 4" in TEXTO


def test_nao_calibrado_declarado():
    for rotulo in MEDICAO["nao_calibrado"]:
        assert rotulo in TEXTO


def test_autoria():
    assert "Leandro França de Mello" in TEXTO
    assert "EXP Codes" in TEXTO
