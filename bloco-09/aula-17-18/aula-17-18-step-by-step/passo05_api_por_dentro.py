"""
Passo 5 · 🐛 A API gratuita, por dentro (Aula 17 · B5)

Sem biblioteca do provedor: um POST com `requests` no formato da API de chat da OpenAI — o mesmo que o
OpenRouter aceita. A pergunta vai com as instruções e os fatos (passo 4).

  MODELO       um dos modelos ":free" (a lista muda: openrouter.ai/models, filtro "free")
  MAX_TOKENS   o teto da resposta

🐛 Alguns modelos "PENSAM" antes de responder — e o pensamento conta no teto. Com MAX_TOKENS pequeno, o
   modelo gasta tudo pensando e a resposta (content) volta VAZIA, com status 200. Teste 400 e 1500.
🐛 Gratuito tem fila: às vezes a resposta é 429 ("temporarily rate-limited upstream"). Não é erro seu —
   é esperar e tentar de novo, ou passar a outro modelo (o que o demo faz).

A chave: OPENROUTER_API_KEY, no ambiente ou num .env (nesta pasta ou na do demo). Nunca no código.

Rodar:  python passo05_api_por_dentro.py
"""

import json
import time

import requests

from _dados import sistema
from _motores import chave

MODELO = "nvidia/nemotron-3.5-lightning:free"
MAX_TOKENS = 400

if not chave():
    raise SystemExit("Sem a chave OPENROUTER_API_KEY (ambiente ou .env). Crie uma em openrouter.ai → Keys.")

corpo = {
    "model": MODELO,
    "messages": [sistema(), {"role": "user", "content": "Qual UF teve a maior taxa de desmatamento em 2025?"}],
    "temperature": 0,
    "max_tokens": MAX_TOKENS,
}
print("POST https://openrouter.ai/api/v1/chat/completions")
print("Authorization: Bearer sk-or-…  (a chave NUNCA aparece na tela, nem no código)")
print(json.dumps({**corpo, "messages": ["{system: instruções + fatos}", corpo["messages"][1]]}, ensure_ascii=False))

relogio = time.perf_counter()
r = requests.post("https://openrouter.ai/api/v1/chat/completions", json=corpo, timeout=60,
                  headers={"Authorization": f"Bearer {chave()}"})
print(f"\n← {r.status_code} em {time.perf_counter() - relogio:.1f} s")
if not r.ok:
    print(r.text[:300])
    raise SystemExit("429: o provedor gratuito está cheio — tente de novo em instantes, ou troque o MODELO."
                     if r.status_code == 429 else f"{r.status_code}: confira a chave (401) e o nome do MODELO (400).")

dados = r.json()
mensagem = dados["choices"][0]["message"]
uso = dados["usage"]
print(f"modelo:              {dados['model']}")
print(f"content (a resposta): {mensagem.get('content')!r}")
print(f"pensamento:          {len(mensagem.get('reasoning') or '')} caracteres")
print(f"tokens:              entrada {uso['prompt_tokens']} · saída {uso['completion_tokens']} "
      f"(o pensamento conta aqui) · teto {MAX_TOKENS}")
print(f"finish_reason:       {dados['choices'][0].get('finish_reason')}   ('length' = parou no teto)")
if not (mensagem.get("content") or "").strip():
    print("\n🐛 Resposta VAZIA com status 200: o modelo gastou o teto pensando. Aumente MAX_TOKENS.")
