"""
O que o assistente de conversa SABE — os fatos que o painel calcula. Painel ODS Brasil, v15 (Aula 17).

O PAINEL CALCULA; O MODELO CONVERSA.
  🐛 Tropeço real (Aula 17): com a TABELA do PRODES no prompt, o modelo local (Qwen2.5-1.5B) errou as
     quatro perguntas do teste — respondeu "Rio Grande do Norte (RN), 229 km²" à primeira, um estado
     que nem está nos dados — e errou as contas ("caiu 471 km²"). Os modelos gratuitos da API só
     acertaram a tabela crua "pensando" antes (12 a 14 s por resposta); sem pensar, erraram as quatro.
     Com os FATOS JÁ CALCULADOS — quem mais desmatou em cada ano, a variação de cada UF —, o mesmo
     modelo local acertou as quatro, e o mais rápido da API respondeu em 2 a 3 s.
  Contas são do Python (src/desmatamento.py, desde a Aula 10); o modelo só lê e conversa.

Este arquivo NÃO fala com modelo nenhum: monta o texto. É Python puro — o painel (a página Conversa) e a
API (a rota /conversar) usam a MESMA função: um dono para cada valor (Aula 9).

Rodar isoladamente:
    python -m src.conversa
"""

from src.desmatamento import carregar_desmatamento, faixa_de_anos, ranking_do_ano

INSTRUCOES = (
    "Você é o assistente do Painel ODS Brasil. Responda em português, em no máximo duas frases, usando SÓ os "
    "fatos abaixo (INPE/PRODES). Não faça contas: os números já estão calculados. Se a pergunta se referir a "
    "algo dito antes, use a conversa. Se a resposta não estiver nos fatos, diga que o painel não tem esse dado."
)


def fatos_desmatamento(linhas: list[dict] | None = None) -> str:
    """Os fatos dos DOIS últimos anos da série, já calculados: quem mais desmatou e a variação de cada UF."""
    linhas = carregar_desmatamento() if linhas is None else linhas
    if not linhas:
        return ""
    _, ultimo = faixa_de_anos(linhas)
    anterior = ultimo - 1
    fatos = []
    for ano in (ultimo, anterior):
        r = ranking_do_ano(linhas, ano)
        fatos.append(f"- Em {ano}, a maior taxa foi a de {r[0]['estado']} ({r[0]['uf']}): {r[0]['area_km2']:.0f} km²; "
                     f"a segunda, {r[1]['estado']} ({r[1]['uf']}): {r[1]['area_km2']:.0f} km².")
    no_anterior = {r["uf"]: r["area_km2"] for r in ranking_do_ano(linhas, anterior)}
    for r in ranking_do_ano(linhas, ultimo):
        antes, agora = no_anterior[r["uf"]], r["area_km2"]
        fatos.append(f"- {r['estado']} ({r['uf']}): {antes:.0f} km² em {anterior} e {agora:.0f} km² em {ultimo} — "
                     f"{'queda' if agora < antes else 'aumento'} de {abs(agora - antes):.0f} km² "
                     f"({(agora - antes) / antes * 100:+.1f}%).")
    return "\n".join(fatos)


def mensagem_de_sistema(linhas: list[dict] | None = None) -> dict:
    """A primeira mensagem de toda conversa: as instruções e os fatos. O usuário não a vê nem a altera."""
    return {"role": "system", "content": f"{INSTRUCOES}\n{fatos_desmatamento(linhas)}"}


if __name__ == "__main__":
    print(mensagem_de_sistema()["content"])
