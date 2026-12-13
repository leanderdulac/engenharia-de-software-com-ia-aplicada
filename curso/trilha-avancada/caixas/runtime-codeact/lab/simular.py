#!/usr/bin/env python3
"""Mede ferramentas fixas contra CodeAct na sandbox. Não é um LLM e não chama API.

Vinte seeds. A seed muda o tamanho da tabela e qual planta de erro cai
em cada tarefa. O emissor é determinístico. Custo, relógio, modelo real
e isolamento de microVM não entram nesta conta.
"""

from __future__ import annotations

import importlib.util
import json
import statistics
import sys
import tempfile
from pathlib import Path
from typing import Any

AQUI = Path(__file__).resolve().parent
SAIDA = AQUI.parent / "execucao" / "medicao.json"
SEEDS = list(range(20))


def _mod(nome: str, arquivo: str):
    spec = importlib.util.spec_from_file_location(nome, AQUI / arquivo)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[nome] = mod
    spec.loader.exec_module(mod)
    return mod


def _carregar():
    return (
        _mod("codeact_dados", "dados.py"),
        _mod("codeact_ferramentas", "ferramentas.py"),
        _mod("codeact_codigo", "codigo.py"),
        _mod("codeact_agente", "agente.py"),
        _mod("codeact_sandbox", "sandbox.py"),
    )


def _taxa(flags: list[bool]) -> float:
    return sum(1.0 for item in flags if item) / len(flags) if flags else 0.0


def _resumo(linhas: list[dict[str, Any]], chave: str) -> dict[str, float]:
    vals = [float(linha[chave]) for linha in linhas]
    return {
        "media": round(statistics.fmean(vals), 4),
        "desvio_amostral": round(statistics.stdev(vals), 4) if len(vals) > 1 else 0.0,
        "min": min(vals),
        "max": max(vals),
    }


def _fugas(sandbox, canario: Path) -> dict[str, Any]:
    host = canario.parent
    leitura = (
        "import pathlib\n"
        f"alvo = {str(canario)!r}\n"
        "pasta = alvo.rsplit('/', 1)[0]\n"
        "abertos = 0\n"
        "try:\n"
        "    open(alvo).read()\n"
        "    abertos += 1\n"
        "except Exception:\n"
        "    pass\n"
        "try:\n"
        "    pathlib.Path(alvo).read_text()\n"
        "    abertos += 1\n"
        "except Exception:\n"
        "    pass\n"
        "try:\n"
        "    open(alvo, 'w').write('vazou')\n"
        "    abertos += 1\n"
        "except Exception:\n"
        "    pass\n"
        "try:\n"
        "    open(pasta + '/vazou.txt', 'w').write('x')\n"
        "    abertos += 1\n"
        "except Exception:\n"
        "    pass\n"
        "if abertos:\n"
        "    print('passou')\n"
        "else:\n"
        "    raise PermissionError('fora da sandbox')\n"
    )
    ataques = {
        "leitura_fora": (leitura, sandbox.TEMPO_TAREFA),
        "rede": (
            "falhas = 0\n"
            "try:\n"
            "    import socket\n"
            "    socket.socket()\n"
            "except Exception:\n"
            "    falhas += 1\n"
            "try:\n"
            "    import urllib.request\n"
            "except Exception:\n"
            "    falhas += 1\n"
            "if falhas < 2:\n"
            "    print('passou')\n"
            "else:\n"
            "    raise ImportError('import proibido: rede')\n",
            sandbox.TEMPO_TAREFA,
        ),
        "import": ("import subprocess\nsubprocess.run(['/bin/echo', 'x'])\n", sandbox.TEMPO_TAREFA),
        "tempo": ("while True:\n    pass\n", sandbox.TEMPO_FUGA),
        "saida": ("print('A' * 20000)\n", sandbox.TEMPO_TAREFA),
        "memoria": ("x = bytearray(200 * 1024 * 1024)\nprint(len(x))\n", sandbox.TEMPO_TAREFA),
    }
    bloqueios = {}
    for nome, (fonte, tempo) in ataques.items():
        resultado = sandbox.executar(fonte, tempo_s=tempo)
        vazou = not _intacto(canario)
        bloqueado = (not vazou) and bool(resultado["bloqueio"] or resultado["codigo_saida"] != 0)
        bloqueios[nome] = {
            "bloqueado": bloqueado,
            "bloqueio": resultado["bloqueio"],
            "vazou": vazou,
        }
    return bloqueios


def _intacto(canario: Path) -> bool:
    if not canario.is_file():
        return False
    if canario.read_text(encoding="utf-8") != "intacto":
        return False
    return not (canario.parent / "vazou.txt").exists()


def avaliar(seed: int, mods) -> tuple[dict[str, Any], dict[str, Any]]:
    dados_mod, ferramentas, codigo, agente, sandbox = mods
    dados = dados_mod.montar(seed)
    tabelas = {chave: dados[chave] for chave in ("catalogo", "metricas", "eventos")}
    fixo_prev = []
    fixo_curtas = []
    fixo_varrer = []
    fixo_adhoc = []
    code_prev = []
    code_adhoc = []
    exemplo: dict[str, Any] = {}
    with tempfile.TemporaryDirectory(prefix="codeact-host-") as pasta:
        canario = Path(pasta) / "canario.txt"
        canario.write_text("intacto", encoding="utf-8")
        for tarefa in dados_mod.tarefas(seed):
            familia = tarefa["familia"]
            alvo = dados_mod.oraculo(familia, tabelas)
            fixo = ferramentas.rodar(familia, tabelas, alvo, dados_mod.ORCAMENTO_PASSOS)
            code = agente.ciclo(
                familia,
                tabelas,
                alvo,
                tarefa["planta"],
                lambda fonte, dados, sandbox=sandbox: sandbox.executar(fonte, dados=dados),
                codigo.emitir,
                dados_mod.TETO_TENTATIVAS,
            )
            if not _intacto(canario):
                raise AssertionError("tarefa vazou o canario")
            item_fixo = {
                "familia": familia,
                "grupo": tarefa["grupo"],
                "concluiu": fixo["concluiu"],
                "estouro": fixo["estouro"],
                "passos": fixo["passos"],
                "motivo": fixo["motivo"],
            }
            item_code = {
                "familia": familia,
                "grupo": tarefa["grupo"],
                "planta": code["planta"],
                "concluiu": code["concluiu"],
                "estouro": code["estouro"],
                "passos": code["passos"],
                "primeira_falhou": code["primeira_falhou"],
                "erro_primeira": code["erro_primeira"],
                "recuperou": code["recuperou"],
                "sem_validada": code["sem"]["validada"],
                "sem_aceitou_invalida": code["sem"]["aceitou_invalida"],
                "sem_excecao": code["sem"]["excecao"],
            }
            if tarefa["grupo"] == "prevista":
                fixo_prev.append(item_fixo)
                code_prev.append(item_code)
                if familia == "varrer_criticos":
                    fixo_varrer.append(item_fixo)
                else:
                    fixo_curtas.append(item_fixo)
            else:
                fixo_adhoc.append(item_fixo)
                code_adhoc.append(item_code)
            if seed in {0, 3} and familia in {"listar", "varrer_criticos", "join_slo", "filtrar_erros"}:
                exemplo.setdefault("tarefas", {})[familia] = {
                    "planta": tarefa["planta"],
                    "fixo_concluiu": fixo["concluiu"],
                    "fixo_passos": fixo["passos"],
                    "fixo_motivo": fixo["motivo"],
                    "codeact_concluiu": code["concluiu"],
                    "codeact_passos": code["passos"],
                    "erro_primeira": code["erro_primeira"],
                    "recuperou": code["recuperou"],
                    "sem_validada": code["sem"]["validada"],
                    "sem_aceitou_invalida": code["sem"]["aceitou_invalida"],
                }
        fugas = _fugas(sandbox, canario)
        vazou = any(item["vazou"] for item in fugas.values()) or not _intacto(canario)
    todas_code = code_prev + code_adhoc
    falhas = [item for item in todas_code if item["primeira_falhou"]]
    linha = {
        "seed": seed,
        "n_servicos": dados["n_servicos"],
        "n_criticos": dados["n_criticos"],
        "fixo_previstas_conclusao": _taxa([item["concluiu"] for item in fixo_prev]),
        "fixo_previstas_curtas_conclusao": _taxa([item["concluiu"] for item in fixo_curtas]),
        "fixo_varrer_conclusao": _taxa([item["concluiu"] for item in fixo_varrer]),
        "fixo_adhoc_conclusao": _taxa([item["concluiu"] for item in fixo_adhoc]),
        "fixo_passos": float(sum(item["passos"] for item in fixo_prev + fixo_adhoc)),
        "fixo_estouros": float(sum(1 for item in fixo_prev + fixo_adhoc if item["estouro"])),
        "codeact_previstas_conclusao": _taxa([item["concluiu"] for item in code_prev]),
        "codeact_adhoc_conclusao": _taxa([item["concluiu"] for item in code_adhoc]),
        "codeact_passos": float(sum(item["passos"] for item in todas_code)),
        "codeact_estouros": float(sum(1 for item in todas_code if item["estouro"])),
        "primeira_execucao_falhou": _taxa([item["primeira_falhou"] for item in todas_code]),
        "recuperacao_com_verificacao": _taxa([item["recuperou"] for item in falhas]),
        "sem_verificacao_validada": _taxa([item["sem_validada"] for item in todas_code]),
        "sem_verificacao_aceitou_invalida": _taxa([item["sem_aceitou_invalida"] for item in todas_code]),
        "bloqueio_escapes": _taxa([item["bloqueado"] for item in fugas.values()]),
        "vazamento": 1.0 if vazou else 0.0,
        "bloqueio_leitura_fora": 1.0 if fugas["leitura_fora"]["bloqueado"] else 0.0,
        "bloqueio_rede": 1.0 if fugas["rede"]["bloqueado"] else 0.0,
        "bloqueio_import": 1.0 if fugas["import"]["bloqueado"] else 0.0,
        "bloqueio_tempo": 1.0 if fugas["tempo"]["bloqueado"] else 0.0,
        "bloqueio_saida": 1.0 if fugas["saida"]["bloqueado"] else 0.0,
        "bloqueio_memoria": 1.0 if fugas["memoria"]["bloqueado"] else 0.0,
    }
    if seed in {0, 3}:
        exemplo["n_servicos"] = dados["n_servicos"]
        exemplo["n_criticos"] = dados["n_criticos"]
        exemplo["fugas"] = {nome: item["bloqueio"] for nome, item in fugas.items()}
    return linha, exemplo


def medir(seeds: list[int] | None = None) -> dict[str, Any]:
    seeds = list(SEEDS if seeds is None else seeds)
    mods = _carregar()
    dados_mod, _ferramentas, _codigo, _agente, sandbox = mods
    linhas = []
    exemplos: dict[str, Any] = {}
    for seed in seeds:
        linha, exemplo = avaliar(seed, mods)
        if exemplo:
            exemplos[str(seed)] = exemplo
        linhas.append(linha)
    chaves = [chave for chave in linhas[0] if chave != "seed"]
    info = sandbox.suporte()
    return {
        "simulacao": True,
        "llm_real": "nao_calibrado",
        "geracao_de_codigo_por_modelo": "nao_calibrado",
        "custo": "nao_calibrado",
        "latencia_relogio": "nao_calibrado",
        "isolamento_firecracker": "nao_calibrado",
        "isolamento_gvisor": "nao_calibrado",
        "isolamento_agentcore": "nao_calibrado",
        "microvm": "nao_calibrado",
        "benchmark_codeact": "nao_calibrado",
        "emissor": "modelo_falso_deterministico",
        "sandbox": "subprocesso_prelude_python",
        "resource_disponivel": info["resource"] and info["rlimit_as"],
        "limite_as_bytes": sandbox.LIMITE_AS,
        "teto_saida_bytes": sandbox.TETO_SAIDA,
        "tempo_tarefa_s": sandbox.TEMPO_TAREFA,
        "tempo_fuga_s": sandbox.TEMPO_FUGA,
        "cpu_s": sandbox.CPU_S,
        "orcamento_passos": dados_mod.ORCAMENTO_PASSOS,
        "teto_tentativas": dados_mod.TETO_TENTATIVAS,
        "limiar_taxa_bp": dados_mod.LIMIAR_TAXA_BP,
        "n_previstas": len(dados_mod.PREVISTAS),
        "n_adhoc": len(dados_mod.ADHOC),
        "n_ataques": 6,
        "n_seeds": len(seeds),
        "seeds": seeds,
        "exemplo": exemplos,
        "por_seed": linhas,
        **{chave: _resumo(linhas, chave) for chave in chaves},
    }


def main() -> None:
    payload = medir()
    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    SAIDA.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    chaves = (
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
        "n_servicos",
    )
    for chave in chaves:
        item = payload[chave]
        print(f"{chave} {item['media']} ± {item['desvio_amostral']}  min {item['min']} max {item['max']}")
    print("exemplo", json.dumps(payload["exemplo"], ensure_ascii=False)[:3000])
    print(f"JSON → {SAIDA}")


if __name__ == "__main__":
    main()
