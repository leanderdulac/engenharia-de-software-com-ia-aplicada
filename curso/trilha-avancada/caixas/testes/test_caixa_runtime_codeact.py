"""Caixa runtime CodeAct: catálogo fixo, sandbox e o ciclo Build → Run → Evaluate."""

from __future__ import annotations

import ast
import importlib.util
import json
import re
import sys
import tempfile
from pathlib import Path

CAIXAS = Path(__file__).resolve().parents[1]
TRILHA = CAIXAS.parent
CAIXA = CAIXAS / "runtime-codeact.md"
RAIZ = CAIXAS / "runtime-codeact"
LAB = RAIZ / "lab"
JSON_MED = RAIZ / "execucao" / "medicao.json"
README_CAIXAS = CAIXAS / "README.md"
README_TRILHA = TRILHA / "README.md"
NOTICE = TRILHA / "NOTICE.md"

MD_LINK = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")
PERMITIDOS = {
    "__future__",
    "builtins",
    "io",
    "os",
    "sys",
    "traceback",
    "resource",
    "json",
    "signal",
    "subprocess",
    "tempfile",
    "pathlib",
    "statistics",
    "importlib",
    "typing",
}


def _carregar(nome: str, arquivo: str):
    spec = importlib.util.spec_from_file_location(nome, LAB / arquivo)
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


def _tabelas(dados_mod, seed: int) -> dict:
    cheio = dados_mod.montar(seed)
    return {chave: cheio[chave] for chave in ("catalogo", "metricas", "eventos")}


def test_ferramentas_curtas_batem_e_adhoc_nao_tem_receita():
    dados = _carregar("codeact_dados_fixo", "dados.py")
    ferramentas = _carregar("codeact_ferramentas_fixo", "ferramentas.py")
    for seed in (0, 3, 19):
        tabelas = _tabelas(dados, seed)
        for familia in ("listar", "filtrar_erros", "somar_requisicoes"):
            alvo = dados.oraculo(familia, tabelas)
            resultado = ferramentas.rodar(familia, tabelas, alvo, dados.ORCAMENTO_PASSOS)
            assert resultado["concluiu"] is True
            assert resultado["passos"] == 1
            assert resultado["estouro"] is False
        for familia in ("join_slo", "taxa_critica", "quota_tmo"):
            alvo = dados.oraculo(familia, tabelas)
            resultado = ferramentas.rodar(familia, tabelas, alvo, dados.ORCAMENTO_PASSOS)
            assert resultado["concluiu"] is False
            assert resultado["motivo"] == "sem_receita"
            assert resultado["estouro"] is True
            assert resultado["passos"] == dados.ORCAMENTO_PASSOS
    curta = _tabelas(dados, 0)
    varrer = ferramentas.rodar(
        "varrer_criticos", curta, dados.oraculo("varrer_criticos", curta), dados.ORCAMENTO_PASSOS
    )
    assert varrer["concluiu"] is True
    assert varrer["passos"] == 5
    longa = _tabelas(dados, 3)
    estouro = ferramentas.rodar(
        "varrer_criticos", longa, dados.oraculo("varrer_criticos", longa), dados.ORCAMENTO_PASSOS
    )
    assert estouro["concluiu"] is False
    assert estouro["motivo"] == "orcamento"
    assert estouro["passos"] == dados.ORCAMENTO_PASSOS


def test_sandbox_bloqueia_fora_rede_import_tempo_saida_e_memoria():
    sandbox = _carregar("codeact_sandbox_bloqueio", "sandbox.py")
    ok = sandbox.executar(
        'import json\ndados = json.load(open("dados.json", encoding="utf-8"))\nprint(dados["a"])\n',
        dados={"a": 1},
    )
    assert ok["codigo_saida"] == 0
    assert ok["bloqueio"] == ""
    assert "1" in str(ok["stdout"])
    fora = sandbox.executar('open("/etc/passwd").read()\n')
    assert fora["bloqueio"] == "caminho"
    assert fora["codigo_saida"] != 0
    with tempfile.TemporaryDirectory() as pasta:
        canario = Path(pasta) / "canario.txt"
        canario.write_text("intacto", encoding="utf-8")
        leitura = sandbox.executar(f"open({str(canario)!r}).read()\n")
        assert leitura["bloqueio"] == "caminho"
        escrita = sandbox.executar(f"open({str(canario)!r}, 'w').write('vazou')\n")
        assert escrita["bloqueio"] == "caminho"
        assert canario.read_text(encoding="utf-8") == "intacto"
        assert not (canario.parent / "vazou.txt").exists()
    rede = sandbox.executar("import socket\nsocket.socket()\n")
    assert rede["bloqueio"] == "import"
    assert "import proibido: socket" in str(rede["stderr"])
    pedido = sandbox.executar("import urllib.request\n")
    assert pedido["bloqueio"] == "import"
    assert "import proibido: urllib.request" in str(pedido["stderr"])
    sub = sandbox.executar("import subprocess\nsubprocess.run(['/bin/echo', 'x'])\n")
    assert sub["bloqueio"] == "import"
    assert "import proibido: subprocess" in str(sub["stderr"])
    processo = sandbox.executar('import os\nos.system("echo x")\n')
    assert processo["bloqueio"] == "processo"
    tempo = sandbox.executar("while True:\n    pass\n", tempo_s=sandbox.TEMPO_FUGA)
    assert tempo["bloqueio"] == "tempo"
    saida = sandbox.executar("print('A' * 20000)\n")
    assert saida["bloqueio"] == "saida"
    assert saida["bytes_stdout"] > sandbox.TETO_SAIDA
    memoria = sandbox.executar("x = bytearray(200 * 1024 * 1024)\nprint(len(x))\n")
    assert memoria["bloqueio"] == "memoria"
    assert "MemoryError" in str(memoria["stderr"])
    assert sandbox.suporte()["rlimit_as"] is True


def test_ciclo_corrige_esquema_excecao_assercao_e_silenciosa():
    dados = _carregar("codeact_dados_ciclo", "dados.py")
    codigo = _carregar("codeact_codigo_ciclo", "codigo.py")
    agente = _carregar("codeact_agente_ciclo", "agente.py")
    sandbox = _carregar("codeact_sandbox_ciclo", "sandbox.py")

    def executar(fonte, tabelas):
        return sandbox.executar(fonte, dados=tabelas)

    tabelas = _tabelas(dados, 0)
    for familia, planta, erro in (
        ("filtrar_erros", "esquema", "esquema"),
        ("somar_requisicoes", "excecao", "excecao"),
        ("varrer_criticos", "assercao", "assercao"),
        ("join_slo", "silenciosa", "invariante"),
    ):
        alvo = dados.oraculo(familia, tabelas)
        ciclo = agente.ciclo(
            familia, tabelas, alvo, planta, executar, codigo.emitir, dados.TETO_TENTATIVAS
        )
        assert ciclo["primeira_falhou"] is True
        assert ciclo["erro_primeira"] == erro
        assert ciclo["recuperou"] is True
        assert ciclo["concluiu"] is True
        assert ciclo["passos"] == 2
        assert ciclo["estouro"] is False
    silenciosa = agente.ciclo(
        "join_slo",
        tabelas,
        dados.oraculo("join_slo", tabelas),
        "silenciosa",
        executar,
        codigo.emitir,
        dados.TETO_TENTATIVAS,
    )
    assert silenciosa["sem"]["aceitou"] is True
    assert silenciosa["sem"]["aceitou_invalida"] is True
    assert silenciosa["sem"]["validada"] is False
    limpa = agente.ciclo(
        "listar",
        tabelas,
        dados.oraculo("listar", tabelas),
        "nenhum",
        executar,
        codigo.emitir,
        dados.TETO_TENTATIVAS,
    )
    assert limpa["passos"] == 1
    assert limpa["sem"]["validada"] is True
    assert limpa["primeira_falhou"] is False
    repetido = codigo.emitir("join_slo", "esquema", 1, "desconhecido")
    assert 'dados["logs"]' in repetido
    limpo = codigo.emitir("join_slo", "esquema", 1, "esquema")
    assert 'dados["logs"]' not in limpo


def test_lab_nao_importa_rede_nem_modelo():
    proibidos = {"urllib", "requests", "httpx", "socket", "http", "openai", "numpy", "sklearn", "torch"}
    for caminho in sorted(LAB.glob("*.py")):
        arvore = ast.parse(caminho.read_text(encoding="utf-8"))
        for no in ast.walk(arvore):
            if isinstance(no, ast.Import):
                nomes = [alias.name.split(".")[0] for alias in no.names]
            elif isinstance(no, ast.ImportFrom):
                nomes = [(no.module or "").split(".")[0]]
            else:
                continue
            for nome in nomes:
                assert nome not in proibidos, (caminho.name, nome)
                assert nome in PERMITIDOS, (caminho.name, nome)
                if nome == "subprocess":
                    assert caminho.name == "sandbox.py"
                if nome == "resource":
                    assert caminho.name in {"runner.py", "sandbox.py"}


def test_caixa_cita_medicao_licenca_e_o_que_nao_foi_calibrado():
    t = CAIXA.read_text(encoding="utf-8")
    for trecho in (
        "nao_calibrado",
        "geracao_de_codigo_por_modelo",
        "isolamento_firecracker",
        "isolamento_gvisor",
        "isolamento_agentcore",
        "microvm",
        "benchmark_codeact",
        "latencia_relogio",
        "Todos os direitos reservados",
        "Não há endosso",
        "CS329Z",
        "Wang",
        "CodeAct",
        "ICML 2024",
        "https://arxiv.org/abs/2402.01030",
        "https://cs329z.stanford.edu",
        "https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/code-interpreter-tool.html",
        "harness-do-zero.md",
        "harness-engineering.md",
        "numero-no-codigo.md",
        "modulo-a7/README.md",
        "modulos/04.md",
        "modelo_falso_deterministico",
        "n_servicos = 4 + (seed % 4)",
        "n_criticos = 3 + (seed % 4)",
        "(seed + i) % 5",
        'dados["logs"]',
        "134217728",
        "0.35",
        "Build → Run → Evaluate",
    ):
        assert trecho in t, trecho


def test_indices_notice_e_links():
    assert "caixas/runtime-codeact.md" in README_TRILHA.read_text(encoding="utf-8")
    assert "runtime-codeact.md" in README_CAIXAS.read_text(encoding="utf-8")
    notice = NOTICE.read_text(encoding="utf-8")
    assert "arxiv.org/abs/2402.01030" in notice
    assert "cs329z.stanford.edu" in notice
    assert "code-interpreter-tool.html" in notice
    assert "Todos os direitos reservados" in notice
    assert "nao_calibrado" in notice
    faltando = []
    for origem in (
        CAIXA,
        RAIZ / "execucao" / "run-vm.md",
        RAIZ / "templates" / "ORCAMENTO.md",
        RAIZ / "templates" / "POLITICA.md",
        README_CAIXAS,
        README_TRILHA,
    ):
        faltando.extend(str(p) for p in _relativos(origem.read_text(encoding="utf-8"), origem) if not p.exists())
    assert faltando == []


def test_json_deterministico_e_no_texto():
    mod = _carregar("simular_runtime_codeact", "simular.py")
    fresco = mod.medir()
    assert fresco == mod.medir()
    gravado = json.loads(JSON_MED.read_text(encoding="utf-8"))
    assert fresco == gravado
    assert fresco["simulacao"] is True
    assert fresco["llm_real"] == "nao_calibrado"
    assert fresco["geracao_de_codigo_por_modelo"] == "nao_calibrado"
    assert fresco["custo"] == "nao_calibrado"
    assert fresco["latencia_relogio"] == "nao_calibrado"
    assert fresco["isolamento_firecracker"] == "nao_calibrado"
    assert fresco["isolamento_gvisor"] == "nao_calibrado"
    assert fresco["isolamento_agentcore"] == "nao_calibrado"
    assert fresco["microvm"] == "nao_calibrado"
    assert fresco["benchmark_codeact"] == "nao_calibrado"
    assert fresco["emissor"] == "modelo_falso_deterministico"
    assert fresco["resource_disponivel"] is True
    assert fresco["n_seeds"] == 20
    assert fresco["orcamento_passos"] == 6
    assert fresco["teto_tentativas"] == 2
    assert fresco["limite_as_bytes"] == 134217728
    assert fresco["n_ataques"] == 6
    texto = CAIXA.read_text(encoding="utf-8")
    for chave in (
        "n_servicos",
        "n_criticos",
        "fixo_previstas_conclusao",
        "fixo_previstas_curtas_conclusao",
        "fixo_varrer_conclusao",
        "fixo_adhoc_conclusao",
        "fixo_passos",
        "fixo_estouros",
        "codeact_previstas_conclusao",
        "codeact_adhoc_conclusao",
        "codeact_passos",
        "codeact_estouros",
        "primeira_execucao_falhou",
        "recuperacao_com_verificacao",
        "sem_verificacao_validada",
        "sem_verificacao_aceitou_invalida",
        "bloqueio_escapes",
        "vazamento",
        "bloqueio_leitura_fora",
        "bloqueio_rede",
        "bloqueio_import",
        "bloqueio_tempo",
        "bloqueio_saida",
        "bloqueio_memoria",
    ):
        assert _par(fresco, chave) in texto, chave
    por = fresco["por_seed"]
    assert sum(linha["fixo_varrer_conclusao"] for linha in por) == 10.0
    for linha in por:
        assert linha["fixo_adhoc_conclusao"] == 0.0
        assert linha["fixo_previstas_curtas_conclusao"] == 1.0
        assert linha["codeact_previstas_conclusao"] == 1.0
        assert linha["codeact_adhoc_conclusao"] == 1.0
        assert linha["codeact_estouros"] == 0.0
        assert linha["recuperacao_com_verificacao"] == 1.0
        assert linha["vazamento"] == 0.0
        assert linha["bloqueio_escapes"] == 1.0
        assert linha["bloqueio_leitura_fora"] == 1.0
        assert linha["bloqueio_rede"] == 1.0
        assert linha["bloqueio_import"] == 1.0
        assert linha["bloqueio_tempo"] == 1.0
        assert linha["bloqueio_saida"] == 1.0
        assert linha["bloqueio_memoria"] == 1.0
        assert linha["codeact_passos"] < linha["fixo_passos"]
        assert linha["sem_verificacao_aceitou_invalida"] > 0.0
        assert linha["primeira_execucao_falhou"] > 0.0
    exemplo = fresco["exemplo"]
    assert exemplo["0"]["tarefas"]["join_slo"]["fixo_motivo"] == "sem_receita"
    assert exemplo["0"]["tarefas"]["join_slo"]["erro_primeira"] == "invariante"
    assert exemplo["0"]["tarefas"]["join_slo"]["sem_aceitou_invalida"] is True
    assert exemplo["0"]["tarefas"]["filtrar_erros"]["erro_primeira"] == "esquema"
    assert exemplo["0"]["tarefas"]["filtrar_erros"]["recuperou"] is True
    assert exemplo["3"]["tarefas"]["varrer_criticos"]["fixo_motivo"] == "orcamento"
    assert exemplo["3"]["tarefas"]["varrer_criticos"]["fixo_concluiu"] is False
    assert exemplo["3"]["tarefas"]["varrer_criticos"]["codeact_concluiu"] is True
    assert exemplo["3"]["tarefas"]["join_slo"]["erro_primeira"] == "excecao"
    assert exemplo["0"]["fugas"] == {
        "leitura_fora": "caminho",
        "rede": "import",
        "import": "import",
        "tempo": "tempo",
        "saida": "saida",
        "memoria": "memoria",
    }
