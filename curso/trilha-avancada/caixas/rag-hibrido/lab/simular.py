#!/usr/bin/env python3
"""Mede o RAG híbrido de brinquedo. Não é um LLM e não chama API.

Vinte seeds. O miolo do corpus é fixo. A seed muda o número de distratores
de metadados (3 + seed % 6) e quais avisos de corredor entram na amostra.
BM25, projeção densa, HNSW didático, RRF e o passo do agente rodam offline.

Embeddings neurais, ColBERT, cross-encoder e latência de banco vetorial
não são medidos aqui.
"""

from __future__ import annotations

import importlib.util
import json
import random
import statistics
import sys
from pathlib import Path
from typing import Any

AQUI = Path(__file__).resolve().parent
SAIDA = AQUI.parent / "execucao" / "medicao.json"
SEEDS = list(range(20))
K = 5


def _mod(nome: str, arquivo: str):
    spec = importlib.util.spec_from_file_location(nome, AQUI / arquivo)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[nome] = mod
    spec.loader.exec_module(mod)
    return mod


def _carregar():
    texto = _mod("rag_hibrido_texto", "texto.py")
    corpus = _mod("rag_hibrido_corpus", "corpus.py")
    bm25 = _mod("rag_hibrido_bm25", "bm25.py")
    denso = _mod("rag_hibrido_denso", "denso.py")
    hibrido = _mod("rag_hibrido_hibrido", "hibrido.py")
    return texto, corpus, bm25, denso, hibrido


def _ouro(chunks, doc_id: str) -> set[str]:
    return {ch.id for ch in chunks if ch.doc_id == doc_id}


def _recall(ranking: list[str], ouro: set[str], k: int = K) -> float:
    return 1.0 if any(cid in ouro for cid in ranking[:k]) else 0.0


def _mrr(ranking: list[str], ouro: set[str]) -> float:
    posto = _posto(ranking, ouro)
    return 0.0 if posto == 0.0 else 1.0 / posto


def _posto(ranking: list[str], ouro: set[str]) -> float:
    for posto, cid in enumerate(ranking, start=1):
        if cid in ouro:
            return float(posto)
    return 0.0


def _media(vals: list[float]) -> float:
    return sum(vals) / len(vals) if vals else 0.0


def _pos(ranking: list[str], por_id: dict, filtro: dict, k: int = K) -> list[str]:
    hibrido = sys.modules["rag_hibrido_hibrido"]
    return [cid for cid in ranking[:k] if hibrido.casa(por_id[cid], filtro)]


def auditar(chunks, consultas, texto, denso, hibrido) -> None:
    todos: set[str] = set()
    por_doc: dict[str, list] = {}
    for ch in chunks:
        todos.update(texto.tokenizar(ch.texto))
        por_doc.setdefault(ch.doc_id, []).append(ch)
    for consulta in consultas:
        toks = texto.tokenizar(consulta["texto"])
        fam = consulta["familia"]
        if fam == "lexical":
            donos = {ch.doc_id for ch in chunks if toks[0] in texto.tokenizar(ch.texto)}
            if donos != {consulta["doc_id"]}:
                raise AssertionError(f"{consulta['id']} token em {donos}")
        elif fam == "semantica":
            vazou = set(toks) & todos
            if vazou:
                raise AssertionError(f"{consulta['id']} vazou {vazou}")
            q_conc = {denso.CONCEITO_DE[t] for t in toks if t in denso.CONCEITO_DE}
            g_conc = {
                denso.CONCEITO_DE[t]
                for ch in por_doc[consulta["doc_id"]]
                for t in texto.tokenizar(ch.texto)
                if t in denso.CONCEITO_DE
            }
            if not q_conc or not q_conc <= g_conc:
                raise AssertionError(f"{consulta['id']} conceitos {q_conc} vs {g_conc}")
        elif fam == "reformulacao":
            if set(toks) & todos:
                raise AssertionError(f"{consulta['id']} forma de superficie no corpus")
            novo, mudou = hibrido.reformular(consulta["texto"])
            if not mudou:
                raise AssertionError(consulta["id"])
            gold = {t for ch in por_doc[consulta["doc_id"]] for t in texto.tokenizar(ch.texto)}
            if not (set(texto.tokenizar(novo)) & gold):
                raise AssertionError(f"{consulta['id']} reformulacao nao chega no ouro")
        elif fam == "sem_resposta":
            vazou = set(toks) & todos
            if vazou or any(t in hibrido.REGRAS for t in toks):
                raise AssertionError(f"{consulta['id']} {vazou}")
        elif fam == "metadados":
            gold_toks = {t for ch in por_doc[consulta["doc_id"]] for t in texto.tokenizar(ch.texto)}
            if not set(toks) <= gold_toks:
                raise AssertionError(f"{consulta['id']} falta {set(toks) - gold_toks}")
            if not any(hibrido.casa(ch, consulta["filtro"]) for ch in por_doc[consulta["doc_id"]]):
                raise AssertionError(consulta["id"])
        elif fam == "lacuna_metadado":
            if any(hibrido.casa(ch, consulta["filtro"]) for ch in chunks):
                raise AssertionError(f"{consulta['id']} filtro casou")
            relax = {k: v for k, v in consulta["filtro"].items() if k != "ambiente"}
            if not any(hibrido.casa(ch, relax) and ch.doc_id == consulta["doc_id"] for ch in chunks):
                raise AssertionError(consulta["id"])
    if len(por_doc["pag-4417"]) != 2:
        raise AssertionError("pag-4417 devia ser codigo + recibo")
    longo = por_doc["aviso-longo"]
    if len(longo) < 3 or not any(
        hibrido.sobrepoem(longo[i].texto, longo[i + 1].texto) for i in range(len(longo) - 1)
    ):
        raise AssertionError("aviso-longo sem sobreposicao")


def _chunking(chunks, bm25, texto, hibrido, consultas) -> dict[str, float]:
    por_id = {ch.id: ch for ch in chunks}
    pag = sorted((ch for ch in chunks if ch.doc_id == "pag-4417"), key=lambda ch: ch.indice)
    separado = len(pag) == 2
    ok = True
    for consulta in consultas:
        if consulta["familia"] != "chunking":
            continue
        ranking = bm25.ranquear(consulta["texto"])
        if not ranking:
            ok = False
            break
        cru = texto.sem_acento(por_id[ranking[0]].texto)
        if consulta["marcador"] not in cru or consulta["proibe"] in cru:
            ok = False
            break
    longo = sorted((ch for ch in chunks if ch.doc_id == "aviso-longo"), key=lambda ch: ch.indice)
    overs = sum(1 for i in range(len(longo) - 1) if hibrido.sobrepoem(longo[i].texto, longo[i + 1].texto))
    return {
        "chunk_codigo_e_recibo_separados": 1.0 if separado and ok else 0.0,
        "chunks_com_sobreposicao": float(overs),
    }


def avaliar(seed: int, consultas, mods) -> tuple[dict[str, Any], dict[str, Any]]:
    texto, corpus, bm25_mod, denso_mod, hibrido = mods
    chunks = corpus.montar(seed)
    auditar(chunks, consultas, texto, denso_mod, hibrido)
    bm25 = bm25_mod.IndiceBM25(chunks)
    denso = denso_mod.IndiceDenso(chunks)
    grafo = denso_mod.GrafoHNSW(denso.vetor, random.Random(seed))
    por_id = {ch.id: ch for ch in chunks}
    n_dist = sum(1 for ch in chunks if ch.papel == "distrator")

    bolsas: dict[str, dict[str, list[float]]] = {}
    custos_ex: list[float] = []
    custos_h: list[float] = []
    concorda: list[float] = []
    margem = {
        "bm25_lexical": [],
        "bm25_sem_resposta": [],
        "cosseno_semantica": [],
        "cosseno_sem_resposta": [],
        "cosseno_reformulacao_primeira": [],
        "bm25_reformulacao_primeira": [],
    }
    agente = {
        "abstencao_correta": [],
        "falso_nao_encontrado": [],
        "reformulacao_recupera": [],
        "lacuna_relaxa": [],
        "primeira_lexical": [],
        "primeira_semantica": [],
        "primeira_metadados": [],
        "abstencoes": 0,
        "abstencoes_corretas": 0,
    }
    posto_meta: list[float] = []
    sobreviventes: list[float] = []
    exemplo: dict[str, Any] = {}

    for consulta in consultas:
        fam = consulta["familia"]
        if fam == "chunking":
            continue
        texto_q = consulta["texto"]
        ids_bm = bm25.ranquear(texto_q)
        ids_de, n_ex = denso.ranquear(texto_q)
        ids_h, n_h = grafo.buscar(denso_mod.projetar(texto_q), K)
        ids_rrf = hibrido.fundir(ids_bm, ids_de)
        custos_ex.append(float(n_ex))
        custos_h.append(float(n_h))
        concorda.append(1.0 if ids_de and ids_de[0] in ids_h else 0.0)
        bm_top = bm25.pontuar(texto_q, ids_bm[0]) if ids_bm else 0.0
        cos_top = denso.pontuar(texto_q, ids_de[0]) if ids_de else 0.0

        if fam in {"lexical", "semantica"}:
            ouro = _ouro(chunks, consulta["doc_id"])
            bolsa = bolsas.setdefault(
                fam,
                {
                    "bm25_r": [],
                    "bm25_m": [],
                    "denso_r": [],
                    "denso_m": [],
                    "denso_p": [],
                    "rrf_r": [],
                    "rrf_m": [],
                    "hnsw_r": [],
                    "hnsw_m": [],
                },
            )
            bolsa["bm25_r"].append(_recall(ids_bm, ouro))
            bolsa["bm25_m"].append(_mrr(ids_bm, ouro))
            bolsa["denso_r"].append(_recall(ids_de, ouro))
            bolsa["denso_m"].append(_mrr(ids_de, ouro))
            bolsa["denso_p"].append(_posto(ids_de, ouro))
            bolsa["rrf_r"].append(_recall(ids_rrf, ouro))
            bolsa["rrf_m"].append(_mrr(ids_rrf, ouro))
            bolsa["hnsw_r"].append(_recall(ids_h, ouro))
            bolsa["hnsw_m"].append(_mrr(ids_h, ouro))
            if fam == "lexical":
                margem["bm25_lexical"].append(bm_top)
            else:
                margem["cosseno_semantica"].append(cos_top)
        elif fam == "reformulacao":
            margem["cosseno_reformulacao_primeira"].append(cos_top)
            margem["bm25_reformulacao_primeira"].append(bm_top)
        elif fam == "sem_resposta":
            margem["bm25_sem_resposta"].append(bm_top)
            margem["cosseno_sem_resposta"].append(cos_top)
        elif fam == "metadados":
            ouro = _ouro(chunks, consulta["doc_id"])
            filtro = consulta["filtro"]
            cands = hibrido.candidatos_de(chunks, filtro)
            pre_bm = bm25.ranquear(texto_q, cands)
            pre_de, _ = denso.ranquear(texto_q, cands)
            pre_rrf = hibrido.fundir(pre_bm, pre_de)
            pos_bm = _pos(ids_bm, por_id, filtro)
            pos_rrf = _pos(ids_rrf, por_id, filtro)
            bolsa = bolsas.setdefault(
                fam,
                {
                    "bm25_pre_r": [],
                    "bm25_pre_m": [],
                    "bm25_pos_r": [],
                    "bm25_pos_m": [],
                    "rrf_pre_r": [],
                    "rrf_pre_m": [],
                    "rrf_pos_r": [],
                    "rrf_pos_m": [],
                    "pos_prec": [],
                    "pos_vaza": [],
                    "posto_ok": [],
                },
            )
            bolsa["bm25_pre_r"].append(_recall(pre_bm, ouro))
            bolsa["bm25_pre_m"].append(_mrr(pre_bm, ouro))
            bolsa["bm25_pos_r"].append(_recall(pos_bm, ouro))
            bolsa["bm25_pos_m"].append(_mrr(pos_bm, ouro))
            bolsa["rrf_pre_r"].append(_recall(pre_rrf, ouro))
            bolsa["rrf_pre_m"].append(_mrr(pre_rrf, ouro))
            bolsa["rrf_pos_r"].append(_recall(pos_rrf, ouro))
            bolsa["rrf_pos_m"].append(_mrr(pos_rrf, ouro))
            n_sob = len(pos_rrf)
            n_ouro_s = sum(1 for cid in pos_rrf if cid in ouro)
            n_vaza = sum(1 for cid in pos_rrf if not hibrido.casa(por_id[cid], filtro))
            bolsa["pos_prec"].append((n_ouro_s / n_sob) if n_sob else 0.0)
            bolsa["pos_vaza"].append(float(n_vaza))
            posto_int = _posto(ids_rrf, ouro)
            prefixo = "dist-idem" if consulta["id"] == "meta-idem" else "dist-can"
            n_fam = sum(1 for ch in chunks if ch.doc_id.startswith(prefixo))
            bolsa["posto_ok"].append(1.0 if int(posto_int) == n_fam + 1 else 0.0)
            posto_meta.append(posto_int)
            sobreviventes.append(float(n_sob))
            if seed in {0, 2} and consulta["id"] == "meta-idem":
                exemplo["meta"] = {
                    "seed": seed,
                    "n_distratores_idem": sum(1 for ch in chunks if ch.doc_id.startswith("dist-idem")),
                    "posto_rrf": int(posto_int) if posto_int else None,
                    "pre_rrf": pre_rrf[:K],
                    "pos_rrf": pos_rrf,
                    "rrf_top": ids_rrf[:8],
                }

        if fam == "chunking":
            continue
        decisao = hibrido.decidir(consulta, chunks, bm25, denso)
        ouro = _ouro(chunks, consulta["doc_id"]) if consulta.get("doc_id") else set()
        acertou = _recall(decisao["ranking"], ouro) == 1.0
        if decisao["decisao"] == "nao_encontrado":
            agente["abstencoes"] += 1
            if fam == "sem_resposta":
                agente["abstencoes_corretas"] += 1
        if fam == "sem_resposta":
            agente["abstencao_correta"].append(1.0 if decisao["decisao"] == "nao_encontrado" else 0.0)
        elif fam == "reformulacao":
            agente["reformulacao_recupera"].append(
                1.0 if decisao["decisao"] == "reformulada" and acertou else 0.0
            )
            agente["falso_nao_encontrado"].append(1.0 if decisao["decisao"] == "nao_encontrado" else 0.0)
        elif fam == "lacuna_metadado":
            agente["lacuna_relaxa"].append(
                1.0 if decisao["decisao"] == "relaxou_metadado" and acertou else 0.0
            )
            agente["falso_nao_encontrado"].append(1.0 if decisao["decisao"] == "nao_encontrado" else 0.0)
        elif fam == "lexical":
            agente["primeira_lexical"].append(1.0 if decisao["decisao"] == "primeira" and acertou else 0.0)
            agente["falso_nao_encontrado"].append(1.0 if decisao["decisao"] == "nao_encontrado" else 0.0)
        elif fam == "semantica":
            agente["primeira_semantica"].append(1.0 if decisao["decisao"] == "primeira" and acertou else 0.0)
            agente["falso_nao_encontrado"].append(1.0 if decisao["decisao"] == "nao_encontrado" else 0.0)
        elif fam == "metadados":
            agente["primeira_metadados"].append(1.0 if decisao["decisao"] == "primeira" and acertou else 0.0)
            agente["falso_nao_encontrado"].append(1.0 if decisao["decisao"] == "nao_encontrado" else 0.0)
        if seed == 0 and consulta["id"] in {"lex-pag", "ref-caixa", "gap-quark", "lac-estoque"}:
            exemplo.setdefault("agente", {})[consulta["id"]] = {
                "decisao": decisao["decisao"],
                "top": decisao["ranking"][:K],
            }
        if seed == 0 and consulta["id"] == "lex-pag":
            exemplo["lexical"] = {
                "bm25": ids_bm[:K],
                "denso": ids_de[:K],
                "rrf": ids_rrf[:K],
                "hnsw": ids_h[:K],
            }

    lex = bolsas["lexical"]
    sem = bolsas["semantica"]
    meta = bolsas["metadados"]
    n_lex = len(lex["bm25_r"])
    n_sem = len(sem["bm25_r"])
    retrato = grafo.retrato()
    camadas = retrato["nos_por_camada"]
    linha: dict[str, Any] = {
        "seed": seed,
        "n_chunks": float(len(chunks)),
        "n_distratores": float(n_dist),
        "lexical_bm25_recall_em_5": _media(lex["bm25_r"]),
        "lexical_bm25_mrr": _media(lex["bm25_m"]),
        "lexical_denso_recall_em_5": _media(lex["denso_r"]),
        "lexical_denso_mrr": _media(lex["denso_m"]),
        "lexical_denso_posto": _media(lex["denso_p"]),
        "lexical_rrf_recall_em_5": _media(lex["rrf_r"]),
        "lexical_rrf_mrr": _media(lex["rrf_m"]),
        "lexical_hnsw_recall_em_5": _media(lex["hnsw_r"]),
        "semantica_bm25_recall_em_5": _media(sem["bm25_r"]),
        "semantica_bm25_mrr": _media(sem["bm25_m"]),
        "semantica_denso_recall_em_5": _media(sem["denso_r"]),
        "semantica_denso_mrr": _media(sem["denso_m"]),
        "semantica_rrf_recall_em_5": _media(sem["rrf_r"]),
        "semantica_rrf_mrr": _media(sem["rrf_m"]),
        "semantica_hnsw_recall_em_5": _media(sem["hnsw_r"]),
        "macro_lex_sem_bm25_recall_em_5": _media(lex["bm25_r"] + sem["bm25_r"]),
        "macro_lex_sem_denso_recall_em_5": _media(lex["denso_r"] + sem["denso_r"]),
        "macro_lex_sem_rrf_recall_em_5": _media(lex["rrf_r"] + sem["rrf_r"]),
        "macro_lex_sem_bm25_mrr": _media(lex["bm25_m"] + sem["bm25_m"]),
        "macro_lex_sem_denso_mrr": _media(sem["denso_m"] + lex["denso_m"]),
        "macro_lex_sem_rrf_mrr": _media(lex["rrf_m"] + sem["rrf_m"]),
        "metadados_bm25_pre_recall_em_5": _media(meta["bm25_pre_r"]),
        "metadados_bm25_pos_recall_em_5": _media(meta["bm25_pos_r"]),
        "metadados_bm25_pre_mrr": _media(meta["bm25_pre_m"]),
        "metadados_bm25_pos_mrr": _media(meta["bm25_pos_m"]),
        "metadados_rrf_pre_recall_em_5": _media(meta["rrf_pre_r"]),
        "metadados_rrf_pos_recall_em_5": _media(meta["rrf_pos_r"]),
        "metadados_rrf_pre_mrr": _media(meta["rrf_pre_m"]),
        "metadados_rrf_pos_mrr": _media(meta["rrf_pos_m"]),
        "metadados_posto_rrf": _media(posto_meta),
        "metadados_pos_sobreviventes": _media(sobreviventes),
        "metadados_pos_precisao_ouro": _media(meta["pos_prec"]),
        "metadados_pos_vazamento": _media(meta["pos_vaza"]),
        "metadados_posto_igual_n_mais_1": _media(meta["posto_ok"]),
        "hnsw_concorda_top1_em_5": _media(concorda),
        "custo_distancias_exata": _media(custos_ex),
        "custo_distancias_hnsw": _media(custos_h),
        "custo_razao_hnsw_sobre_exata": _media(custos_h) / _media(custos_ex) if custos_ex else 0.0,
        "abstencao_correta": _media(agente["abstencao_correta"]),
        "reformulacao_recupera": _media(agente["reformulacao_recupera"]),
        "lacuna_relaxa": _media(agente["lacuna_relaxa"]),
        "falso_nao_encontrado": _media(agente["falso_nao_encontrado"]),
        "precisao_abstencao": (
            agente["abstencoes_corretas"] / agente["abstencoes"] if agente["abstencoes"] else 0.0
        ),
        "primeira_lexical": _media(agente["primeira_lexical"]),
        "primeira_semantica": _media(agente["primeira_semantica"]),
        "primeira_metadados": _media(agente["primeira_metadados"]),
        "hnsw_nos_camada_1": float(camadas[1] if len(camadas) > 1 else 0),
        "hnsw_nos_camada_2": float(camadas[2] if len(camadas) > 2 else 0),
        "hnsw_grau_medio": float(retrato["grau_medio_camada_0"]),
    }
    linha.update(_chunking(chunks, bm25, texto, hibrido, consultas))
    linha["_n_lex"] = n_lex
    linha["_n_sem"] = n_sem
    if seed == 0:
        exemplo["retrato"] = retrato
        exemplo["chunks_pag"] = [ch.id for ch in sorted(chunks, key=lambda c: c.indice) if ch.doc_id == "pag-4417"]
        exemplo["n_chunks_longo"] = sum(1 for ch in chunks if ch.doc_id == "aviso-longo")
    extras = {
        "margem": {k: list(v) for k, v in margem.items()},
        "exemplo": exemplo,
        "n_lex": n_lex,
        "n_sem": n_sem,
    }
    return linha, extras


def _resumo(linhas: list[dict[str, Any]], chave: str) -> dict[str, float]:
    vals = [float(linha[chave]) for linha in linhas]
    return {
        "media": round(statistics.fmean(vals), 4),
        "desvio_amostral": round(statistics.stdev(vals), 4) if len(vals) > 1 else 0.0,
        "min": min(vals),
        "max": max(vals),
    }


def _margem(coletado: list[dict[str, list[float]]]) -> dict[str, float]:
    def plano(chave: str) -> list[float]:
        return [v for item in coletado for v in item[chave]]

    lex = plano("bm25_lexical")
    ruido_bm = plano("bm25_sem_resposta")
    sem = plano("cosseno_semantica")
    ruido_cos = plano("cosseno_sem_resposta")
    ref_cos = plano("cosseno_reformulacao_primeira")
    ref_bm = plano("bm25_reformulacao_primeira")
    return {
        "bm25_lexical_min": round(min(lex), 4),
        "bm25_sem_resposta_max": round(max(ruido_bm), 4),
        "bm25_reformulacao_primeira_max": round(max(ref_bm), 4),
        "cosseno_semantica_min": round(min(sem), 4),
        "cosseno_sem_resposta_max": round(max(ruido_cos), 4),
        "cosseno_reformulacao_primeira_max": round(max(ref_cos), 4),
    }


def medir(seeds: list[int] | None = None) -> dict[str, Any]:
    seeds = list(SEEDS if seeds is None else seeds)
    mods = _carregar()
    texto, corpus, bm25_mod, denso_mod, hibrido = mods
    lista = corpus.consultas()
    linhas = []
    margens = []
    exemplos: dict[str, Any] = {}
    for seed in seeds:
        linha, extra = avaliar(seed, lista, mods)
        margens.append(extra["margem"])
        if extra["exemplo"]:
            exemplos[str(seed)] = extra["exemplo"]
        linha.pop("_n_lex")
        linha.pop("_n_sem")
        linhas.append(linha)
    familias: dict[str, int] = {}
    for consulta in lista:
        familias[consulta["familia"]] = familias.get(consulta["familia"], 0) + 1
    chaves = [chave for chave in linhas[0] if chave != "seed"]
    margem = _margem(margens)
    return {
        "simulacao": True,
        "llm_real": "nao_calibrado",
        "embeddings_neurais": "nao_calibrado",
        "reranker_colbert": "nao_calibrado",
        "cross_encoder": "nao_calibrado",
        "latencia_relogio": "nao_calibrado",
        "latencia_banco_vetorial_producao": "nao_calibrado",
        "dominio": "runbook_engenharia_de_software",
        "projecao": "conceitos_e_trigramas_deterministicos",
        "k1": bm25_mod.K1,
        "b": bm25_mod.B,
        "k_rrf": hibrido.K_RRF,
        "corte_rrf": hibrido.CORTE_RRF,
        "k_recall": K,
        "tau_bm25": hibrido.TAU_BM25,
        "tau_cosseno": hibrido.TAU_COSSENO,
        "dim_denso": denso_mod.DIM,
        "n_char": denso_mod.N_CHAR,
        "peso_char": denso_mod.PESO_CHAR,
        "hnsw_m": denso_mod.M_GRAFO,
        "hnsw_ef_busca": denso_mod.EF_BUSCA,
        "hnsw_nivel_max": denso_mod.NIVEL_MAX,
        "hnsw_construcao": "knn_exato_simetrico_por_camada",
        "fatia_max": corpus.FATIA_MAX,
        "sobreposicao": corpus.SOBREPOSICAO,
        "n_seeds": len(seeds),
        "seeds": seeds,
        "n_consultas": len(lista),
        "n_por_familia": familias,
        "margem": margem,
        "exemplo": exemplos,
        "por_seed": linhas,
        **{chave: _resumo(linhas, chave) for chave in chaves},
    }


def main() -> None:
    payload = medir()
    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    SAIDA.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    chaves = (
        "lexical_bm25_recall_em_5",
        "lexical_denso_recall_em_5",
        "lexical_rrf_recall_em_5",
        "lexical_bm25_mrr",
        "lexical_denso_mrr",
        "lexical_denso_posto",
        "lexical_rrf_mrr",
        "semantica_bm25_recall_em_5",
        "semantica_denso_recall_em_5",
        "semantica_rrf_recall_em_5",
        "semantica_bm25_mrr",
        "semantica_denso_mrr",
        "semantica_rrf_mrr",
        "macro_lex_sem_bm25_recall_em_5",
        "macro_lex_sem_denso_recall_em_5",
        "macro_lex_sem_rrf_recall_em_5",
        "macro_lex_sem_bm25_mrr",
        "macro_lex_sem_denso_mrr",
        "macro_lex_sem_rrf_mrr",
        "metadados_rrf_pre_recall_em_5",
        "metadados_rrf_pos_recall_em_5",
        "metadados_bm25_pre_recall_em_5",
        "metadados_bm25_pos_recall_em_5",
        "metadados_rrf_pre_mrr",
        "metadados_rrf_pos_mrr",
        "metadados_posto_rrf",
        "metadados_pos_sobreviventes",
        "metadados_pos_precisao_ouro",
        "metadados_pos_vazamento",
        "metadados_posto_igual_n_mais_1",
        "hnsw_concorda_top1_em_5",
        "lexical_hnsw_recall_em_5",
        "semantica_hnsw_recall_em_5",
        "custo_distancias_exata",
        "custo_distancias_hnsw",
        "custo_razao_hnsw_sobre_exata",
        "abstencao_correta",
        "precisao_abstencao",
        "falso_nao_encontrado",
        "reformulacao_recupera",
        "lacuna_relaxa",
        "primeira_lexical",
        "primeira_semantica",
        "primeira_metadados",
        "chunk_codigo_e_recibo_separados",
        "chunks_com_sobreposicao",
        "n_chunks",
        "n_distratores",
        "hnsw_nos_camada_1",
        "hnsw_nos_camada_2",
        "hnsw_grau_medio",
    )
    for chave in chaves:
        item = payload[chave]
        print(f"{chave} {item['media']} ± {item['desvio_amostral']}  min {item['min']} max {item['max']}")
    print("margem", json.dumps(payload["margem"], ensure_ascii=False))
    print("exemplo", json.dumps(payload["exemplo"], ensure_ascii=False)[:4000])
    print(f"JSON → {SAIDA}")


if __name__ == "__main__":
    main()
