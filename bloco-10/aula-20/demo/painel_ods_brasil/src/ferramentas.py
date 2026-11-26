"""
As ferramentas do agente — funções Python comuns, com uma descrição. Painel ODS Brasil, v18 (Aula 20; subcompetência 5.3).

"A tool is a particular abstraction around a function that makes it easier for a language model to interact with it."
[Caelen, p422]. O modelo não executa nada: ele PEDE, e o Python executa. "The model can't call the function itself"
[Caelen, p138]. Por isso uma ferramenta é só isto: uma função e um texto que diz ao modelo quando usá-la.

A FERRAMENTA É O PROMPT.
  🐛 Tropeço real (Aula 20): com o mesmo modelo, o agente acertou 9 das 12 tarefas e, depois de melhorar SÓ as ferramentas,
     12 das 12. "buscar_noticias(termo) — frases das notícias": o modelo achou que não havia ferramenta para conflitos no
     campo e respondeu "o painel não tem esse dado". Agora a descrição diz o que há nas notícias. E a busca era por FRASE
     ("Na sequência, estão Pará (90)…" não tinha a palavra "conflitos") e por palavra exata ("restauração" não achava
     "restaurar"). Agora é por PARÁGRAFO e pela RAIZ. "Providing the right tools and effectively describing them is
     critical" [Auffarth, p75].

O PAINEL CALCULA — TAMBÉM PARA O AGENTE. Nenhuma ferramenta pede conta ao modelo: a variação já vem pronta; somar é calcular().

QUEM PODE O QUÊ. Quase todas só LEEM. A única que age, propor_alerta(), NÃO grava: anota uma proposta, que só vira alerta
quando uma PESSOA confirma no painel (POST /alertas). O agente não tem nenhuma ferramenta que escreva.
Nada de eval(), de "python_repl" [Auffarth, p95], de SQL livre: o texto que o modelo escreve nunca vira código.

Rodar isoladamente:
    python -m src.ferramentas
"""

import re

from src.desmatamento import carregar_desmatamento, faixa_de_anos, ranking_do_ano
from src.relatos import carregar_exemplos, carregar_relatos
from src.resumo import _sem_acento, carregar_materias

UFS_DA_AMAZONIA = "AC, AM, AP, MA, MT, PA, RO, RR, TO"
PALAVRAS_VAZIAS = {"para", "por", "com", "dos", "das", "que", "uma", "nos", "nas", "sobre"}


def _uf(linhas: list[dict], valor: str) -> tuple[str, str] | None:
    """(sigla, nome) a partir de "PA" ou "Pará". O modelo escreve das duas formas."""
    alvo = _sem_acento(str(valor)).strip()
    for linha in linhas:
        if alvo in (linha["uf"].lower(), _sem_acento(linha["estado"])):
            return linha["uf"], linha["estado"]
    return None


def _serie_faltando(linhas: list[dict]) -> str:
    inicio, fim = faixa_de_anos(linhas)
    return f"a série do PRODES vai de {inicio} a {fim}"


def _pct(agora: float, antes: float) -> str:
    return f"{(agora - antes) / antes * 100:+.1f}%".replace(".", ",")   # em português: o conferidor compara como texto


def ranking(ano: int) -> str:
    """As UFs da Amazônia Legal, da maior à menor taxa, num ano."""
    linhas = carregar_desmatamento()
    if not linhas:
        return "Os dados do PRODES não foram coletados nesta máquina."
    r = ranking_do_ano(linhas, int(ano))
    if not r:
        return f"O PRODES não tem a taxa de {ano}: {_serie_faltando(linhas)}."
    return "; ".join(f"{l['estado']} ({l['uf']}): {l['area_km2']:.0f} km²" for l in r)


def variacao(uf: str, ano_inicial: int, ano_final: int) -> str:
    """Quanto a taxa de uma UF mudou entre dois anos."""
    linhas = carregar_desmatamento()
    achada = _uf(linhas, uf)
    if not achada:
        return f"Não há dados de {uf}: o PRODES cobre só as 9 UFs da Amazônia Legal ({UFS_DA_AMAZONIA})."
    sigla, nome = achada
    a, b = [next((l["area_km2"] for l in linhas if l["uf"] == sigla and l["ano"] == int(x)), None) for x in (ano_inicial, ano_final)]
    if a is None or b is None:
        return f"O PRODES não tem {ano_inicial} ou {ano_final}: {_serie_faltando(linhas)}."
    return f"{nome} ({sigla}): {a:.0f} km² em {ano_inicial} e {b:.0f} km² em {ano_final}, variação de {b - a:+.0f} km² ({_pct(b, a)})."


def maiores_variacoes(ano: int) -> str:
    """A variação de cada UF em relação ao ano anterior, da maior alta à maior queda."""
    linhas = carregar_desmatamento()
    agora = {l["uf"]: l for l in ranking_do_ano(linhas, int(ano))}
    antes = {l["uf"]: l for l in ranking_do_ano(linhas, int(ano) - 1)}
    if not agora or not antes:
        return f"O PRODES não permite comparar {ano} com {int(ano) - 1}: {_serie_faltando(linhas)}."
    ordem = sorted(agora, key=lambda u: agora[u]["area_km2"] - antes[u]["area_km2"], reverse=True)
    return "; ".join(f"{agora[u]['estado']} ({u}): {agora[u]['area_km2'] - antes[u]['area_km2']:+.0f} km² "
                     f"({_pct(agora[u]['area_km2'], antes[u]['area_km2'])})" for u in ordem)


def _raiz(palavra: str) -> str:
    return palavra[:max(5, len(palavra) - 3)] if len(palavra) > 5 else palavra


def buscar_noticias(termo: str) -> str:
    """Os parágrafos das notícias coletadas que têm TODAS as palavras do termo, pela raiz. No máximo três."""
    palavras = [_raiz(p) for p in _sem_acento(str(termo)).split() if len(p) > 2 and p not in PALAVRAS_VAZIAS]
    achados = []
    for materia in carregar_materias():
        for paragrafo in materia["texto"].splitlines():
            if palavras and all(p in _sem_acento(paragrafo) for p in palavras):
                achados.append(f"[notícia {materia['id']}: {materia['titulo']}] {paragrafo.strip()[:500]}")
    if not achados:
        return f"Nenhum parágrafo das 15 notícias tem as palavras: {termo}. Tente uma palavra só."
    return " | ".join(achados[:3])


def relatos(uf: str = "", categoria: str = "") -> str:
    """Os relatos de campo: os recebidos pela API ou, sem nenhum, os exemplos fictícios."""
    todos = carregar_relatos() or carregar_exemplos()
    linhas = carregar_desmatamento()
    achada = _uf(linhas, uf) if uf else None
    sigla = achada[0] if achada else str(uf).upper()
    filtrados = [r for r in todos if (not uf or r["uf"] == sigla) and (not categoria or _sem_acento(r["categoria"]) == _sem_acento(str(categoria)))]
    if not filtrados:
        return "Nenhum relato com esses filtros."
    return " | ".join(f"{r['uf']}, {r['categoria']}: {r['texto']}" for r in filtrados[:5])


def calcular(a: float, operacao: str, b: float) -> str:
    """Uma conta, e só uma. Sem eval: o texto do modelo nunca vira código."""
    a, b = float(a), float(b)
    contas = {"+": a + b, "-": a - b, "*": a * b, "/": a / b if b else None}
    if contas.get(operacao) is None:
        return "Conta inválida. A operacao é +, -, * ou /, e não se divide por zero."
    return f"{a:g} {operacao} {b:g} = {contas[operacao]:g}".replace(".", ",")


def propor_alerta(uf: str, motivo: str) -> str:
    """Anota uma PROPOSTA de alerta — quem grava é uma pessoa, no painel. Esta função não escreve nada."""
    return (f"Proposta anotada: alerta para {uf} — {motivo}. Ela NÃO foi gravada: uma pessoa confirma no painel. "
            "Diga isso na sua resposta.")


# O que o modelo lê sobre cada ferramenta. A descrição é o prompt da ferramenta.
FERRAMENTAS = {
    "ranking": (ranking, "ranking(ano) — as UFs da Amazônia Legal, da maior à menor taxa de desmatamento naquele ano (PRODES, 1988 a 2025)."),
    "variacao": (variacao, "variacao(uf, ano_inicial, ano_final) — quanto a taxa de uma UF mudou entre dois anos."),
    "maiores_variacoes": (maiores_variacoes, "maiores_variacoes(ano) — a variação de cada UF em relação ao ano anterior, da maior alta à maior queda."),
    "buscar_noticias": (buscar_noticias, "buscar_noticias(termo) — procura nas 15 notícias coletadas (Agência Brasil): clima, meio ambiente, metas de restauração, "
                                         "conflitos no campo e direitos humanos (dados da CPT, por estado), economia, Petrobras. Devolve os parágrafos que têm todas as "
                                         "palavras. Use uma ou duas palavras."),
    "relatos": (relatos, "relatos(uf, categoria) — relatos enviados ao painel. Categorias: queimada, desmatamento, enchente, seca, lixo. Filtros opcionais."),
    "calcular": (calcular, "calcular(a, operacao, b) — uma conta: operacao é +, -, * ou /."),
    "propor_alerta": (propor_alerta, "propor_alerta(uf, motivo) — propõe um alerta à equipe de campo, SÓ se a pessoa pedir uma recomendação ou um alerta. Não grava: uma pessoa confirma."),
}


def descricoes() -> str:
    return "\n".join(f"- {descricao}" for _, descricao in FERRAMENTAS.values())


if __name__ == "__main__":
    print(ranking(2025))
    print(variacao("Mato Grosso", 2024, 2025))
    print(maiores_variacoes(2025))
    print(buscar_noticias("conflitos Pará")[:300], "…")
    print(buscar_noticias("meta restauração")[:300], "…")
    print(relatos("Pará", "queimada"))
    print(calcular(2064, "+", 1593))
    print(variacao("Piauí", 2024, 2025))
    print(ranking(2026))
    print(re.sub(r"\s+", " ", propor_alerta("MT", "alta de 26,7%")))
