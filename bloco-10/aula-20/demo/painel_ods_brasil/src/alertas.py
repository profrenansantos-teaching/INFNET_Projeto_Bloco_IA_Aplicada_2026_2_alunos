"""
Os alertas à equipe de campo — o que só uma PESSOA grava. Painel ODS Brasil, v18 (Aula 20).

O agente PROPÕE (src/ferramentas.py: propor_alerta, que não escreve nada). Uma pessoa lê a proposta no painel, com o rastro ao
lado, e confirma: só então a API grava (POST /alertas). Entre o que um modelo decide e o que acontece no mundo, há um clique.
Quem confirmou fica registrado: o texto do alerta vem marcado com "confirmado_por", e o que o modelo propôs, com "origem".

Como os relatos (Aula 12), os alertas moram em data/alertas/ e NÃO vão ao Git: texto operacional, que pode citar pessoas e lugares.
"""

import csv
from datetime import datetime
from pathlib import Path

ARQ_ALERTAS = Path(__file__).resolve().parent.parent / "data" / "alertas" / "alertas.csv"
CAMPOS = ["id", "criado_em", "uf", "motivo", "origem", "confirmado_por"]


def carregar_alertas(caminho: Path = ARQ_ALERTAS) -> list[dict]:
    if not caminho.exists():
        return []
    with caminho.open(encoding="utf-8", newline="") as arquivo:
        linhas = list(csv.DictReader(arquivo))
    for linha in linhas:
        linha["id"] = int(linha["id"])
    return linhas


def gravar_alerta(uf: str, motivo: str, origem: str, confirmado_por: str, caminho: Path = ARQ_ALERTAS) -> dict:
    """Só chamada pela rota POST /alertas — que só o painel chama, depois do clique de uma pessoa."""
    caminho.parent.mkdir(parents=True, exist_ok=True)
    anteriores = carregar_alertas(caminho)
    novo = {"id": (anteriores[-1]["id"] + 1) if anteriores else 1, "criado_em": datetime.now().strftime("%d/%m/%Y %H:%M"), "uf": uf,
            "motivo": motivo, "origem": origem, "confirmado_por": confirmado_por}
    existe = caminho.exists()
    with caminho.open("a", encoding="utf-8", newline="") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=CAMPOS)
        if not existe:
            escritor.writeheader()
        escritor.writerow(novo)
    return novo
