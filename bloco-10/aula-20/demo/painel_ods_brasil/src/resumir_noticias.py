"""
O lote: resume as notícias da coleta e grava data/processed/resumos.json. Painel ODS Brasil, v17 (Aula 19).

POR QUE À PARTE — a mesma regra da coleta (Aulas 7 e 10) e do download do modelo (Aula 16):
  · CUSTA: uma chamada ao modelo por notícia (16, com o boletim). Medido: ~1,5 min com a API gratuita sem raciocínio e
    ~6 min com o modelo local. Isso não cabe num pedido de quem abriu uma página;
  · o PAINEL só lê o arquivo — por isso a página 📝 funciona no Community Cloud, onde não há API nem modelo;
  · o arquivo É VERSIONADO, como data/processed/noticias.csv: é derivado de texto público (CC BY 3.0 BR), e cada resumo
    guarda quem o escreveu.

NÃO PAGA DUAS VEZES: se uma notícia já foi resumida com o mesmo texto, as mesmas instruções e o mesmo motor, o lote
reaproveita ("Cache frequently used queries" [Caelen, p299]). Só o que é novo vai ao modelo. Uma conta sem créditos no
OpenRouter tem 50 pedidos gratuitos por dia, segundo a documentação deles: três rodadas inteiras e acabou.

QUEM JUNTA O BOLETIM:
  · com a API, um modelo, sobre os resumos — a etapa "reduce" [Auffarth, p130];
  · com o modelo local, o Python: pedido para juntar, o modelo pequeno entrou em repetição ("RN, CE, PB, AL, BA…") e citou
    0 dos 15 assuntos. E o modelo local lê só o começo de cada notícia: inteira, ele trocava os números de lugar
    ("de 80 para 80 dias") e levava 44 s por notícia; lendo 150 palavras, ~22 s e bem menos erros (e menos fatos).

Rodar (da pasta painel_ods_brasil/, com o ambiente de requirements-api.txt):
    python -m src.resumir_noticias                  com a API gratuita (precisa da chave: OPENROUTER_API_KEY ou .env)
    python -m src.resumir_noticias --motor local    com o modelo local (precisa do modelo: python -m src.baixar_modelo)
    python -m src.resumir_noticias --quantas 3      só as 3 primeiras — para testar
"""

import argparse
import json
import time
from datetime import datetime

from src.motores_conversa import MotorIndisponivel, responder_api, responder_local
from src.resumo import (ARQ_RESUMOS, boletim_pelo_modelo, boletim_pelo_python, carregar_materias, carregar_resumos,
                        chave_do_resumo, primeiras_frases, resumir)

LIDE_DO_LOCAL = 150      # o modelo local lê só as primeiras 150 palavras de cada notícia (ver acima)
TOKENS_DO_LOCAL = 120


def montar_motor(motor: str):
    """Devolve responder(mensagens) e o que o modelo lê de cada notícia."""
    if motor == "api":
        return (lambda mensagens: responder_api(mensagens, pensar=False, aceitar_cortada=False)), (lambda texto: texto)
    from src.analisador_llm import carregar_motor        # só aqui: sem a importação, o lote da API não pede torch
    print("Carregando o modelo local…", flush=True)
    carregado = carregar_motor()
    return ((lambda mensagens: responder_local(mensagens, carregado, max_novos=TOKENS_DO_LOCAL)),
            (lambda texto: primeiras_frases(texto, LIDE_DO_LOCAL)))


def rodar(motor: str, quantas: int | None = None) -> dict:
    materias = carregar_materias()
    if not materias:
        raise SystemExit("Nenhuma notícia. Rode antes: python -m src.coleta_web")
    if quantas:
        materias = materias[:quantas]
    responder, o_que_ler = montar_motor(motor)
    anteriores = {m["chave"]: m for m in carregar_resumos().get("materias", [])}
    resumos, chamadas, relogio = [], 0, time.perf_counter()
    for m in materias:
        entrada = o_que_ler(m["texto"])
        chave = chave_do_resumo(entrada, motor)
        if chave in anteriores:
            r = anteriores[chave]
            print(f"#{m['id']:>2} já resumida · {m['titulo'][:60]}", flush=True)
        else:
            r = resumir(entrada, responder)
            r["chave"] = chave
            chamadas += 1
            marca = " ⚠️ conferir" if r["alarme"] else ""
            print(f"#{m['id']:>2} {r['segundos']:>5.1f} s · {r['palavras_resumo']:>3} palavras{marca} · {m['titulo'][:60]}", flush=True)
        resumos.append({"id": m["id"], "titulo": m["titulo"], "secao": m["secao"], "publicado_em": m["publicado_em"],
                        "url": m["url"], **{k: v for k, v in r.items() if k not in ("id", "titulo", "secao", "publicado_em", "url")}})
    boletim_python = boletim_pelo_python(resumos)
    boletim_modelo = None
    if motor == "api":
        chamadas += 1
        boletim_modelo = boletim_pelo_modelo(resumos, responder)["resposta"]
    saida = {"gerado_em": datetime.now().strftime("%d/%m/%Y %H:%M"), "motor": motor, "chamadas": chamadas,
             "segundos": round(time.perf_counter() - relogio), "materias": resumos, "boletim_python": boletim_python,
             "boletim_modelo": boletim_modelo}
    ARQ_RESUMOS.write_text(json.dumps(saida, ensure_ascii=False, indent=1), encoding="utf-8")
    return saida


if __name__ == "__main__":
    opcoes = argparse.ArgumentParser(description="Resume as notícias da coleta e grava data/processed/resumos.json.")
    opcoes.add_argument("--motor", choices=["api", "local"], default="api")
    opcoes.add_argument("--quantas", type=int, default=None, help="só as N primeiras notícias (para testar)")
    args = opcoes.parse_args()
    try:
        final = rodar(args.motor, args.quantas)
    except MotorIndisponivel as falha:
        raise SystemExit(f"Sem motor: {falha}")
    alarmes = sum(m["alarme"] for m in final["materias"])
    print(f"\n{len(final['materias'])} notícias · {final['chamadas']} chamadas ao modelo · {final['segundos']} s · "
          f"{alarmes} com alarme do conferidor\n-> {ARQ_RESUMOS}")
