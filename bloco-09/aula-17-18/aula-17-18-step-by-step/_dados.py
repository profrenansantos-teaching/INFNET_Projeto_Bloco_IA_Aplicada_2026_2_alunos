"""
Os dados e os diálogos de teste dos passos das Aulas 17 e 18 (o de quatro perguntas e o de dez). (Não é um passo.)

O assunto é o desmatamento na Amazônia Legal — o CSV que o Selenium coletou na Aula 10, lido do demo. Duas
formas de entregá-lo ao modelo (o passo 4 compara):
  tabela_crua()   a tabela dos últimos quatro anos, como está no CSV — o modelo que se vire com as contas;
  fatos()         as frases que o PYTHON calculou: quem mais desmatou em cada ano, a variação de cada UF.

E o diálogo de teste: quatro perguntas — a 1ª se entende sozinha; as outras três, só com a conversa.
"""

import csv
import re
from pathlib import Path

CSV = (Path(__file__).resolve().parents[2] / "aula-18" / "demo" / "painel_ods_brasil" / "data" / "processed"
       / "desmatamento_prodes.csv")

PERGUNTAS = [
    # (a pergunta, o que a resposta certa tem de conter)
    ("Qual UF teve a maior taxa de desmatamento em 2025?", [r"\bPA\b|Pará", r"2[.\s]?064"]),
    ("E no ano anterior?", [r"\bPA\b|Pará", r"2[.\s]?395"]),
    ("Quanto ela caiu de um ano para o outro?", [r"331"]),
    ("E o Mato Grosso, no mesmo período?", [r"336|aument|subiu|cresc"]),
]

# O diálogo LONGO da Aula 18: dez perguntas. A 10ª volta ao PRIMEIRO estado perguntado — só acerta quem lembra dele.
DIALOGO_LONGO = [
    ("Quanto o Acre desmatou em 2025?", [r"324"]),
    ("E no ano anterior?", [r"449"]),
    ("Qual UF teve a maior taxa de desmatamento em 2025?", [r"\bPA\b|Pará", r"2[.\s]?064"]),
    ("E quanto ela caiu em relação a 2024?", [r"331"]),
    ("E o Mato Grosso, no mesmo período?", [r"336|aument|subiu|cresc"]),
    ("Quanto o Amazonas desmatou em 2025?", [r"979"]),
    ("E Rondônia?", [r"229"]),
    ("Qual foi a segunda maior taxa de 2024?", [r"\bMT\b|Mato Grosso", r"1[.\s]?257"]),
    ("E a de 2025?", [r"\bMT\b|Mato Grosso", r"1[.\s]?593"]),
    ("Voltando ao primeiro estado que eu perguntei: o desmatamento lá aumentou ou diminuiu?",
     [r"Acre|\bAC\b", r"diminu|queda|caiu|redu"]),
]


INSTRUCOES_FATOS = (
    "Você é o assistente do Painel ODS Brasil. Responda em português, em no máximo duas frases, usando SÓ os "
    "fatos abaixo (INPE/PRODES). Não faça contas: os números já estão calculados. Se a pergunta se referir a "
    "algo dito antes, use a conversa. Se a resposta não estiver nos fatos, diga que o painel não tem esse dado."
)
INSTRUCOES_TABELA = (
    "Você é o assistente do Painel ODS Brasil. Responda em português, em no máximo três frases, usando SÓ os "
    "dados abaixo: a taxa anual de desmatamento (km²) por UF da Amazônia Legal, segundo o INPE/PRODES."
)


def _linhas() -> list[dict]:
    with open(CSV, encoding="utf-8") as arquivo:
        return [{**l, "ano": int(l["ano"]), "area_km2": float(l["area_km2"])} for l in csv.DictReader(arquivo)]


def tabela_crua(anos=(2022, 2023, 2024, 2025)) -> str:
    """A tabela como está: uma linha por UF, uma coluna por ano. Nenhuma conta feita."""
    valor = {(l["uf"], l["ano"]): l["area_km2"] for l in _linhas()}
    ufs = sorted({uf for uf, _ in valor})
    linhas = ["UF | " + " | ".join(str(a) for a in anos)]
    linhas += [f"{uf} | " + " | ".join(f"{valor[(uf, a)]:.0f}" for a in anos) for uf in ufs]
    return "\n".join(linhas)


def fatos() -> str:
    """O que o PYTHON calcula: o ranking dos dois últimos anos e a variação de cada UF (a mesma conta do demo)."""
    linhas = _linhas()
    ultimo = max(l["ano"] for l in linhas)
    anterior = ultimo - 1
    nome = {l["uf"]: l["estado"] for l in linhas}
    valor = {(l["uf"], l["ano"]): l["area_km2"] for l in linhas}
    frases = []
    for ano in (ultimo, anterior):
        r = sorted(nome, key=lambda uf: -valor[(uf, ano)])
        frases.append(f"- Em {ano}, a maior taxa foi a de {nome[r[0]]} ({r[0]}): {valor[(r[0], ano)]:.0f} km²; "
                      f"a segunda, {nome[r[1]]} ({r[1]}): {valor[(r[1], ano)]:.0f} km².")
    for uf in sorted(nome, key=lambda uf: -valor[(uf, ultimo)]):
        antes, agora = valor[(uf, anterior)], valor[(uf, ultimo)]
        frases.append(f"- {nome[uf]} ({uf}): {antes:.0f} km² em {anterior} e {agora:.0f} km² em {ultimo} — "
                      f"{'queda' if agora < antes else 'aumento'} de {abs(agora - antes):.0f} km² "
                      f"({(agora - antes) / antes * 100:+.1f}%).")
    return "\n".join(frases)


def sistema(com_fatos: bool = True) -> dict:
    """A mensagem de sistema: as instruções e os dados — os fatos calculados ou a tabela crua."""
    if com_fatos:
        return {"role": "system", "content": f"{INSTRUCOES_FATOS}\n{fatos()}"}
    return {"role": "system", "content": f"{INSTRUCOES_TABELA}\n\n{tabela_crua()}"}


def estados() -> dict[str, str]:
    """{nome: sigla} das nove UFs do PRODES."""
    return {l["estado"]: l["uf"] for l in _linhas()}


def confere(resposta: str, padroes: list[str]) -> bool:
    """A resposta tem tudo o que a certa tem de ter?"""
    return all(re.search(p, resposta, re.I) for p in padroes)
