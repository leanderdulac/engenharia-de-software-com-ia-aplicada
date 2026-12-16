"""Quinze cenários de entrevista e o gabarito. Offline, só dados.

A técnica correta é um id estável. A tentadora é a escolha que a pergunta
empurra e que o gabarito recusa. Os trechos são a rubrica do verificador:
têm de aparecer na justificativa e no contraexemplo, sem exigir frase idêntica.
"""

from __future__ import annotations

CENARIOS: list[dict] = [
    {
        "id": "transformers",
        "tema": "transformers",
        "enunciado": (
            "Quatrocentas mensagens já rotuladas em quatro classes estáveis. "
            "A saída é a classe, não um texto novo. O p95 tem de ficar abaixo de 15 ms, sem GPU. "
            "Cada texto cabe em trinta palavras e as classes não mudaram no último ano."
        ),
        "opcoes": ["transformer_generativo", "classificador_classico", "rag"],
    },
    {
        "id": "tokenizacao",
        "tema": "tokenização e embeddings",
        "enunciado": (
            "Buscar vinte mil nomes de produto em português e inglês pelo sentido: "
            "«tênis de corrida» deve achar «running shoe». A pergunta não traz código nem SKU."
        ),
        "opcoes": ["casamento_de_tokens", "embedding_semantico", "fine_tuning"],
    },
    {
        "id": "prompt",
        "tema": "prompt",
        "enunciado": (
            "Extrair apólice, data e valor de um e-mail que já está em português, "
            "num JSON de esquema fixo. O modelo de prateleira entende o idioma. "
            "O fato está no e-mail. Não há política interna nova."
        ),
        "opcoes": ["prompt_com_esquema", "fine_tuning", "rag"],
    },
    {
        "id": "rag",
        "tema": "RAG",
        "enunciado": (
            "Dizer se um procedimento está coberto. A regra mora num PDF interno e muda todo mês. "
            "O modelo não pode responder com a versão de outubro quando já é dezembro."
        ),
        "opcoes": ["fine_tuning", "rag", "prompt_com_esquema"],
    },
    {
        "id": "busca",
        "tema": "busca vetorial",
        "enunciado": (
            "Oitenta mil trechos de runbook. A pergunta é «o caixa ficou lento depois do deploy». "
            "Você aceita aproximação. O ambiente prod tem de valer: trecho de staging não serve."
        ),
        "opcoes": ["busca_vetorial_sem_filtro", "indice_com_filtro", "varrer_os_oitenta_mil"],
    },
    {
        "id": "ferramenta",
        "tema": "tool calling e MCP",
        "enunciado": (
            "A resposta precisa do status ao vivo de um pedido. Esse status só existe numa API interna. "
            "O texto do usuário não contém o número."
        ),
        "opcoes": ["rag_no_manual", "ferramenta_mcp", "fine_tuning"],
    },
    {
        "id": "agentes",
        "tema": "agentes",
        "enunciado": (
            "Investigar um incidente: ler o log, consultar o status, comparar com o SLO e só então escrever. "
            "Cada passo pode falhar. Há um teto de passos e de tokens."
        ),
        "opcoes": ["chamada_unica", "agente_unico_com_teto", "tres_agentes_sem_contrato"],
    },
    {
        "id": "multiagente",
        "tema": "memória e multiagentes",
        "enunciado": (
            "Três contratos sobre o mesmo parecer: um escreve, outro confere o número contra a tabela, "
            "outro tenta derrubar a conclusão. O artefato é compartilhado. "
            "O revisor não trata o rascunho como fato."
        ),
        "opcoes": ["um_agente_com_contexto_gigante", "multiagente_com_contrato", "fine_tuning"],
    },
    {
        "id": "fine_tuning",
        "tema": "fine-tuning",
        "enunciado": (
            "As cartas de negativa precisam do tom da seguradora: frase curta, sem jargão inventado. "
            "O fato da cobertura já chega pronto de um retriever. O tom está estável há um ano "
            "e existem pares de carta boa e carta ruim."
        ),
        "opcoes": ["fine_tuning_de_estilo", "rag_do_manual_de_estilo", "quantizar_int4"],
    },
    {
        "id": "destilacao",
        "tema": "alinhamento e destilação",
        "enunciado": (
            "Um modelo grande já prefere a carta certa à carta errada neste domínio estreito. "
            "Você precisa do mesmo comportamento num modelo pequeno, em CPU. "
            "Não há recompensa que um teste automático feche. Há um professor e há pares de preferência."
        ),
        "opcoes": ["rlhf_do_zero_no_pequeno", "destilacao", "prompt_com_esquema"],
    },
    {
        "id": "quantizacao",
        "tema": "quantização",
        "enunciado": (
            "O modelo cabe em INT8. Em INT4, no conjunto de calibração, o código de erro raro troca de rótulo. "
            "O SLO é justamente esse código, não o caso médio."
        ),
        "opcoes": ["int4", "manter_int8_ou_fp16", "fine_tuning"],
    },
    {
        "id": "inferencia",
        "tema": "inferência",
        "enunciado": (
            "O mesmo prefixo de sistema, com dois mil tokens, serve mil usuários. "
            "Cada um gera cerca de quarenta tokens. O prefixo não muda entre pedidos."
        ),
        "opcoes": ["recomputar_o_prefixo", "kv_cache", "tres_agentes_sem_contrato"],
    },
    {
        "id": "multimodal",
        "tema": "multimodal",
        "enunciado": (
            "A foto é um print de uma tabela que o sistema já exporta em CSV. "
            "Alguém propõe um modelo de visão para ler o print e devolver o valor."
        ),
        "opcoes": ["modelo_de_visao", "dado_estruturado", "rag"],
    },
    {
        "id": "evals",
        "tema": "evals",
        "enunciado": (
            "O modelo responde «coberto» com score 0,97 e às vezes está errado. "
            "Existem oitenta casos em que um analista já escreveu a resposta certa."
        ),
        "opcoes": ["confiar_no_score", "conjunto_de_referencia", "fine_tuning"],
    },
    {
        "id": "producao",
        "tema": "produção",
        "enunciado": (
            "O notebook tem latência média boa. O contrato é p95. Há teto de custo por dia. "
            "Quando o modelo não sabe, ele abstem e cai num fluxo humano."
        ),
        "opcoes": ["otimizar_a_media", "envelope_de_producao", "int4"],
    },
]

GABARITO: dict[str, dict] = {
    "transformers": {
        "tecnica": "classificador_classico",
        "tentadora": "transformer_generativo",
        "justificativa": (
            "A saída é uma classe fechada, estável, com teto de latência e sem GPU. "
            "Um classificador clássico cabe. O transformer generativo sobra."
        ),
        "quando_errada": (
            "A escolha erra quando a saída precisa ser texto novo, quando as classes mudam toda semana "
            "ou quando o texto deixa de caber no classificador."
        ),
        "stems_justificativa": ["classe", "latência"],
        "stems_contra": ["texto novo", "classes mudam"],
        "modulo": "M01 e A2",
        "porque_modulo": (
            "O M01 é o lugar em que o modelo pronto não é a primeira ferramenta. "
            "O A2 mostra o custo do bloco que o transformer generativo pagaria à toa."
        ),
    },
    "tokenizacao": {
        "tecnica": "embedding_semantico",
        "tentadora": "casamento_de_tokens",
        "justificativa": (
            "A ponte é de sentido entre idiomas, não de token igual. "
            "Embedding semântico aproxima «tênis» e «running shoe»."
        ),
        "quando_errada": (
            "A escolha erra quando a consulta é um código exato ou um SKU: "
            "o casamento de tokens, ou o BM25, acerta e o embedding cola no quase-código."
        ),
        "stems_justificativa": ["sentido", "idioma"],
        "stems_contra": ["código exato"],
        "modulo": "A1 e a caixa de RAG híbrido",
        "porque_modulo": (
            "O A1 separa token de significado. A caixa de RAG híbrido mediu o quase-código: "
            "o denso erra o id que o lexical acerta."
        ),
    },
    "prompt": {
        "tecnica": "prompt_com_esquema",
        "tentadora": "fine_tuning",
        "justificativa": (
            "O fato já está no e-mail e o esquema não muda. "
            "Um prompt com esquema basta. Fine-tuning não traz esse e-mail."
        ),
        "quando_errada": (
            "A escolha erra quando o fato não está no e-mail e mora numa política que muda, "
            "ou quando o formato quebra toda semana apesar dos exemplos."
        ),
        "stems_justificativa": ["e-mail", "esquema"],
        "stems_contra": ["política que muda"],
        "modulo": "M02",
        "porque_modulo": (
            "O M02 é a integração com o modelo de prateleira: o contrato da chamada, "
            "não um treino novo."
        ),
    },
    "rag": {
        "tecnica": "rag",
        "tentadora": "fine_tuning",
        "justificativa": (
            "A regra muda todo mês e vive fora do peso. RAG busca a versão deste mês. "
            "Fine-tuning gravaria outubro no modelo."
        ),
        "quando_errada": (
            "A escolha erra quando a tarefa é só o tom da carta e o fato já veio de outro sistema, "
            "ou quando o corpus é tão ruidoso que o retriever erra mais do que ajuda e o certo é abster."
        ),
        "stems_justificativa": ["muda todo mês", "fora do peso"],
        "stems_contra": ["tom da carta", "abster"],
        "modulo": "M01, M09 e a caixa de RAG híbrido",
        "porque_modulo": (
            "O M01 pede buscar antes de gerar. O M09 é o fine-tuning, e é a ferramenta errada "
            "para um fato que muda. A caixa de RAG híbrido mostra a busca falhar e a abstenção."
        ),
    },
    "busca": {
        "tecnica": "indice_com_filtro",
        "tentadora": "busca_vetorial_sem_filtro",
        "justificativa": (
            "A pergunta é semântica e o corpus é grande, então o índice aproxima. "
            "O filtro de ambiente entra junto: staging não pode sobreviver."
        ),
        "quando_errada": (
            "A escolha erra quando o corpus cabe numa varredura exata, "
            "ou quando a consulta é um identificador e não uma frase."
        ),
        "stems_justificativa": ["filtro", "ambiente"],
        "stems_contra": ["varredura exata", "identificador"],
        "modulo": "caixa de RAG híbrido",
        "porque_modulo": (
            "A caixa mediu o pós-filtro: o ouro sai do top e a lista volta vazia. "
            "Índice sem filtro é a tentação que aquela medição recusa."
        ),
    },
    "ferramenta": {
        "tecnica": "ferramenta_mcp",
        "tentadora": "rag_no_manual",
        "justificativa": (
            "O status está vivo numa API, não num parágrafo. "
            "Ferramenta, aqui via MCP, lê o estado. O manual não tem o pedido de agora."
        ),
        "quando_errada": (
            "A escolha erra quando a pergunta é sobre a política escrita, "
            "ou quando a ferramenta grava e não há allowlist."
        ),
        "stems_justificativa": ["api", "vivo"],
        "stems_contra": ["política escrita", "allowlist"],
        "modulo": "M03",
        "porque_modulo": (
            "O M03 é o MCP: a ferramenta é a ponte com o sistema que já existe, "
            "não um texto indexado."
        ),
    },
    "agentes": {
        "tecnica": "agente_unico_com_teto",
        "tentadora": "chamada_unica",
        "justificativa": (
            "Há vários passos e cada um pode falhar. Um agente único com teto "
            "para quando estoura. Três agentes sem contrato não são este problema."
        ),
        "quando_errada": (
            "A escolha erra quando a tarefa é um campo só de um e-mail: o laço gasta passo sem um segundo fato. "
            "Também erra quando os papéis têm contratos diferentes: aí não é um agente só."
        ),
        "stems_justificativa": ["passos", "teto"],
        "stems_contra": ["campo só", "contratos diferentes"],
        "modulo": "M04 e a caixa harness do zero",
        "porque_modulo": (
            "O M04 monta o agente. A caixa harness do zero mede o teto que faz o laço parar."
        ),
    },
    "multiagente": {
        "tecnica": "multiagente_com_contrato",
        "tentadora": "um_agente_com_contexto_gigante",
        "justificativa": (
            "São três contratos diferentes sobre o mesmo artefato. "
            "Multiagente com contrato separa quem escreve, quem confere o número e quem tenta derrubar."
        ),
        "quando_errada": (
            "A escolha erra quando os papéis ecoam o mesmo contexto: um agente com checklist desvia menos. "
            "Também erra quando o que falta é memória do caso entre dias, não um segundo modelo."
        ),
        "stems_justificativa": ["contratos", "artefato"],
        "stems_contra": ["ecoam", "memória do caso"],
        "modulo": "M04 e a caixa de vários harnesses",
        "porque_modulo": (
            "O M04 separa memória de um turno só. A caixa de vários harnesses mede produtor, "
            "revisor e falsificador com contrato, não um contexto gigante."
        ),
    },
    "fine_tuning": {
        "tecnica": "fine_tuning_de_estilo",
        "tentadora": "rag_do_manual_de_estilo",
        "justificativa": (
            "O fato já vem do retriever. O que falta é o tom estável, e há pares. "
            "Fine-tuning de estilo, no espírito do LoRA, mexe no jeito de escrever sem gravar a tabela."
        ),
        "quando_errada": (
            "A escolha erra quando o fine-tuning passa a gravar a tabela de cobertura que muda todo mês. "
            "Esse fato não é estilo."
        ),
        "stems_justificativa": ["tom", "retriever"],
        "stems_contra": ["tabela de cobertura", "muda todo mês"],
        "modulo": "M09 e A5",
        "porque_modulo": (
            "O M09 é o fine-tuning do tronco. O A5 treina o SFT com LoRA. "
            "Nenhum dos dois é o lugar de memorizar a apólice do mês."
        ),
    },
    "destilacao": {
        "tecnica": "destilacao",
        "tentadora": "rlhf_do_zero_no_pequeno",
        "justificativa": (
            "Existe um professor grande e o aluno é pequeno. Destilação transfere o comportamento. "
            "RLHF do zero no pequeno ignora o professor e não há recompensa verificável."
        ),
        "quando_errada": (
            "A escolha erra quando um teste automático fecha a recompensa: aí o caminho é o RL do A9, não o professor. "
            "Também erra quando não há professor e um prompt resolve."
        ),
        "stems_justificativa": ["professor", "pequeno"],
        "stems_contra": ["recompensa", "prompt resolve"],
        "modulo": "A10, com A8, M09 e A9 só como referência",
        "porque_modulo": (
            "O A10 é a destilação. O DPO já está no cheatsheet do M09 e no treino do A8; "
            "o A9 referencia esse DPO e segue para recompensa verificável. Esta caixa não refaz a conta."
        ),
    },
    "quantizacao": {
        "tecnica": "manter_int8_ou_fp16",
        "tentadora": "int4",
        "justificativa": (
            "INT8 cabe. INT4 troca o rótulo do código raro, e esse código é o SLO. "
            "Manter INT8 ou fp16 protege o tail que o caso médio esconde."
        ),
        "quando_errada": (
            "A escolha erra quando o SLO é o caso médio, o código raro não entra no contrato, "
            "e INT8 já não cabe na máquina."
        ),
        "stems_justificativa": ["int8", "slo"],
        "stems_contra": ["caso médio", "não cabe"],
        "modulo": "A11",
        "porque_modulo": (
            "O A11 mede PTQ INT8 e INT4 nos pesos e separa o que é fake do que cabe. "
            "GPU e vLLM continuam não calibrados lá."
        ),
    },
    "inferencia": {
        "tecnica": "kv_cache",
        "tentadora": "recomputar_o_prefixo",
        "justificativa": (
            "O prefixo é estável e longo, e a geração é curta. "
            "KV cache guarda K e V do prefixo em vez de recomputar a cada token."
        ),
        "quando_errada": (
            "A escolha erra quando cada pedido tem prefixo diferente e gera um token só: o cache não se paga. "
            "Também erra quando um rascunho de speculative decoding discorda quase sempre e o passo aumenta."
        ),
        "stems_justificativa": ["prefixo", "cache"],
        "stems_contra": ["prefixo diferente", "speculative"],
        "modulo": "A11",
        "porque_modulo": (
            "O A11 prova o KV cache no brinquedo e mede use_cache no SmolLM2. "
            "O número de relógio daquele lab não é reescrito aqui. Speculative decoding de GPU fica não calibrado."
        ),
    },
    "multimodal": {
        "tecnica": "dado_estruturado",
        "tentadora": "modelo_de_visao",
        "justificativa": (
            "O dado já existe em CSV. Ler o print com um modelo de visão joga fora a tabela "
            "e paga um erro de leitura que o arquivo não tem."
        ),
        "quando_errada": (
            "A escolha erra quando o dado só existe na imagem, por exemplo um carimbo manuscrito, "
            "e não há CSV nem exportação."
        ),
        "stems_justificativa": ["csv", "tabela"],
        "stems_contra": ["só existe na imagem"],
        "modulo": "M01; não há módulo de multimodal nesta trilha",
        "porque_modulo": (
            "O M01 pede o dado certo antes do modelo. Não há aula de visão nesta trilha: "
            "recusar o modelo de visão, aqui, não cita um módulo que não existe."
        ),
    },
    "evals": {
        "tecnica": "conjunto_de_referencia",
        "tentadora": "confiar_no_score",
        "justificativa": (
            "Há oitenta casos com a resposta do analista. O conjunto de referência "
            "diz se «coberto» está certo. O score 0,97 não diz."
        ),
        "quando_errada": (
            "A escolha erra quando não existe referência e o score é tratado como probabilidade calibrada. "
            "Temperatura mexe no score sem mexer na decisão."
        ),
        "stems_justificativa": ["referência", "analista"],
        "stems_contra": ["não existe referência", "temperatura"],
        "modulo": "A14, M08 e a caixa do pipeline",
        "porque_modulo": (
            "O A14 mede generalização com hold-out, não com a confiança do modelo. "
            "O M08 é o eval do tronco. A caixa do pipeline mostrou o score mexer com a temperatura."
        ),
    },
    "producao": {
        "tecnica": "envelope_de_producao",
        "tentadora": "otimizar_a_media",
        "justificativa": (
            "O contrato é p95, teto de custo e abstenção com queda para um humano. "
            "O envelope de produção cobra os três. A média do notebook não é o contrato."
        ),
        "quando_errada": (
            "A escolha erra num experimento de uma tarde, sem usuário e sem SLO: "
            "aí o envelope é teatro e a métrica certa é a do lab."
        ),
        "stems_justificativa": ["p95", "abstenção"],
        "stems_contra": ["sem slo"],
        "modulo": "A0, M08, módulo 4 e a caixa harness do zero",
        "porque_modulo": (
            "O A0 mede p50 e p95. O M08 é o sistema em produção. "
            "O módulo 4 e a caixa harness do zero colocam o teto que faz o laço parar."
        ),
    },
}


def ids() -> list[str]:
    return [cena["id"] for cena in CENARIOS]
