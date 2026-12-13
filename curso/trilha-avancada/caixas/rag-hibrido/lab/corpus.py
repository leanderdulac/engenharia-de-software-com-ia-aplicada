"""Corpus sintético de runbooks. Domínio inventado desta trilha.

Não é página de terceiros, não é o exemplo do M01 e não é o CS329Z.
Serviço, versão, ambiente e data viajam em todo chunk. A seed só muda
quantos distratores de metadados entram e quais avisos de corredor
acompanham o miolo.
"""

from __future__ import annotations

import random
import sys
from dataclasses import dataclass
from pathlib import Path

_AQUI = Path(__file__).resolve().parent
if str(_AQUI) not in sys.path:
    sys.path.insert(0, str(_AQUI))

FATIA_MAX = 200
SOBREPOSICAO = 40

# Quase-códigos e quase-siglas: o trigrama confunde, o token exato não.
_QUASE_PAG = tuple(f"ERR-PAG-{n}" for n in range(4418, 4423))
_QUASE_SES = tuple(f"ERR-SES-{n:04d}" for n in range(905, 910))
_QUASE_DLQ = tuple(f"DLQ-{n}" for n in range(1, 6))
_QUASE_SLO = ("SLO-P96", "SLO-P94", "SLO-P97", "SLO-P98", "SLO-P93")


def _doc(doc_id, servico, versao, ambiente, data, texto, papel):
    return {
        "id": doc_id,
        "servico": servico,
        "versao": versao,
        "ambiente": ambiente,
        "data": data,
        "texto": texto,
        "papel": papel,
    }


def _quase(doc_id, servico, texto):
    return _doc(doc_id, servico, "v0.1", "staging", "2026-01-01", texto, "quase")


def _fixos():
    docs = [
        _doc(
            "pag-4417",
            "pagamentos",
            "v3.1",
            "prod",
            "2026-03-12",
            "Código ERR-PAG-4417 no serviço de pagamentos.\n\n"
            "O cliente reenviou o pedido e o recibo original não voltou. "
            "Recuse o segundo POST e registre o horário.",
            "ouro",
        ),
        _doc(
            "ses-0904",
            "sessao",
            "v2.4",
            "prod",
            "2026-04-11",
            "Código ERR-SES-0904. O token de sessão passou da expiração. "
            "O login precisa ser feito outra vez.",
            "ouro",
        ),
        _doc(
            "fila-1180",
            "fila-eventos",
            "v3.1",
            "prod",
            "2026-01-15",
            "Código ERR-FILA-1180. A DLQ segurou o tráfego porque o consumer parou. "
            "O backlog da fila passou do limite. Religue o consumer e esvazie a retenção com cuidado.",
            "ouro",
        ),
        _doc(
            "checkout-lento",
            "pagamentos",
            "v3.1",
            "prod",
            "2026-05-02",
            "O checkout apresenta atraso. O p95 do pagamento estourou o limite interno. "
            "Sigla SLO-P95 nesta ficha. Não há código de erro aqui, só a curva de latência.",
            "ouro",
        ),
        _doc(
            "cat-2201",
            "catalogo",
            "v1.8",
            "prod",
            "2026-02-20",
            "Código ERR-CAT-2201. O índice do catálogo devolve item antigo. "
            "Reconstrua o índice antes de abrir o dia.",
            "ouro",
        ),
        _doc(
            "pag-idem-prod",
            "pagamentos",
            "v3.1",
            "prod",
            "2026-05-20",
            "A idempotência da chave de cobrança vale na produção. "
            "Grave a chave antes do POST e devolva a mesma resposta se o cliente repetir.",
            "ouro",
        ),
        _doc(
            "obs-canario",
            "observabilidade",
            "v1.8",
            "prod",
            "2026-06-01",
            "O rollback do canário dispara quando o alerta da versão nova permanece. "
            "Aplique o rollback e confirme que o alerta zerou.",
            "ouro",
        ),
        _doc(
            "estoque-stg",
            "estoque",
            "v2.4",
            "staging",
            "2026-03-03",
            "Runbook de staging do serviço de estoque. A reserva do depósito expira em quinze minutos. "
            "Renove a reserva antes de confirmar a saída.",
            "ouro",
        ),
        _doc(
            "recon-dev",
            "reconciliacao",
            "v1.8",
            "dev",
            "2026-07-07",
            "Runbook de desenvolvimento. A reconciliação do extrato roda de madrugada "
            "e aponta divergência de lançamentos.",
            "ouro",
        ),
        _doc(
            "aviso-longo",
            "interno",
            "v0.0",
            "dev",
            "2026-08-15",
            " ".join(
                [
                    "A lousa do corredor mostra o revezamento do plantão.",
                    "O ramal da sala atende o aviso escrito no quadro.",
                    "A cadeira fica ao lado da janela e do caderno de capa azul.",
                    "O quadro branco não guarda segredo nenhum, só o nome do revezamento.",
                    "Quem chega cedo apaga a lousa e abre a janela do corredor.",
                    "O caderno de capa azul fica na cadeira, nunca no ramal.",
                    "O aviso do quadro troca no fim do revezamento, sem pressa.",
                    "A sala permanece quieta enquanto o plantão escreve na lousa.",
                    "O corredor ganha outro ramal quando a sala fica cheia.",
                    "A janela e a lousa dividem a parede com o quadro branco.",
                ]
                * 2
            ),
            "longo",
        ),
    ]
    grupos = (
        ("quase-pag", "pagamentos", _QUASE_PAG),
        ("quase-ses", "sessao", _QUASE_SES),
        ("quase-dlq", "fila-eventos", _QUASE_DLQ),
        ("quase-slo", "pagamentos", _QUASE_SLO),
    )
    for prefixo, servico, textos in grupos:
        for i, texto in enumerate(textos):
            docs.append(_quase(f"{prefixo}-{i}", servico, texto))
    return docs


def _fillers():
    frases = [
        "O revezamento anotou o ramal novo na lousa da sala.",
        "A cadeira do corredor mudou de lugar ao lado da janela.",
        "O caderno de capa azul ficou em cima do quadro.",
        "O plantão apagou o aviso velho antes do fim do turno da sala.",
        "A janela do corredor ficou aberta e a lousa em branco.",
        "O quadro branco da sala só tem o nome de quem cobre o ramal.",
        "Quem abre a sala cedo deixa o caderno na cadeira.",
        "O aviso curto do corredor não cita sistema nenhum.",
        "A lousa quieta espera o próximo revezamento do plantão.",
        "O ramal da janela é só um número de parede, escrito no quadro.",
    ]
    return [
        _doc(f"filler-{i}", "interno", "v0.0", "dev", "2026-09-01", frase, "filler")
        for i, frase in enumerate(frases)
    ]


FILLERS = _fillers()


def _distrator(prefixo, i, servico, termos):
    return _doc(
        f"{prefixo}-{i}",
        servico,
        "v9.9",
        "staging",
        "2026-08-01",
        " ".join(termos * 2),
        "distrator",
    )


def documentos(seed: int) -> list[dict]:
    n = 3 + (seed % 6)
    docs = list(_fixos())
    for i in range(n):
        docs.append(_distrator("dist-idem", i, "pagamentos", ["idempotência", "chave", "cobrança"]))
        docs.append(_distrator("dist-can", i, "observabilidade", ["rollback", "canário", "alerta"]))
    rng = random.Random(seed)
    extras = rng.sample(FILLERS, 4 + (seed % 5))
    extras.sort(key=lambda d: d["id"])
    docs.extend(extras)
    return docs


@dataclass(frozen=True)
class Chunk:
    id: str
    doc_id: str
    servico: str
    versao: str
    ambiente: str
    data: str
    texto: str
    indice: int
    papel: str


def fatiar(texto: str, max_chars: int = FATIA_MAX, sobreposicao: int = SOBREPOSICAO) -> list[str]:
    """Um parágrafo vira uma passagem. Parágrafo longo é fatiado com sobreposição."""
    paragrafos = [p.strip() for p in texto.split("\n\n") if p.strip()]
    fatias: list[str] = []
    for paragrafo in paragrafos:
        if len(paragrafo) <= max_chars:
            fatias.append(paragrafo)
            continue
        inicio = 0
        while inicio < len(paragrafo):
            fim = min(len(paragrafo), inicio + max_chars)
            pedaco = paragrafo[inicio:fim].strip()
            if pedaco:
                fatias.append(pedaco)
            if fim == len(paragrafo):
                break
            inicio = fim - sobreposicao
    return fatias


def montar(seed: int) -> list[Chunk]:
    chunks: list[Chunk] = []
    for doc in documentos(seed):
        for i, texto in enumerate(fatiar(doc["texto"])):
            chunks.append(
                Chunk(
                    id=f"{doc['id']}#{i}",
                    doc_id=doc["id"],
                    servico=doc["servico"],
                    versao=doc["versao"],
                    ambiente=doc["ambiente"],
                    data=doc["data"],
                    texto=texto,
                    indice=i,
                    papel=doc["papel"],
                )
            )
    return chunks


def consultas() -> list[dict]:
    return [
        {"id": "lex-pag", "familia": "lexical", "texto": "ERR-PAG-4417", "doc_id": "pag-4417"},
        {"id": "lex-ses", "familia": "lexical", "texto": "ERR-SES-0904", "doc_id": "ses-0904"},
        {"id": "lex-dlq", "familia": "lexical", "texto": "DLQ", "doc_id": "fila-1180"},
        {"id": "lex-slo", "familia": "lexical", "texto": "SLO-P95", "doc_id": "checkout-lento"},
        {
            "id": "sem-lentidao",
            "familia": "semantica",
            "texto": "lentidão no estorno",
            "doc_id": "checkout-lento",
        },
        {
            "id": "sem-fila",
            "familia": "semantica",
            "texto": "enfileirar itens represados",
            "doc_id": "fila-1180",
        },
        {"id": "sem-sku", "familia": "semantica", "texto": "sku na busca", "doc_id": "cat-2201"},
        {
            "id": "meta-idem",
            "familia": "metadados",
            "texto": "idempotência da chave de cobrança",
            "doc_id": "pag-idem-prod",
            "filtro": {"servico": "pagamentos", "ambiente": "prod", "versao": "v3.1"},
        },
        {
            "id": "meta-canario",
            "familia": "metadados",
            "texto": "rollback do canário no alerta",
            "doc_id": "obs-canario",
            "filtro": {"servico": "observabilidade", "ambiente": "prod", "versao": "v1.8"},
        },
        {
            "id": "ref-caixa",
            "familia": "reformulacao",
            "texto": "morosidade no caixa",
            "doc_id": "checkout-lento",
        },
        {
            "id": "ref-token",
            "familia": "reformulacao",
            "texto": "salvo-conduto recusado",
            "doc_id": "ses-0904",
        },
        {
            "id": "lac-estoque",
            "familia": "lacuna_metadado",
            "texto": "reserva do depósito",
            "doc_id": "estoque-stg",
            "filtro": {"servico": "estoque", "ambiente": "prod"},
        },
        {
            "id": "lac-extrato",
            "familia": "lacuna_metadado",
            "texto": "reconciliação do extrato",
            "doc_id": "recon-dev",
            "filtro": {"servico": "reconciliacao", "ambiente": "prod"},
        },
        {"id": "gap-quark", "familia": "sem_resposta", "texto": "procedimento do quarkdb zorp-991"},
        {"id": "gap-tele", "familia": "sem_resposta", "texto": "calibrar o telescopio do escritorio"},
        {"id": "gap-tinta", "familia": "sem_resposta", "texto": "contrato da tinta nanquim"},
        {"id": "gap-cobol", "familia": "sem_resposta", "texto": "migrar o cobol-cics da filial"},
        {
            "id": "chunk-codigo",
            "familia": "chunking",
            "texto": "ERR-PAG-4417",
            "doc_id": "pag-4417",
            "marcador": "err-pag-4417",
            "proibe": "recibo",
        },
        {
            "id": "chunk-recibo",
            "familia": "chunking",
            "texto": "recibo original",
            "doc_id": "pag-4417",
            "marcador": "recibo",
            "proibe": "err-pag-4417",
        },
    ]
