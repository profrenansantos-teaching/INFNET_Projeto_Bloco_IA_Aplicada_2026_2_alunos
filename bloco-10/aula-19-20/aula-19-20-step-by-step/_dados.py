"""
Os dados dos passos da Aula 19 — as notícias, o banco de provas e o conferidor. (Não é um passo.)

  · NOTICIAS: as 15 matérias da coleta da Aula 7 (Agência Brasil, CC BY 3.0 BR), lidas do arquivo que a coleta gravou;
  · FATOS: o banco de provas do resumo — 10 notícias, 4 fatos em cada, rotulados à mão ANTES de rodar qualquer modelo. Um
    fato vale se UMA das formas aceitas aparece no resumo. Ele diz se o fato APARECE, não se está CERTO: "de 80 para 80
    dias" conta como "80 dias". Por isso, no fim, uma pessoa lê;
  · o conferidor: a mesma ideia de src/resumo.py, o que o Python consegue conferir num resumo.
"""

import re
import unicodedata
from pathlib import Path

ARQUIVO = (Path(__file__).resolve().parents[2] / "aula-20" / "demo" / "painel_ods_brasil" / "data" / "processed"
           / "noticias_texto.txt")

INSTRUCOES = ("Você resume notícias para uma gestora pública que tem um minuto para ler. Escreva em português, em no máximo "
              "três frases, o que aconteceu, quem disse e quanto. Use SÓ o que está no texto. Copie os números exatamente "
              "como aparecem. Não opine nem acrescente nada.")


def sem_acento(texto: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", texto.lower()) if unicodedata.category(c) != "Mn")


def carregar_noticias() -> dict[int, dict]:
    """{id: {titulo, texto}}. O arquivo da coleta separa as matérias com uma linha "# título"."""
    noticias = {}
    for numero, parte in enumerate(re.split(r"(?m)^# ", ARQUIVO.read_text(encoding="utf-8"))[1:], start=1):
        titulo, _, corpo = parte.partition("\n")
        noticias[numero] = {"titulo": " ".join(titulo.split()), "texto": corpo.strip()}
    return noticias


NOTICIAS = carregar_noticias()

# Notícia → os fatos que um resumo fiel, para a gestora, não pode perder.
FATOS = {
    4: [("calor de até 41°C", ["41"]), ("o Inmet emitiu alertas", ["inmet"]), ("baixa umidade", ["umidade"]),
        ("temporais no Sul", ["temporais", "tempestade"])],
    5: [("a meta: 163 mil km²", ["163 mil", "163.000", "163000"]), ("até 2030", ["2030"]),
        ("a cobrança", ["papel", "atraso", "cobra", "resultados concretos", "fiscaliz"]), ("a COP17", ["cop17", "cop 17"])],
    6: [("conflitos: 841", ["841"]), ("assassinatos: eram 27", ["27"]), ("o Maranhão lidera", ["maranhao"]),
        ("a fonte: CPT", ["cpt", "comissao pastoral"])],
    7: [("R$ 200 mil", ["200 mil", "200.000", "200000"]), ("Luís Messias Tavares", ["messias"]), ("o Amapá", ["amapa"]),
        ("a ditadura", ["ditadura"])],
    8: [("7,5 mil agentes", ["7,5 mil", "7.500", "7500"]), ("a capacitação", ["capacita"]),
        ("feminicídios caíram", ["848", "3,2"]), ("as portarias / o protocolo", ["portaria", "protocolo"])],
    11: [("alta de 0,2%", ["0,2"]), ("depois de dois meses de queda", ["dois meses", "2 meses"]), ("a fonte: IBGE", ["ibge"]),
         ("recuo de 0,5% no ano", ["0,5"])],
    12: [("Ibovespa +1,3%", ["1,3"]), ("dólar a R$ 5,15", ["5,15"]), ("a Petrobras", ["petrobras"]), ("o petróleo", ["petroleo"])],
    13: [("R$ 133,8 bilhões", ["133,8"]), ("eram R$ 110,8 bilhões", ["110,8"]), ("o Novo PAC: R$ 61,5 bilhões", ["61,5"]),
         ("o projeto no Congresso", ["ploa", "congresso", "lei orcamentaria"])],
    14: [("reajuste de 13,9%", ["13,9"]), ("R$ 0,68 por litro", ["0,68"]), ("a guerra no Oriente Médio", ["oriente medio", "guerra", "ira"]),
         ("53,3% no ano", ["53,3"])],
    15: [("80 dias", ["80 dias"]), ("eram 30", ["30"]), ("o MED", ["med", "mecanismo especial"]), ("o Banco Central", ["banco central", "bcb"])],
}


def cobertura(resumo: str, fatos: list) -> tuple[int, list[str]]:
    """Quantos fatos aparecem no resumo, e quais faltam. Formas curtas ("27", "med") têm de ser palavras inteiras."""
    texto = sem_acento(resumo)
    faltam = []
    for descricao, formas in fatos:
        if not any(re.search(rf"(?<![\w,.]){re.escape(f)}(?![\w])", texto) if len(f) <= 3 else f in texto for f in formas):
            faltam.append(descricao)
    return len(fatos) - len(faltam), faltam


def primeiras_frases(texto: str, palavras: int = 60) -> str:
    """O baseline: as primeiras frases até completar `palavras`. Notícia põe o mais importante no começo. Sem modelo."""
    escolhidas = []
    for frase in re.split(r"(?<=[.!?])\s+", texto.replace("\n", " ")):
        escolhidas.append(frase)
        if sum(len(f.split()) for f in escolhidas) >= palavras:
            break
    return " ".join(escolhidas)


# ---------------------------------------------------------------- o conferidor (a mesma ideia de src/resumo.py)
POR_EXTENSO = {"dois": "2", "duas": "2", "tres": "3", "quatro": "4", "cinco": "5", "seis": "6", "sete": "7", "oito": "8",
               "nove": "9", "dez": "10", "onze": "11", "doze": "12", "treze": "13", "quatorze": "14", "catorze": "14",
               "quinze": "15", "dezesseis": "16", "dezessete": "17", "dezoito": "18", "dezenove": "19", "vinte": "20"}


def numeros(texto: str) -> set[str]:
    """Os números de um texto, numa forma só: 1.395 → 1395 · 133,8 → 133,8 · 26.7 → 26,7 · seis → 6."""
    limpo = re.sub(r"(?m)^\s*\d{1,2}[.)]\s", " ", texto)            # a numeração de uma lista não é um dado
    achados = set()
    for bruto in re.findall(r"\d[\d.,]*\d|\d", limpo):
        if re.fullmatch(r"\d{1,3}(\.\d{3})+(,\d+)?", bruto):
            bruto = bruto.replace(".", "")
        elif re.fullmatch(r"\d+\.\d{1,2}", bruto):
            bruto = bruto.replace(".", ",")
        achados.add(bruto)
    for palavra in re.findall(r"[a-z]+", sem_acento(limpo)):
        if palavra in POR_EXTENSO:
            achados.add(POR_EXTENSO[palavra])
    return achados


def transicoes_suspeitas(resumo: str, fonte: str) -> list[str]:
    """Os "de X para Y" que o texto não sustenta: X igual a Y, ou X e Y nunca juntos num mesmo parágrafo."""
    paragrafos = [p for p in fonte.splitlines() if p.strip()]
    suspeitas = []
    for velho, novo in re.findall(r"\bde\s+(?:R\$\s*)?(\d[\d.,]*\d|\d)%?\s+para\s+(?:R\$\s*)?(\d[\d.,]*\d|\d)", resumo):
        a, b = next(iter(numeros(velho)), velho), next(iter(numeros(novo)), novo)
        if a == b or not any({a, b} <= numeros(p) for p in paragrafos):
            suspeitas.append(f"de {velho} para {novo}")
    return suspeitas


def de_onde_veio(numero: str, fonte: str) -> str | None:
    """A primeira frase da fonte que traz este número."""
    return next((f for f in re.split(r"(?<=[.!?])\s+", fonte.replace("\n", " ")) if numero in numeros(f)), None)
