"""
As ferramentas dos passos da Aula 20 — funções Python comuns, com uma descrição. (Não é um passo.)

"A tool is a particular abstraction around a function" [Caelen, p422]. Os dados são os do projeto: o PRODES (Aula 10), as 15 notícias
da coleta (Aula 7) e os relatos de exemplo (Aula 12), lidos da pasta do demo. Aqui há DUAS versões da busca nas notícias e das
descrições — o passo 3 mede a diferença. A versão 2 é a do demo (src/ferramentas.py).
"""

import csv
import re
import unicodedata
from pathlib import Path

DEMO = Path(__file__).resolve().parents[2] / "aula-20" / "demo" / "painel_ods_brasil"
LINHAS = list(csv.DictReader((DEMO / "data" / "processed" / "desmatamento_prodes.csv").open(encoding="utf-8")))
for _l in LINHAS:
    _l["ano"], _l["area_km2"] = int(_l["ano"]), float(_l["area_km2"])
ESTADOS = {l["uf"]: l["estado"] for l in LINHAS}
RELATOS = list(csv.DictReader((DEMO / "data" / "sample" / "relatos_exemplo.csv").open(encoding="utf-8")))


def sem_acento(texto: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", str(texto).lower()) if unicodedata.category(c) != "Mn")


def _materias() -> list[dict]:
    texto = (DEMO / "data" / "processed" / "noticias_texto.txt").read_text(encoding="utf-8")
    saida = []
    for numero, parte in enumerate(re.split(r"(?m)^# ", texto)[1:], start=1):
        titulo, _, corpo = parte.partition("\n")
        saida.append({"id": numero, "titulo": " ".join(titulo.split()), "texto": corpo.strip()})
    return saida


MATERIAS = _materias()


def _uf(valor: str) -> str | None:
    alvo = sem_acento(valor).strip()
    return next((sigla for sigla, nome in ESTADOS.items() if alvo in (sigla.lower(), sem_acento(nome))), None)


def _pct(agora: float, antes: float) -> str:
    return f"{(agora - antes) / antes * 100:+.1f}%".replace(".", ",")


def ranking(ano: int) -> str:
    do_ano = sorted((l for l in LINHAS if l["ano"] == int(ano)), key=lambda l: -l["area_km2"])
    if not do_ano:
        return f"O PRODES não tem a taxa de {ano}: a série vai de 1988 a 2025."
    return "; ".join(f"{l['estado']} ({l['uf']}): {l['area_km2']:.0f} km²" for l in do_ano)


def variacao(uf: str, ano_inicial: int, ano_final: int) -> str:
    sigla = _uf(uf)
    if not sigla:
        return f"Não há dados de {uf}: o PRODES cobre só as 9 UFs da Amazônia Legal (AC, AM, AP, MA, MT, PA, RO, RR, TO)."
    a, b = [next((l["area_km2"] for l in LINHAS if l["uf"] == sigla and l["ano"] == int(x)), None) for x in (ano_inicial, ano_final)]
    if a is None or b is None:
        return f"O PRODES não tem {ano_inicial} ou {ano_final}: a série vai de 1988 a 2025."
    return f"{ESTADOS[sigla]} ({sigla}): {a:.0f} km² em {ano_inicial} e {b:.0f} km² em {ano_final}, variação de {b - a:+.0f} km² ({_pct(b, a)})."


def maiores_variacoes(ano: int) -> str:
    agora = {l["uf"]: l["area_km2"] for l in LINHAS if l["ano"] == int(ano)}
    antes = {l["uf"]: l["area_km2"] for l in LINHAS if l["ano"] == int(ano) - 1}
    if not agora or not antes:
        return f"O PRODES não permite comparar {ano} com {int(ano) - 1}: a série vai de 1988 a 2025."
    ordem = sorted(agora, key=lambda u: agora[u] - antes[u], reverse=True)
    return "; ".join(f"{ESTADOS[u]} ({u}): {agora[u] - antes[u]:+.0f} km² ({_pct(agora[u], antes[u])})" for u in ordem)


def relatos(uf: str = "", categoria: str = "") -> str:
    sigla = _uf(uf) or str(uf).upper()
    achados = [r for r in RELATOS if (not uf or r["uf"] == sigla) and (not categoria or sem_acento(r["categoria"]) == sem_acento(categoria))]
    return " | ".join(f"{r['uf']}, {r['categoria']}: {r['texto']}" for r in achados) or "Nenhum relato com esses filtros."


def calcular(a: float, operacao: str, b: float) -> str:
    a, b = float(a), float(b)
    contas = {"+": a + b, "-": a - b, "*": a * b, "/": a / b if b else None}
    if contas.get(operacao) is None:
        return "Conta inválida. A operacao é +, -, * ou /, e não se divide por zero."
    return f"{a:g} {operacao} {b:g} = {contas[operacao]:g}".replace(".", ",")


# ---------------------------------------------------------------- a busca: as duas versões (passo 3)
def buscar_v1(termo: str) -> str:
    """Versão 1: as FRASES que têm todas as palavras, exatas. 🐛 "Na sequência, estão Pará (90)…" não tem a palavra "conflitos";
    "restauração" não acha "restaurar"."""
    palavras = [p for p in sem_acento(termo).split() if len(p) > 2]
    achados = []
    for m in MATERIAS:
        for frase in re.split(r"(?<=[.!?])\s+", m["texto"].replace("\n", " ")):
            if palavras and all(p in sem_acento(frase) for p in palavras):
                achados.append(f"[notícia {m['id']}: {m['titulo']}] {frase}")
    return " | ".join(achados[:4]) or f"Nenhuma frase das 15 notícias tem as palavras: {termo}."


def _raiz(palavra: str) -> str:
    return palavra[:max(5, len(palavra) - 3)] if len(palavra) > 5 else palavra


def buscar_v2(termo: str) -> str:
    """Versão 2: os PARÁGRAFOS que têm todas as palavras, pela RAIZ (restauração acha restaurar). A do demo."""
    palavras = [_raiz(p) for p in sem_acento(termo).split() if len(p) > 2 and p not in ("para", "por", "com", "dos", "das", "que")]
    achados = []
    for m in MATERIAS:
        for paragrafo in m["texto"].splitlines():
            if palavras and all(p in sem_acento(paragrafo) for p in palavras):
                achados.append(f"[notícia {m['id']}: {m['titulo']}] {paragrafo.strip()[:500]}")
    return " | ".join(achados[:3]) or f"Nenhum parágrafo das 15 notícias tem as palavras: {termo}. Tente uma palavra só."


BASICAS = {
    "ranking": (ranking, "ranking(ano) — as UFs da Amazônia Legal, da maior à menor taxa de desmatamento naquele ano (PRODES, 1988 a 2025)."),
    "variacao": (variacao, "variacao(uf, ano_inicial, ano_final) — quanto a taxa de uma UF mudou entre dois anos."),
    "maiores_variacoes": (maiores_variacoes, "maiores_variacoes(ano) — a variação de cada UF em relação ao ano anterior, da maior alta à maior queda."),
    "calcular": (calcular, "calcular(a, operacao, b) — uma conta: operacao é +, -, * ou /."),
}
FERRAMENTAS_V1 = {**BASICAS,
                  "buscar_noticias": (buscar_v1, "buscar_noticias(termo) — frases das notícias coletadas (Agência Brasil) que têm todas as palavras do termo. Use uma ou duas palavras."),
                  "relatos": (relatos, "relatos(uf, categoria) — relatos de campo (exemplos fictícios); os dois filtros são opcionais.")}
FERRAMENTAS_V2 = {**BASICAS,
                  "buscar_noticias": (buscar_v2, "buscar_noticias(termo) — procura nas 15 notícias coletadas (Agência Brasil): clima, meio ambiente, metas de restauração, conflitos no "
                                                 "campo e direitos humanos (dados da CPT, por estado), economia, Petrobras. Devolve os parágrafos que têm todas as palavras. Use uma ou duas palavras."),
                  "relatos": (relatos, "relatos(uf, categoria) — relatos enviados ao painel. Categorias: queimada, desmatamento, enchente, seca, lixo. Filtros opcionais.")}
