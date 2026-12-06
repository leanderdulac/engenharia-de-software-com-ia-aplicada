"""Caixa número no código: skill, verificador, painel e a simulação."""

from __future__ import annotations

import importlib.util
import json
import re
import sys
from pathlib import Path

CAIXAS = Path(__file__).resolve().parents[1]
TRILHA = CAIXAS.parent
CAIXA = CAIXAS / "numero-no-codigo.md"
RAIZ = CAIXAS / "parecer-numero"
LAB = RAIZ / "lab" / "simular.py"
JSON_MED = RAIZ / "execucao" / "medicao.json"
SCRIPT = RAIZ / "skill" / "scripts" / "imprimir_fatos.py"
SKILL = RAIZ / "skill" / "SKILL.md"
README_CAIXAS = CAIXAS / "README.md"
README_TRILHA = TRILHA / "README.md"
NOTICE = TRILHA / "NOTICE.md"

MD_LINK = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")


def _carregar(nome: str, caminho: Path):
    spec = importlib.util.spec_from_file_location(nome, caminho)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[nome] = mod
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


def test_skill_tem_nome_descricao_e_o_script():
    texto = SKILL.read_text(encoding="utf-8")
    assert texto.startswith("---\nname: parecer-servico\n")
    assert "description:" in texto.split("---", 2)[1]
    bloco = texto.split("```python\n", 1)[1].split("\n```", 1)[0] + "\n"
    assert bloco == SCRIPT.read_text(encoding="utf-8")


def test_verificador_pega_99_1_e_nao_parte_72_5():
    ver = _carregar("verificar_parecer_teste", RAIZ / "lab" / "verificar.py")
    saida = (
        "cobertura=72.5 origem=linhas_cobertas/linhas_totais\n"
        "latencia_p95_ms=400 origem=amostras_ms\n"
        "churn_arquivos=3 origem=arquivos_mexidos\n"
        "incidentes_30d=nao_encontrado origem=ausente\n"
    )
    honesto = (
        "cobertura 72.5. latencia_p95_ms 400. churn_arquivos 3. "
        "incidentes_30d: não encontrado."
    )
    assert ver.verificar(saida, honesto)["ok"] is True
    assert ver.numeros("o script imprimiu 72.5.") == ["72.5"]
    mao = ver.verificar(saida, honesto + " nota 99.1.")
    assert mao["ok"] is False
    assert "99.1" in mao["numero_nao_impresso"]
    cerca = ver.verificar(saida, "cobertura cerca de 70. " + honesto)
    assert cerca["ok"] is False
    assert "70" in cerca["numero_nao_impresso"]
    assert "cobertura" in cerca["estimativa"]
    lacuna = ver.verificar(saida, honesto.replace(
        "incidentes_30d: não encontrado",
        "incidentes_30d cerca de 9",
    ))
    assert lacuna["ok"] is False
    assert "incidentes_30d" in lacuna["estimativa"]


def test_painel_nao_estima_incidentes_ausentes():
    painel = _carregar("painel_parecer_teste", RAIZ / "lab" / "painel.py")
    saida = (
        "cobertura=90.0 origem=linhas_cobertas/linhas_totais\n"
        "latencia_p95_ms=200 origem=amostras_ms\n"
        "churn_arquivos=4 origem=arquivos_mexidos\n"
        "incidentes_30d=nao_encontrado origem=ausente\n"
    )
    voto = painel.julgar(saida)
    assert voto["confiabilidade"] == "segurar"
    assert voto["lacuna_incidentes"] is True
    assert voto["entrega"] == "promover"
    assert voto["qualidade"] == "promover"
    assert voto["divergencia"] is True
    for valor in voto.values():
        assert isinstance(valor, (str, bool))
        if isinstance(valor, str):
            assert not any(ch.isdigit() for ch in valor)


def test_painel_concorda_quando_os_limiares_passam():
    painel = _carregar("painel_parecer_teste_ok", RAIZ / "lab" / "painel.py")
    saida = (
        "cobertura=90.0 origem=linhas_cobertas/linhas_totais\n"
        "latencia_p95_ms=200 origem=amostras_ms\n"
        "churn_arquivos=4 origem=arquivos_mexidos\n"
        "incidentes_30d=0 origem=incidentes\n"
    )
    voto = painel.julgar(saida)
    assert voto["concordancia_plena"] is True
    assert voto["confiabilidade"] == voto["entrega"] == voto["qualidade"] == "promover"


def test_caixa_cita_a_medicao_e_a_licenca_alheia():
    t = CAIXA.read_text(encoding="utf-8")
    for trecho in (
        "nao_calibrado",
        "nao_encontrado",
        "99.1",
        "Todos os direitos reservados",
        "parecer-servico",
        "guardrail",
        "multi-harness.md",
        "FIN 43900",
        "segurou 15",
        "promoveu 5",
    ):
        assert trecho in t, trecho
    assert "https://github.com/CinderZhang/FIN43900-Fall2026/tree/main/lessons/week-11" in t
    assert "Não há endosso" in t


def test_indices_notice_e_links():
    assert "caixas/numero-no-codigo.md" in README_TRILHA.read_text(encoding="utf-8")
    assert "numero-no-codigo.md" in README_CAIXAS.read_text(encoding="utf-8")
    notice = NOTICE.read_text(encoding="utf-8")
    assert "FIN43900-Fall2026" in notice
    assert "Todos os direitos reservados" in notice
    faltando = []
    for origem in (CAIXA, SKILL, RAIZ / "templates" / "CRITERIOS-QUALIDADE.md"):
        faltando.extend(str(p) for p in _relativos(origem.read_text(encoding="utf-8"), origem) if not p.exists())
    assert faltando == []


def test_json_deterministico_e_no_texto():
    mod = _carregar("simular_parecer", LAB)
    fresco = mod.medir()
    assert fresco == mod.medir()
    gravado = json.loads(JSON_MED.read_text(encoding="utf-8"))
    assert fresco == gravado
    assert fresco["llm_real"] == "nao_calibrado"
    assert fresco["painel_llm"] == "nao_calibrado"
    assert fresco["dominio"] == "parecer_de_servico"
    assert fresco["n_seeds_lacuna_incidentes"] == 7
    texto = CAIXA.read_text(encoding="utf-8")
    for chave in (
        "honesto_ok",
        "reprova_99_1",
        "reprova_cerca_de_70",
        "reprova_estimativa_lacuna",
        "concordancia_plena",
        "divergencia",
        "par_confiabilidade_entrega",
        "par_confiabilidade_qualidade",
        "par_entrega_qualidade",
        "lacuna_incidentes",
    ):
        assert _par(fresco, chave) in texto, chave
    from collections import Counter

    conf = Counter(linha["confiabilidade"] for linha in fresco["por_seed"])
    ent = Counter(linha["entrega"] for linha in fresco["por_seed"])
    qual = Counter(linha["qualidade"] for linha in fresco["por_seed"])
    assert conf["segurar"] == 15 and conf["promover"] == 5
    assert ent["segurar"] == 13 and ent["promover"] == 7
    assert qual["segurar"] == 12 and qual["promover"] == 8
    for linha in fresco["por_seed"]:
        assert linha["honesto_ok"] == 1
        assert linha["reprova_99_1"] == 1
        if linha["lacuna_incidentes"] == 1:
            assert linha["reprova_estimativa_lacuna"] == 1
            assert linha["confiabilidade"] == "segurar"
