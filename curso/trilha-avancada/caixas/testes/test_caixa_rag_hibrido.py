"""Caixa RAG híbrido: BM25, denso, RRF, filtro, abstenção e a medição."""

from __future__ import annotations

import ast
import importlib.util
import json
import math
import re
import sys
from pathlib import Path

CAIXAS = Path(__file__).resolve().parents[1]
TRILHA = CAIXAS.parent
CAIXA = CAIXAS / "rag-hibrido-do-zero.md"
RAIZ = CAIXAS / "rag-hibrido"
LAB = RAIZ / "lab"
JSON_MED = RAIZ / "execucao" / "medicao.json"
README_CAIXAS = CAIXAS / "README.md"
README_TRILHA = TRILHA / "README.md"
NOTICE = TRILHA / "NOTICE.md"

MD_LINK = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")
PERMITIDOS = {
    "__future__",
    "math",
    "re",
    "sys",
    "pathlib",
    "dataclasses",
    "random",
    "json",
    "statistics",
    "importlib",
    "typing",
    "texto",
    "corpus",
    "bm25",
    "denso",
    "hibrido",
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


class _Chunk:
    def __init__(self, cid: str, texto: str):
        self.id = cid
        self.texto = texto


def test_bm25_formula_comprimento_e_b_zero():
    bm25 = _carregar("rag_bm25_teste", "bm25.py")
    docs = [
        _Chunk("a", "gato gato"),
        _Chunk("b", "gato cachorro"),
        _Chunk("c", "passaro"),
    ]
    ind = bm25.IndiceBM25(docs, k1=1.5, b=0.75)
    assert ind.ranquear("gato") == ["a", "b"]
    idf = math.log(1.0 + (3 - 2 + 0.5) / (2 + 0.5))
    avgdl = 5 / 3
    norma = 1.0 - 0.75 + 0.75 * (2 / avgdl)
    esperado = idf * (2 * 2.5) / (2 + 1.5 * norma)
    assert abs(ind.pontuar("gato", "a") - esperado) < 1e-9
    curto = _Chunk("curto", "gato")
    longo = _Chunk("longo", "gato " + " ".join(["outro"] * 20))
    neutro = _Chunk("z", "passaro passaro")
    com_b = bm25.IndiceBM25([longo, curto, neutro], k1=1.5, b=0.75)
    assert com_b.pontuar("gato", "curto") > com_b.pontuar("gato", "longo")
    sem_b = bm25.IndiceBM25([longo, curto, neutro], k1=1.5, b=0.0)
    assert abs(sem_b.pontuar("gato", "curto") - sem_b.pontuar("gato", "longo")) < 1e-9


def test_denso_sinonimo_estavel_e_grafo_acha_o_proprio_vetor():
    denso = _carregar("rag_denso_teste", "denso.py")
    perto = denso.cosseno(denso.projetar("lentidao no estorno"), denso.projetar("atraso no checkout"))
    longe = denso.cosseno(denso.projetar("lentidao no estorno"), denso.projetar("lousa do corredor"))
    assert perto > longe
    assert perto > 0.55
    assert denso.projetar("ERR-PAG-4417") == denso.projetar("ERR-PAG-4417")
    assert denso.cosseno(denso.projetar(""), denso.projetar("atraso no checkout")) == 0.0
    import random

    vetor = {
        "0": denso.projetar("atraso no checkout do pagamento"),
        "1": denso.projetar("lousa do corredor e o ramal da sala"),
        "2": denso.projetar("caderno de capa azul na cadeira"),
        "3": denso.projetar("fila backlog consumer retencao"),
        "4": denso.projetar("token de sessao e login"),
        "5": denso.projetar("indice do catalogo devolve item"),
    }
    grafo = denso.GrafoHNSW(vetor, random.Random(0), m=4)
    topo, visitas = grafo.buscar(vetor["0"], k=3)
    assert topo[0] == "0"
    assert visitas >= 1


def test_rrf_soma_o_posto_e_o_ausente_nao_ganha_ponto():
    hibrido = _carregar("rag_hibrido_rrf_teste", "hibrido.py")
    fusao = hibrido.fundir(["a", "b"], ["b", "c"], k=60, corte=20)
    assert fusao[0] == "b"
    pontos = {"a": 1 / 61, "b": 1 / 62 + 1 / 61, "c": 1 / 62}
    assert pontos["b"] > pontos["a"] > pontos["c"]
    so_um = hibrido.fundir(["ouro"], [], k=60, corte=20)
    assert so_um == ["ouro"]


def test_filtro_pre_acha_e_pos_corta_e_agente_abstem():
    corpus = _carregar("rag_corpus_teste", "corpus.py")
    bm25_mod = _carregar("rag_bm25_filtro", "bm25.py")
    denso_mod = _carregar("rag_denso_filtro", "denso.py")
    hibrido = _carregar("rag_hibrido_agente_teste", "hibrido.py")
    texto = _carregar("rag_texto_teste", "texto.py")
    consultas = corpus.consultas()
    for seed in (0, 2, 19):
        chunks = corpus.montar(seed)
        hibrido_mod = sys.modules["rag_hibrido_agente_teste"]
        # a auditoria mora no simulador; aqui o contrato mínimo do corpus
        todos = {tok for ch in chunks for tok in texto.tokenizar(ch.texto)}
        for consulta in consultas:
            if consulta["familia"] == "sem_resposta":
                assert not (set(texto.tokenizar(consulta["texto"])) & todos)
    chunks = corpus.montar(2)
    bm25 = bm25_mod.IndiceBM25(chunks)
    denso = denso_mod.IndiceDenso(chunks)
    meta = next(c for c in consultas if c["id"] == "meta-idem")
    cands = hibrido.candidatos_de(chunks, meta["filtro"])
    pre = hibrido.fundir(bm25.ranquear(meta["texto"], cands), denso.ranquear(meta["texto"], cands)[0])
    cheio = hibrido.fundir(bm25.ranquear(meta["texto"]), denso.ranquear(meta["texto"])[0])
    pos = [cid for cid in cheio[:5] if hibrido.casa(next(ch for ch in chunks if ch.id == cid), meta["filtro"])]
    assert any(cid.startswith("pag-idem-prod") for cid in pre[:5])
    assert pos == []
    por_id = {ch.id: ch for ch in chunks}
    assert all(hibrido.casa(por_id[cid], meta["filtro"]) for cid in pos)
    gap = next(c for c in consultas if c["id"] == "gap-quark")
    assert hibrido.decidir(gap, chunks, bm25, denso)["decisao"] == "nao_encontrado"
    ref = next(c for c in consultas if c["id"] == "ref-caixa")
    reformada = hibrido.decidir(ref, chunks, bm25, denso)
    assert reformada["decisao"] == "reformulada"
    assert reformada["ranking"][0].startswith("checkout-lento")
    lac = next(c for c in consultas if c["id"] == "lac-estoque")
    relaxada = hibrido.decidir(lac, chunks, bm25, denso)
    assert relaxada["decisao"] == "relaxou_metadado"
    assert relaxada["ranking"][0].startswith("estoque-stg")
    assert hibrido_mod.TAU_BM25 == 2.0
    assert hibrido_mod.TAU_COSSENO == 0.55


def test_lab_nao_importa_rede_nem_modelo():
    proibidos = {"urllib", "requests", "httpx", "socket", "openai", "numpy", "sklearn", "torch"}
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


def test_caixa_cita_medicao_licenca_e_o_que_nao_foi_calibrado():
    t = CAIXA.read_text(encoding="utf-8")
    for trecho in (
        "nao_calibrado",
        "embeddings_neurais",
        "reranker_colbert",
        "cross_encoder",
        "latencia_relogio",
        "latencia_banco_vetorial_producao",
        "Todos os direitos reservados",
        "Não há endosso",
        "CS329Z",
        "nao_encontrado",
        "3 + (seed % 6)",
        "k1 = 1.5",
        "b = 0.75",
        "https://cs329z.stanford.edu",
        "https://arxiv.org/abs/2005.11401",
        "https://arxiv.org/abs/1603.09320",
        "https://arxiv.org/abs/2004.12832",
        "numero-no-codigo.md",
        "modulo-01/aula.md",
    ):
        assert trecho in t, trecho


def test_indices_notice_e_links():
    assert "caixas/rag-hibrido-do-zero.md" in README_TRILHA.read_text(encoding="utf-8")
    assert "rag-hibrido-do-zero.md" in README_CAIXAS.read_text(encoding="utf-8")
    notice = NOTICE.read_text(encoding="utf-8")
    assert "cs329z.stanford.edu" in notice
    assert "Todos os direitos reservados" in notice
    assert "nao_calibrado" in notice
    faltando = []
    for origem in (CAIXA, RAIZ / "execucao" / "run-vm.md"):
        faltando.extend(str(p) for p in _relativos(origem.read_text(encoding="utf-8"), origem) if not p.exists())
    assert faltando == []


def test_json_deterministico_e_no_texto():
    mod = _carregar("simular_rag_hibrido", "simular.py")
    fresco = mod.medir()
    assert fresco == mod.medir()
    gravado = json.loads(JSON_MED.read_text(encoding="utf-8"))
    assert fresco == gravado
    assert fresco["simulacao"] is True
    assert fresco["llm_real"] == "nao_calibrado"
    assert fresco["embeddings_neurais"] == "nao_calibrado"
    assert fresco["reranker_colbert"] == "nao_calibrado"
    assert fresco["cross_encoder"] == "nao_calibrado"
    assert fresco["latencia_relogio"] == "nao_calibrado"
    assert fresco["latencia_banco_vetorial_producao"] == "nao_calibrado"
    assert fresco["n_seeds"] == 20
    assert fresco["k1"] == 1.5
    assert fresco["b"] == 0.75
    assert fresco["k_rrf"] == 60
    assert fresco["k_recall"] == 5
    assert fresco["custo_distancias_exata"]["media"] == fresco["n_chunks"]["media"]
    texto = CAIXA.read_text(encoding="utf-8")
    for chave in (
        "lexical_bm25_recall_em_5",
        "lexical_denso_recall_em_5",
        "lexical_denso_mrr",
        "lexical_denso_posto",
        "lexical_rrf_recall_em_5",
        "semantica_bm25_recall_em_5",
        "semantica_denso_recall_em_5",
        "semantica_rrf_recall_em_5",
        "semantica_hnsw_recall_em_5",
        "macro_lex_sem_bm25_recall_em_5",
        "macro_lex_sem_denso_recall_em_5",
        "macro_lex_sem_rrf_recall_em_5",
        "macro_lex_sem_denso_mrr",
        "metadados_rrf_pre_recall_em_5",
        "metadados_rrf_pos_recall_em_5",
        "metadados_posto_rrf",
        "metadados_pos_precisao_ouro",
        "metadados_pos_vazamento",
        "metadados_posto_igual_n_mais_1",
        "hnsw_concorda_top1_em_5",
        "custo_distancias_exata",
        "custo_distancias_hnsw",
        "custo_razao_hnsw_sobre_exata",
        "hnsw_grau_medio",
        "abstencao_correta",
        "precisao_abstencao",
        "falso_nao_encontrado",
        "reformulacao_recupera",
        "lacuna_relaxa",
        "chunk_codigo_e_recibo_separados",
        "chunks_com_sobreposicao",
        "n_chunks",
        "n_distratores",
    ):
        assert _par(fresco, chave) in texto, chave
    for numero in ("2.1372", "0.898", "0.4064", "0.3738"):
        assert numero in texto
        assert numero in json.dumps(fresco["margem"])
    por = {linha["seed"]: linha for linha in fresco["por_seed"]}
    assert por[2]["metadados_rrf_pos_recall_em_5"] == 0.0
    assert por[2]["metadados_rrf_pre_recall_em_5"] == 1.0
    assert por[0]["metadados_rrf_pos_recall_em_5"] == 1.0
    assert sum(linha["metadados_rrf_pos_recall_em_5"] for linha in fresco["por_seed"]) == 8.0
    lex = fresco["exemplo"]["0"]["lexical"]
    assert lex["bm25"] == ["pag-4417#0"]
    assert all(cid.startswith("quase-pag-") for cid in lex["denso"])
    assert lex["rrf"][0] == "pag-4417#0"
    assert "pag-4417#0" not in lex["denso"]
    assert fresco["exemplo"]["2"]["meta"]["pos_rrf"] == []
    assert fresco["exemplo"]["2"]["meta"]["pre_rrf"][0] == "pag-idem-prod#0"
    assert fresco["exemplo"]["0"]["meta"]["pos_rrf"] == ["pag-idem-prod#0", "checkout-lento#0"]
    for cid in lex["denso"]:
        assert cid in texto
    assert "checkout-lento#0" in texto
    assert fresco["exemplo"]["0"]["agente"]["gap-quark"]["decisao"] == "nao_encontrado"
    assert fresco["exemplo"]["0"]["agente"]["ref-caixa"]["decisao"] == "reformulada"
    assert fresco["exemplo"]["0"]["agente"]["lac-estoque"]["decisao"] == "relaxou_metadado"
