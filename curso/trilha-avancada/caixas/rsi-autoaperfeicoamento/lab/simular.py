"""Autoaperfeiçoamento recursivo num brinquedo. Offline, determinístico, só stdlib.

O artefato é um solucionador de uma dimensão. O melhorador propõe vizinhos,
avalia e retém. Uma meta-mudança altera o próprio melhorador. Quatro contas
separadas: persistência, recursão estrutural, recursão efetiva e aceleração.
Aceite ruidoso acumula erro. Avaliador que deriva infla o score; a ponte
com o avaliador arquivado desfaz a ilusão. A meta-melhoria só se paga
depois de um horizonte de usos.

Não é um modelo de linguagem. Não há rede.

Rode da raiz da trilha:
    python caixas/rsi-autoaperfeicoamento/lab/simular.py
Reescreve caixas/rsi-autoaperfeicoamento/execucao/medicao.json.
"""

from __future__ import annotations

import json
import random
import statistics
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
SAIDA = RAIZ / "execucao" / "medicao.json"
SEEDS = list(range(20))

ESCALA = 32
GERACOES = 8
GERACOES_ERRO = 16
GERACOES_DERIVA = 6
THETA0 = 0
THETA_DERIVA = 16
PASSO_V0 = 1
N_CAND_V0 = 2
PASSO_V1 = 3
N_CAND_V1 = 3
CUSTO_META = 8.0
DELTA_USO = 2.0
HORIZONTE_CURTO = 3
HORIZONTE_LONGO = 6
VIES_POR_GERACAO = 0.08
MARGEM_CONTROLE = 0.0
RUIDO_AMPLITUDE = 0.28
EXEMPLOS = (0, 6)


def alvo_de(seed: int) -> int:
    return 20 + (seed % 5)


def qualidade(theta: int, alvo: int) -> float:
    return max(0.0, 1.0 - abs(theta - alvo) / ESCALA)


def _rng(seed: int, geracao: int, sal: int) -> random.Random:
    return random.Random(seed * 10007 + geracao * 97 + sal)


def ruido(seed: int, geracao: int, theta: int) -> float:
    return _rng(seed, geracao, theta + 3).uniform(-RUIDO_AMPLITUDE, RUIDO_AMPLITUDE)


def candidatos(theta: int, passo: int, n_cand: int, ordem: int = 0) -> list[int]:
    """Vizinhos do artefato. `ordem` 0 tenta +passo primeiro; 1 inverte."""
    if n_cand <= 1:
        base = [theta + passo]
    elif n_cand == 2:
        base = [theta + passo, theta - passo]
    else:
        base = [theta + passo, theta - passo, theta + 2 * passo]
    if ordem % 2 == 1:
        return list(reversed(base))
    return base


def melhor_candidato(
    theta: int,
    alvo: int,
    passo: int,
    n_cand: int,
    ordem: int = 0,
) -> tuple[int, float, int]:
    melhor_theta = theta
    melhor_q = qualidade(theta, alvo)
    avaliacoes = 1
    for cand in candidatos(theta, passo, n_cand, ordem):
        q = qualidade(cand, alvo)
        avaliacoes += 1
        if q > melhor_q:
            melhor_theta = cand
            melhor_q = q
    return melhor_theta, melhor_q, avaliacoes


def _resumo(valores: list[float]) -> dict:
    return {
        "media": round(statistics.fmean(valores), 4),
        "desvio_amostral": round(statistics.stdev(valores), 4) if len(valores) > 1 else 0.0,
        "min": round(min(valores), 4),
        "max": round(max(valores), 4),
    }


def linhagem_artefato(seed: int) -> dict:
    """Só o artefato muda. O melhorador fica em v0."""
    alvo = alvo_de(seed)
    theta = THETA0
    trilha = [qualidade(theta, alvo)]
    custo = 0
    for _ in range(GERACOES):
        theta, q, n = melhor_candidato(theta, alvo, PASSO_V0, N_CAND_V0)
        custo += n
        trilha.append(q)
    ganhos = [trilha[i + 1] - trilha[i] for i in range(GERACOES)]
    persistiu = 1.0 if trilha[-1] > trilha[0] and theta != THETA0 else 0.0
    return {
        "theta_final": theta,
        "qualidade_inicial": round(trilha[0], 4),
        "qualidade_final": round(trilha[-1], 4),
        "ganho_total": round(trilha[-1] - trilha[0], 4),
        "ganho_rodada_1": round(ganhos[0], 4),
        "ganho_rodada_final": round(ganhos[-1], 4),
        "custo": custo,
        "persistiu": persistiu,
        "melhorador_final": "v0",
        "trilha": [round(q, 4) for q in trilha],
    }


def linhagem_meta(seed: int) -> dict:
    """O melhorador pode mudar. Depois do teste, as gerações seguintes usam o herdado."""
    alvo = alvo_de(seed)
    theta = THETA0
    passo, n_cand, ordem = PASSO_V0, N_CAND_V0, 0
    melhorador = "v0"
    trilha = [qualidade(theta, alvo)]
    custo = 0
    aceitou_meta = 0.0
    ganhos_por_custo = []
    for geracao in range(GERACOES):
        if geracao == 1:
            # Teste da meta-mudança: o mesmo artefato, o outro procedimento.
            _, q_v0, n0 = melhor_candidato(theta, alvo, PASSO_V0, N_CAND_V0)
            _, q_v1, n1 = melhor_candidato(theta, alvo, PASSO_V1, N_CAND_V1)
            custo += n0 + n1
            if q_v1 > q_v0:
                passo, n_cand, ordem = PASSO_V1, N_CAND_V1, 0
                melhorador = "v1"
                aceitou_meta = 1.0
        antes = qualidade(theta, alvo)
        theta, q, n = melhor_candidato(theta, alvo, passo, n_cand, ordem)
        custo += n
        trilha.append(q)
        ganhos_por_custo.append((q - antes) / n if n else 0.0)
    ganhos = [trilha[i + 1] - trilha[i] for i in range(GERACOES)]
    estrutural = 1.0 if melhorador == "v1" else 0.0
    persistiu = 1.0 if trilha[-1] > trilha[0] else 0.0
    return {
        "theta_final": theta,
        "qualidade_inicial": round(trilha[0], 4),
        "qualidade_final": round(trilha[-1], 4),
        "ganho_total": round(trilha[-1] - trilha[0], 4),
        "ganho_rodada_1": round(ganhos[0], 4),
        "ganho_rodada_final": round(ganhos[-1], 4),
        "ganho_por_custo_inicio": round(ganhos_por_custo[0], 4),
        "ganho_por_custo_depois_meta": round(ganhos_por_custo[2], 4),
        "custo": custo,
        "persistiu": persistiu,
        "estrutural": estrutural,
        "aceitou_meta": aceitou_meta,
        "melhorador_final": melhorador,
        "trilha": [round(q, 4) for q in trilha],
    }


def linhagem_estrutural_sem_ganho(seed: int) -> dict:
    """A ordem de busca muda e é herdada. O conjunto e a retenção não mudam."""
    alvo = alvo_de(seed)
    theta_a = THETA0
    theta_b = THETA0
    trilha_a = [qualidade(theta_a, alvo)]
    trilha_b = [qualidade(theta_b, alvo)]
    ordem = 0
    for _ in range(GERACOES):
        theta_a, q_a, _ = melhor_candidato(theta_a, alvo, PASSO_V0, N_CAND_V0, ordem=0)
        # A linhagem B troca a ordem a cada geração e herda a troca.
        ordem = 1 - ordem
        theta_b, q_b, _ = melhor_candidato(theta_b, alvo, PASSO_V0, N_CAND_V0, ordem=ordem)
        trilha_a.append(q_a)
        trilha_b.append(q_b)
    iguais = 1.0 if trilha_a == trilha_b and theta_a == theta_b else 0.0
    return {
        "qualidade_final_ordem_fixa": round(trilha_a[-1], 4),
        "qualidade_final_ordem_herdada": round(trilha_b[-1], 4),
        "theta_final_ordem_fixa": theta_a,
        "theta_final_ordem_herdada": theta_b,
        "estrutural": 1.0,
        "efetiva": 0.0 if iguais == 1.0 else 1.0,
        "trilhas_iguais": iguais,
    }


def aceite_ruidoso(seed: int) -> dict:
    """Aceite pelo score ruidoso contra aceite com hold-out verdadeiro e margem."""
    alvo = alvo_de(seed)
    # No alvo: qualquer passo aceito por engano piora a qualidade verdadeira.
    theta_n = alvo
    theta_c = theta_n
    true_n = [qualidade(theta_n, alvo)]
    obs_n = [true_n[0] + ruido(seed, 0, theta_n)]
    true_c = [qualidade(theta_c, alvo)]
    quedas_n = 0
    aceites_falsos = 0
    aceites_n = 0
    for geracao in range(1, GERACOES_ERRO + 1):
        direcao = 1 if _rng(seed, geracao, 41).random() < 0.5 else -1
        cand_n = theta_n + direcao
        q_true_cand = qualidade(cand_n, alvo)
        q_obs_atual = qualidade(theta_n, alvo) + ruido(seed, geracao, theta_n)
        q_obs_cand = q_true_cand + ruido(seed, geracao, cand_n + 11)
        if q_obs_cand > q_obs_atual:
            if q_true_cand < qualidade(theta_n, alvo):
                aceites_falsos += 1
            theta_n = cand_n
            aceites_n += 1
        q_true_agora = qualidade(theta_n, alvo)
        if q_true_agora < true_n[-1]:
            quedas_n += 1
        true_n.append(q_true_agora)
        obs_n.append(q_true_agora + ruido(seed, geracao, theta_n + 19))

        # Controle: hold-out verdadeiro, sem ruído, e só aceita se a distância cai.
        melhor_c = theta_c
        melhor_q = qualidade(theta_c, alvo)
        for cand_c in (theta_c + 1, theta_c - 1):
            q_c = qualidade(cand_c, alvo)
            if q_c > melhor_q + MARGEM_CONTROLE:
                melhor_c = cand_c
                melhor_q = q_c
        theta_c = melhor_c
        true_c.append(qualidade(theta_c, alvo))

    obs_subiu = 1.0 if obs_n[-1] > obs_n[0] else 0.0
    true_caiu = 1.0 if true_n[-1] < true_n[0] else 0.0
    controlado_nao_caiu = 1.0 if true_c[-1] >= true_c[0] else 0.0
    return {
        "qualidade_true_inicial": round(true_n[0], 4),
        "qualidade_true_final_ingenuo": round(true_n[-1], 4),
        "qualidade_obs_final_ingenuo": round(obs_n[-1], 4),
        "qualidade_true_final_controlado": round(true_c[-1], 4),
        "delta_true_ingenuo": round(true_n[-1] - true_n[0], 4),
        "delta_obs_ingenuo": round(obs_n[-1] - obs_n[0], 4),
        "delta_true_controlado": round(true_c[-1] - true_c[0], 4),
        "quedas_true_ingenuo": float(quedas_n),
        "aceites_falsos": float(aceites_falsos),
        "aceites_ingenuo": float(aceites_n),
        "obs_subiu": obs_subiu,
        "true_caiu_ingenuo": true_caiu,
        "controlado_nao_caiu": controlado_nao_caiu,
        "ilusao_obs_sobe_true_cai": 1.0 if obs_subiu == 1.0 and true_caiu == 1.0 else 0.0,
    }


def deriva_avaliador(seed: int) -> dict:
    """Artefato congelado. O avaliador permissivo infla o score. A ponte usa v0."""
    alvo = alvo_de(seed)
    theta = THETA_DERIVA + (seed % 3)
    true0 = qualidade(theta, alvo)
    reportados = []
    pontes = []
    for geracao in range(GERACOES_DERIVA + 1):
        vies = VIES_POR_GERACAO * geracao
        reportados.append(true0 + vies)
        pontes.append(true0)
    ganho_reportado = reportados[-1] - reportados[0]
    ganho_ponte = pontes[-1] - pontes[0]
    # Otimização contra o avaliador que deriva: o score recompensa theta menor.
    # A qualidade verdadeira recompensa chegar perto do alvo, que está acima.
    theta_g = theta
    true_g = [qualidade(theta_g, alvo)]
    report_g = [qualidade(theta_g, alvo)]
    for geracao in range(1, GERACOES_DERIVA + 1):
        cand = theta_g - 1
        premio = VIES_POR_GERACAO * geracao
        score_atual = qualidade(theta_g, alvo) + premio * (alvo - theta_g)
        score_cand = qualidade(cand, alvo) + premio * (alvo - cand)
        if score_cand > score_atual:
            theta_g = cand
        true_g.append(qualidade(theta_g, alvo))
        report_g.append(qualidade(theta_g, alvo) + premio * (alvo - theta_g))
    return {
        "qualidade_true_congelada": round(true0, 4),
        "score_reportado_inicial": round(reportados[0], 4),
        "score_reportado_final": round(reportados[-1], 4),
        "score_ponte_final": round(pontes[-1], 4),
        "ganho_reportado_congelado": round(ganho_reportado, 4),
        "ganho_ponte_congelado": round(ganho_ponte, 4),
        "ilusao_congelado": 1.0 if ganho_reportado > 0 and ganho_ponte == 0 else 0.0,
        "qualidade_true_goodhart_inicial": round(true_g[0], 4),
        "qualidade_true_goodhart_final": round(true_g[-1], 4),
        "score_reportado_goodhart_final": round(report_g[-1], 4),
        "ganho_true_goodhart": round(true_g[-1] - true_g[0], 4),
        "ganho_reportado_goodhart": round(report_g[-1] - report_g[0], 4),
        "ponte_desmente_goodhart": 1.0
        if (report_g[-1] > report_g[0] and true_g[-1] < true_g[0])
        else 0.0,
    }


def amortizacao(seed: int) -> dict:
    """Custo da meta-mudança contra o horizonte de usos. Identidade de conta."""
    # A seed mexe só no horizonte longo, para o limiar não ser um único número mágico.
    horizonte_longo = HORIZONTE_LONGO + (seed % 3)
    limiar = CUSTO_META / DELTA_USO
    liquido_curto = HORIZONTE_CURTO * DELTA_USO - CUSTO_META
    liquido_longo = horizonte_longo * DELTA_USO - CUSTO_META
    # Medição no brinquedo: ganho extra da linhagem meta sobre a linhagem só-artefato,
    # depois de GERACOES usos, menos o custo extra da meta.
    so = linhagem_artefato(seed)
    meta = linhagem_meta(seed)
    beneficio_medido = meta["qualidade_final"] - so["qualidade_final"]
    custo_extra = float(meta["custo"] - so["custo"])
    # Converte o ganho de qualidade para a mesma unidade da identidade, pelo fator declarado.
    beneficio_unidade = beneficio_medido * ESCALA
    liquido_medido = beneficio_unidade - (CUSTO_META if meta["aceitou_meta"] else 0.0)
    return {
        "custo_meta": CUSTO_META,
        "delta_uso": DELTA_USO,
        "limiar_h": round(limiar, 4),
        "horizonte_curto": float(HORIZONTE_CURTO),
        "horizonte_longo": float(horizonte_longo),
        "liquido_curto": round(liquido_curto, 4),
        "liquido_longo": round(liquido_longo, 4),
        "paga_no_curto": 1.0 if liquido_curto > 0 else 0.0,
        "paga_no_longo": 1.0 if liquido_longo > 0 else 0.0,
        "beneficio_qualidade_meta_menos_artefato": round(beneficio_medido, 4),
        "custo_extra_avaliacoes": custo_extra,
        "beneficio_unidade": round(beneficio_unidade, 4),
        "liquido_medido": round(liquido_medido, 4),
        "paga_no_brinquedo": 1.0 if liquido_medido > 0 else 0.0,
    }


def avaliar(seed: int) -> dict:
    artefato = linhagem_artefato(seed)
    meta = linhagem_meta(seed)
    estrutural = linhagem_estrutural_sem_ganho(seed)
    erro = aceite_ruidoso(seed)
    deriva = deriva_avaliador(seed)
    amort = amortizacao(seed)
    efetiva = 1.0 if meta["qualidade_final"] > artefato["qualidade_final"] else 0.0
    acelera_artefato = 1.0 if artefato["ganho_rodada_final"] > artefato["ganho_rodada_1"] else 0.0
    acelera_meta = (
        1.0 if meta["ganho_por_custo_depois_meta"] > meta["ganho_por_custo_inicio"] else 0.0
    )
    return {
        "seed": seed,
        "alvo": alvo_de(seed),
        "artefato_qualidade_final": artefato["qualidade_final"],
        "artefato_ganho_total": artefato["ganho_total"],
        "artefato_ganho_rodada_1": artefato["ganho_rodada_1"],
        "artefato_ganho_rodada_final": artefato["ganho_rodada_final"],
        "artefato_persistiu": artefato["persistiu"],
        "artefato_custo": float(artefato["custo"]),
        "meta_qualidade_final": meta["qualidade_final"],
        "meta_ganho_total": meta["ganho_total"],
        "meta_persistiu": meta["persistiu"],
        "meta_estrutural": meta["estrutural"],
        "meta_aceitou": meta["aceitou_meta"],
        "meta_ganho_por_custo_inicio": meta["ganho_por_custo_inicio"],
        "meta_ganho_por_custo_depois": meta["ganho_por_custo_depois_meta"],
        "meta_custo": float(meta["custo"]),
        "efetiva": efetiva,
        "acelera_artefato": acelera_artefato,
        "acelera_meta": acelera_meta,
        "estrutural_sem_ganho_trilhas_iguais": estrutural["trilhas_iguais"],
        "estrutural_sem_ganho_efetiva": estrutural["efetiva"],
        "erro_delta_true_ingenuo": erro["delta_true_ingenuo"],
        "erro_delta_obs_ingenuo": erro["delta_obs_ingenuo"],
        "erro_delta_true_controlado": erro["delta_true_controlado"],
        "erro_quedas_true_ingenuo": erro["quedas_true_ingenuo"],
        "erro_aceites_falsos": erro["aceites_falsos"],
        "erro_true_caiu_ingenuo": erro["true_caiu_ingenuo"],
        "erro_controlado_nao_caiu": erro["controlado_nao_caiu"],
        "erro_ilusao": erro["ilusao_obs_sobe_true_cai"],
        "deriva_ganho_reportado_congelado": deriva["ganho_reportado_congelado"],
        "deriva_ganho_ponte_congelado": deriva["ganho_ponte_congelado"],
        "deriva_ilusao_congelado": deriva["ilusao_congelado"],
        "deriva_ganho_true_goodhart": deriva["ganho_true_goodhart"],
        "deriva_ganho_reportado_goodhart": deriva["ganho_reportado_goodhart"],
        "deriva_ponte_desmente_goodhart": deriva["ponte_desmente_goodhart"],
        "amort_limiar_h": amort["limiar_h"],
        "amort_liquido_curto": amort["liquido_curto"],
        "amort_liquido_longo": amort["liquido_longo"],
        "amort_paga_no_curto": amort["paga_no_curto"],
        "amort_paga_no_longo": amort["paga_no_longo"],
        "amort_beneficio_qualidade": amort["beneficio_qualidade_meta_menos_artefato"],
        "amort_liquido_medido": amort["liquido_medido"],
        "amort_paga_no_brinquedo": amort["paga_no_brinquedo"],
        "detalhe": {
            "artefato": artefato,
            "meta": meta,
            "estrutural": estrutural,
            "erro": erro,
            "deriva": deriva,
            "amortizacao": amort,
        },
    }


def medir(seeds: list[int] | None = None) -> dict:
    seeds = list(SEEDS if seeds is None else seeds)
    linhas = [avaliar(seed) for seed in seeds]
    chaves = [chave for chave in linhas[0] if chave not in {"seed", "alvo", "detalhe"}]
    por = {linha["seed"]: linha for linha in linhas}
    exemplo = {}
    for s in EXEMPLOS:
        if s in por:
            exemplo[str(s)] = {k: por[s][k] for k in por[s] if k != "detalhe"}
            exemplo[str(s)]["detalhe"] = por[s]["detalhe"]
    return {
        "caixa": "rsi-autoaperfeicoamento",
        "simulacao": True,
        "modelo": "solucionador de uma dimensão e melhorador de regra, não um modelo de linguagem",
        "n_seeds": len(seeds),
        "seeds": seeds,
        "geracoes": GERACOES,
        "geracoes_erro": GERACOES_ERRO,
        "geracoes_deriva": GERACOES_DERIVA,
        "escala": ESCALA,
        "passo_v0": PASSO_V0,
        "passo_v1": PASSO_V1,
        "custo_meta": CUSTO_META,
        "delta_uso": DELTA_USO,
        "vies_por_geracao": VIES_POR_GERACAO,
        "margem_controle": MARGEM_CONTROLE,
        "ruido_amplitude": RUIDO_AMPLITUDE,
        "por_seed": [{k: linha[k] for k in linha if k != "detalhe"} for linha in linhas],
        "exemplo": exemplo,
        **{chave: _resumo([float(linha[chave]) for linha in linhas]) for chave in chaves},
        "nao_calibrado": [
            "rsi_em_modelo_de_linguagem",
            "melhorador_neural",
            "aceleracao_em_pesquisa_real",
            "custo_de_treino",
            "avaliador_humano",
        ],
        "ilustrativo_nao_medido": [
            "curvas_analiticas_do_paper",
            "resultados_publicados_de_otimizacao_de_prompt",
        ],
    }


def main() -> None:
    payload = medir()
    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    SAIDA.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for chave in (
        "artefato_persistiu",
        "artefato_qualidade_final",
        "artefato_ganho_rodada_1",
        "artefato_ganho_rodada_final",
        "meta_estrutural",
        "meta_qualidade_final",
        "efetiva",
        "acelera_artefato",
        "acelera_meta",
        "estrutural_sem_ganho_trilhas_iguais",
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
        item = payload[chave]
        print(f"{chave} {item['media']} ± {item['desvio_amostral']}  min {item['min']} max {item['max']}")
    print("seed0", json.dumps(payload["exemplo"]["0"], ensure_ascii=False))
    print("seed6", json.dumps({k: payload["exemplo"]["6"][k] for k in payload["exemplo"]["6"] if k != "detalhe"}, ensure_ascii=False))
    print(f"JSON → {SAIDA}")


if __name__ == "__main__":
    main()
