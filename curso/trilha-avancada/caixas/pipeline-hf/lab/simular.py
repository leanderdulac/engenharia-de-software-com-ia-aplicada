"""Mede o que o pipeline() esconde. Offline, determinístico, só stdlib.

Rode da raiz da trilha:
    python caixas/pipeline-hf/lab/simular.py
Reescreve caixas/pipeline-hf/execucao/medicao.json.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from modelo import PAD_ID, codificar, logits, manual, pipeline, softmax, tokenizar  # noqa: E402

# (texto, rótulo esperado, idioma) — frases curtas, dentro do max_len=8
CURTAS = [
    ("this is good", "POSITIVO", "en"),
    ("great and fast", "POSITIVO", "en"),
    ("excellent, love it", "POSITIVO", "en"),
    ("the best", "POSITIVO", "en"),
    ("easy and happy", "POSITIVO", "en"),
    ("it works", "POSITIVO", "en"),
    ("this is bad", "NEGATIVO", "en"),
    ("terrible and slow", "NEGATIVO", "en"),
    ("broken, worst bug", "NEGATIVO", "en"),
    ("hate this error", "NEGATIVO", "en"),
    ("slow fail", "NEGATIVO", "en"),
    ("not good", "NEGATIVO", "en"),
    ("muito bom", "POSITIVO", "pt"),
    ("ótimo e rápido", "POSITIVO", "pt"),
    ("bom demais", "POSITIVO", "pt"),
    ("funciona perfeitamente", "POSITIVO", "pt"),
    ("adorei o resultado", "POSITIVO", "pt"),
    ("muito ruim", "NEGATIVO", "pt"),
    ("lento e com erro", "NEGATIVO", "pt"),
    ("quebrou tudo de novo", "NEGATIVO", "pt"),
    ("péssimo atendimento", "NEGATIVO", "pt"),
    ("não funciona nada", "NEGATIVO", "pt"),
]

# Frases longas: o sentimento decisivo está DEPOIS do token 8.
# O pipeline trunca em silêncio e classifica só o começo.
LONGAS = [
    ("the start was good and fast and easy but then it broke terrible worst", "NEGATIVO"),
    ("it was slow and bad and broken at first but now excellent great best", "POSITIVO"),
    ("good good good good good good good good terrible terrible terrible", "NEGATIVO"),
    ("bad bad bad bad bad bad bad bad excellent excellent excellent", "POSITIVO"),
]


def medir() -> dict:
    # 1. Pipeline vs manual: mesmo caminho, a saída tem de concordar sempre.
    concordancia = sum(
        pipeline(t)[0]["label"] == manual(t, max_len=8)["label"] for t, _, _ in CURTAS
    ) / len(CURTAS)
    acuracia = sum(pipeline(t)[0]["label"] == esp for t, esp, _ in CURTAS) / len(CURTAS)

    # 2. Truncamento: pipeline (max_len=8) vs manual sem truncar, nas longas.
    trunc = []
    for texto, esperado in LONGAS:
        via_pipeline = pipeline(texto)[0]["label"]
        via_manual = manual(texto)["label"]
        trunc.append({
            "esperado": esperado,
            "pipeline_maxlen8": via_pipeline,
            "manual_sem_truncar": via_manual,
            "pipeline_errou": via_pipeline != esperado,
            "manual_acertou": via_manual == esperado,
            "tokens_total": len(tokenizar(texto)),
            "tokens_descartados": manual(texto, max_len=8)["truncados"],
        })

    # 3. Padding em lote: com máscara, o resultado não pode mudar.
    textos = [t for t, _, _ in CURTAS[:6]]
    codigos = [codificar(tokenizar(t))[0] for t in textos]
    maior = max(len(c) for c in codigos)
    diferenca_max = 0.0
    for ids in codigos:
        sozinho = softmax(logits(ids))
        padded = ids + [PAD_ID] * (maior - len(ids))
        mascara = [1] * len(ids) + [0] * (maior - len(ids))
        em_lote = softmax(logits(padded, mascara))
        diferenca_max = max(diferenca_max, abs(sozinho[1] - em_lote[1]))

    # 4. Temperatura mexe na confiança, não no argmax (ponte com o M01).
    temperaturas = {}
    for temp in (0.5, 1.0, 2.0):
        scores = [manual(t, temperatura=temp)["score"] for t, _, _ in CURTAS]
        rotulos = [manual(t, temperatura=temp)["label"] for t, _, _ in CURTAS]
        temperaturas[str(temp)] = {
            "score_medio": round(sum(scores) / len(scores), 4),
            "rotulos": rotulos,
        }
    argmax_estavel = (
        temperaturas["0.5"]["rotulos"] == temperaturas["1.0"]["rotulos"]
        == temperaturas["2.0"]["rotulos"]
    )

    # 5. [UNK] por idioma: o vocabulário do brinquedo é majoritariamente EN.
    unk_por_idioma = {}
    for idioma in ("en", "pt"):
        frases = [t for t, _, lang in CURTAS if lang == idioma]
        total_tokens = sum(len(tokenizar(t)) for t in frases)
        total_unk = sum(manual(t)["unk"] for t in frases)
        acertos = sum(
            pipeline(t)[0]["label"] == esp for t, esp, lang in CURTAS if lang == idioma
        )
        unk_por_idioma[idioma] = {
            "frases": len(frases),
            "tokens": total_tokens,
            "unk": total_unk,
            "taxa_unk": round(total_unk / total_tokens, 4),
            "acuracia_pipeline": round(acertos / len(frases), 4),
        }

    return {
        "caixa": "pipeline-hf-por-dentro",
        "modelo": "brinquedo léxico binário, sem Transformer, sem download",
        "frases_curtas": len(CURTAS),
        "concordancia_pipeline_manual": concordancia,
        "acuracia_pipeline_curtas": round(acuracia, 4),
        "truncamento": {
            "max_len_pipeline": 8,
            "casos": trunc,
            "pipeline_errou_em": sum(c["pipeline_errou"] for c in trunc),
            "manual_acertou_em": sum(c["manual_acertou"] for c in trunc),
            "de": len(trunc),
        },
        "padding": {
            "lote": len(textos),
            "diferenca_max_prob_positivo": diferenca_max,
        },
        "temperatura": {
            "score_medio_por_temperatura": {
                t: v["score_medio"] for t, v in temperaturas.items()
            },
            "argmax_estavel": argmax_estavel,
        },
        "unk_por_idioma": unk_por_idioma,
        "nao_calibrado": [
            "llm_real",
            "transformers_hf_real",
            "tokenizer_bpe_real",
            "latencia_relogio",
            "acuracia_em_dado_real",
        ],
    }


if __name__ == "__main__":
    resultado = medir()
    destino = Path(__file__).parent.parent / "execucao" / "medicao.json"
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(json.dumps(resultado, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(resultado, ensure_ascii=False, indent=2))
