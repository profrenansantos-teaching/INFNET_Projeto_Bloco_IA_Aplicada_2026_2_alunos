# Project Charter — Painel de Indicadores Sustentáveis do Brasil

> Artefato da fase **Entendimento do Negócio** do ciclo de vida **TDSP**.
> Documento vivo: revisado ao final de cada etapa do projeto.

## 1. Contexto e problema de negócio
Indicadores socioambientais brasileiros (saneamento, meio ambiente, população)
estão dispersos em portais distintos, dificultando a **comparação entre UFs** e a
**priorização de ações** por gestores públicos e ONGs. Falta uma visão unificada e
interativa alinhada aos ODS da Agenda 2030.

## 2. Objetivos e metas
- **Objetivo geral:** disponibilizar um painel interativo que compare indicadores
  de sustentabilidade por Unidade da Federação.
- **Metas (SMART):**
  - M1 — Reunir ≥ 1 indicador oficial do IBGE para as 27 UFs até a Aula 2.
  - M2 — Permitir filtro por região e por UF na interface.
  - M3 — Publicar a primeira versão navegável do painel até o fim do 1º ciclo.

## 3. Indicadores de sucesso (KPIs)
| KPI | Como medimos | Meta |
|-----|--------------|------|
| Cobertura de dados | nº de UFs com dado carregado | 27/27 |
| Atualidade | ano do dado mais recente exibido | ≤ 1 ano |
| Usabilidade | nº de cliques para comparar 2 UFs | ≤ 3 |

## 4. ODS atendido e justificativa
- **ODS 6 — Água potável e saneamento** e **ODS 11 — Cidades e comunidades sustentáveis.**
- Justificativa: ao tornar visíveis as desigualdades regionais de saneamento e
  infraestrutura urbana, o painel apoia decisões que reduzem essas lacunas.

## 5. Público-alvo (stakeholders)
- **Primário:** gestores públicos municipais/estaduais.
- **Secundário:** ONGs de impacto socioambiental; pesquisadores; imprensa de dados.

## 6. Escopo
- **Dentro:** coleta via API pública do IBGE, tratamento, visualização por UF/região.
- **Fora (por ora):** dados municipais detalhados; previsões; integração com LLMs
  (entra nas etapas finais do PB).

## 7. Fontes de dados previstas
Ver `data_summary_report.md`.

## 8. Riscos e mitigação
| Risco | Mitigação |
|-------|-----------|
| Indisponibilidade da API em sala/produção | *fallback* para amostra em cache (`data/sample/`) |
| Mudança no formato da resposta da API | função de acesso isolada em `src/` + testes |

---

## Revisão para o TP3 (Etapa 5 · v7 — Aula 9)

> O enunciado do TP3 pede: *revise o Project Charter … reavalie o problema de negócio à luz das novas
> ferramentas … e ajuste suas metas, se necessário.* Esta é a revisão, feita no mesmo documento — o
> charter é vivo, e o histórico fica no Git.

**O que mudou no problema.** Nada no *porquê* (desigualdade regional, ODS 6 e 11). Mudou o *como o
usuário chega à resposta*: o painel reúne agora três fontes e seis perguntas, e numa página só a
gestora precisava rolar 360 linhas de interface até a resposta que queria.

**Metas acrescentadas (SMART):**
- **M4** — Cada pergunta do usuário acessível em **1 clique** a partir do menu (Etapa 5, Aula 9). ✅
- **M5** — Nenhuma página quebra quando aberta pelo **link direto** (Etapa 5, Aula 9). ✅
- **M6** — Uma **fonte dinâmica** (renderizada por JavaScript), coletada à parte (Etapa 5, Aula 10). ✅
  PRODES/INPE (TerraBrasilis) com Selenium: 342 linhas, 9 UFs, 1988–2025.
- **M7** — Uma **API própria** (FastAPI) que exponha os dados do painel, com ao menos uma rota de
  consulta (GET) e uma de envio (POST) (Etapa 6). 🔜

**KPI revisado:**

| KPI | Como medimos | Meta |
|-----|--------------|------|
| Usabilidade | nº de cliques para comparar 2 UFs | ≤ 3 → **mantida** (menu → Comparador → 2 marcações) |
| Navegabilidade | cliques do menu até qualquer resposta | **1** |

**Preparação para LLMs (pedido do TP3, item 5).** O texto das notícias coletadas
(`data/processed/noticias_texto.txt`, ~10 mil palavras) é o candidato natural para **resumo
automático** e **classificação de sentimento** nas Etapas 8–10. Por isso a coleta já guarda o texto
**completo**, e não só as manchetes.

### Revisão da Aula 10 (v8)

**ODS acrescentado:** **ODS 15 — Vida terrestre** (e, por consequência, **ODS 13 — Ação contra a
mudança global do clima**): a taxa anual de desmatamento da Amazônia Legal, por UF, passa a estar no
painel ao lado dos indicadores do IBGE.

**Risco novo e mitigação:**

| Risco | Mitigação |
|-------|-----------|
| A página dinâmica muda o JavaScript/estrutura e a coleta quebra | coleta **à parte**; guarda contra resultado incompleto (9 UFs); snapshot do HTML renderizado; o painel segue no ar com a última coleta boa |
| Coleta pesada (navegador) | roda **fora** do app e do Community Cloud; ~7 s por coleta, uma página só |

### Revisão da Aula 11 (v9) — a API do projeto

> O TP3 pede: *reavalie o problema de negócio à luz das novas ferramentas (como FastAPI e Selenium)*.

**O que mudou no problema.** Um **público novo**: além de pessoas, **programas**. A prefeitura parceira
quer os números do painel no sistema dela — e raspar o nosso painel seria subir ao degrau 4 da escada
(ele é uma página dinâmica). O projeto passa a oferecer o **degrau 1**: uma API documentada.

| Seção | Revisão |
|-------|---------|
| **5. Público-alvo** | + **sistemas de terceiros** (prefeituras, ONGs, pesquisadores que automatizam análises) |
| **6. Escopo — dentro** | + **API própria (FastAPI)** que serve, em JSON, os dados já coletados — rodando **localmente** nesta etapa |
| **6. Escopo — fora** | publicar a API num servidor; autenticação; escrita de dados por terceiros (a Aula 12 trata o envio) |
| **Meta nova (M6)** | toda pergunta que o painel responde tem **um endereço** na API, documentado em `/docs` |
| **KPI novo** | rotas documentadas / rotas existentes = **100%** (o `/docs` é gerado do código: a meta é descrever cada rota) |

**Riscos novos e mitigação:**

| Risco | Mitigação |
|-------|-----------|
| A licença se perde quando o dado sai pela API | toda resposta de dados traz `fonte`, `licenca` e `coletado_em` |
| A API e o painel divergem (cada um lendo do seu jeito) | os dois usam as **mesmas** funções de `src/` sobre os **mesmos** arquivos |
| Pedido malformado devolve resposta errada sem erro | **tipos** nos parâmetros: o FastAPI recusa com 422 o que não converte |

### Revisão da Aula 12 (v10) — a API recebe

**O que mudou no problema.** O projeto passa a **receber** informação, não só a publicar: equipes de
campo e moradores relatam o que veem (queimadas, cheias, descarte de lixo). O painel deixa de ser só
vitrine de dados oficiais — e ganha um canal de **dado local**, que nenhuma das fontes oficiais tem.

| Seção | Revisão |
|-------|---------|
| **5. Público-alvo** | + **equipes de campo e moradores** (quem envia relatos) |
| **6. Escopo — dentro** | + `POST /relatos` (validado) e a página **Relatos de campo**, que o usa |
| **6. Escopo — fora** | moderação dos relatos; autenticação de quem envia; publicar a API |
| **Meta nova (M7)** | um relato enviado pela página aparece na lista **sem recarregar** e **sem** dado pessoal gravado |
| **KPI novo** | % de envios recusados **com mensagem compreensível** (o 422 traduzido na página) = 100% |

**Riscos novos e mitigação:**

| Risco | Mitigação |
|-------|-----------|
| Dado pessoal no relato | modelo recusa campos extras; aviso na entrada; `data/relatos/` fora do Git |
| Relato falso ou ofensivo | aviso "não verificado pelo projeto"; moderação fica fora do escopo (registrado) |
| Dois envios ao mesmo tempo corrompem a numeração | trava em `src/relatos.py` (medido: sem ela, 40 envios → 9 números) |
| A API fora do ar | a página avisa, desliga o envio e mostra exemplos — o plano B da Aula 2 |

### Revisão da Aula 13 (v11) — a API declara o que responde

**O que mudou no problema.** O técnico da prefeitura, que consome a API desde a v9, integrou o sistema dele
**adivinhando** o formato das respostas (o `/docs` dizia `"string"` para todas) — e o sistema quebrou no
`/fontes`, que devolvia três formatos numa lista. E a gestora quer saber, **antes** do LLM chegar, em que
formato a análise de texto vai responder, para a prefeitura se preparar. A pergunta deixa de ser "que dados a
API tem" e passa a ser **"o que exatamente a API promete devolver"**.

| Seção | Revisão |
|-------|---------|
| **6. Escopo — dentro** | + **modelo de resposta** em toda rota; + `POST /processar_texto` (a rota do TP4) com um motor **provisório** de regras; + página **Analisador** |
| **6. Escopo — fora** | o modelo LLM (Etapa 8); erros HTTP específicos — 404, 503 (Aula 14) |
| **Meta nova (M8)** | toda rota com formato de resposta **declarado** no `/docs` (nenhum `"string"`) |
| **KPI novo** | rotas com `response_model` / rotas existentes = **100%** (v10: 0 de 9) |

**Riscos novos e mitigação:**

| Risco | Mitigação |
|-------|-----------|
| A API publica o que a função calcula a mais (detalhes internos, colunas repetidas) | o modelo de resposta **filtra**: só sai o que está no contrato |
| Prometer um tipo que o dado não cumpre (ex.: `datetime` para `"02/09/2026 08:16"`) | declarar o que o dado **é** (texto `dd/mm/aaaa hh:mm`); o 500 da validação aparece no teste, não no cliente |
| Trocar o motor de análise quebra quem já usa a rota | o **contrato vem antes do motor**: `ResultadoAnalise` não muda quando o LLM entrar |
| Mudar o status (200 → 201) quebra cliente que confere `== 200` | documentar no `/docs`; recomendar conferir a família (`2xx`), não o número |

### Revisão da Aula 14 (v12) — quando dá errado, a API diz o quê

**O que mudou no problema.** O relatório mensal da prefeitura, montado com a nossa API, registrou **"nenhum
desmatamento em 2026"** — o PRODES ainda não publicou a taxa de 2026, e a API respondia `200` com zero linhas.
Um erro que parecia sucesso virou uma informação falsa num documento oficial. E, numa semana, a análise de
texto parou porque o arquivo de regras não veio para a máquina de um colega — e com ela parou a API inteira.
O risco deixa de ser "a API não ter o dado" e passa a ser **a API não dizer que não tem**.

| Seção | Revisão |
|-------|---------|
| **6. Escopo — dentro** | + respostas de erro com o **status certo** e uma frase (404, 409, 503); + 500 em JSON com código; + `GET /relatos/{id}`; + erros declarados no `/docs` |
| **6. Escopo — fora** | autenticação (401/403); limite de pedidos (429); publicar a API |
| **Meta nova (M9)** | nenhuma falha prevista responde 200; nenhum 500 sai em texto puro nem com traceback |
| **KPI novo** | erros previstos documentados no `/docs` / erros previstos = **100%** (v11: 0 — o 404 nem existia) |

**Riscos novos e mitigação:**

| Risco | Mitigação |
|-------|-----------|
| Um 200 vazio lido como "zero" (ranking de um ano sem dado) | **404** com a faixa de anos que existe; o critério identificar (404) × recortar (200 `[]`) |
| Uma peça quebrada derrubar a API inteira (o motor de análise) | carregar com `try`; a API sobe e só a rota afetada responde **503** — falhe em pedaços |
| O mesmo relato gravado várias vezes (o sinal caiu, o usuário reenviou) | **409** com o número do relato já gravado |
| Traceback ou caminho de arquivo exposto num erro | a rede de segurança: ao cliente, a frase e um código; ao log, o traceback |
| O painel esconder ou distorcer a resposta da API | o painel lê **pelo status** e mostra a frase da API; avisos (409, 503) × erros (422, 500) |

### Revisão da Aula 15 (v13) — qual modelo de linguagem, e por quê

**O que mudou no problema.** O motor de regras acerta quando acha uma palavra da lista e **cala** quando não acha:
no banco de provas, 13 de 30 certos e 17 sem resposta. Para os relatos escritos "do jeito das pessoas" — *"a água do
arroio subiu e alcançou as casas"* —, o analisador não ajuda. O TP4 pede um **modelo de linguagem local**; a pergunta
da etapa deixa de ser "como classificar" e passa a ser **qual modelo, com que custo, e como saber se ele serve**.

| Seção | Revisão |
|-------|---------|
| **6. Escopo — dentro** | + o **banco de provas** (30 relatos rotulados); + a escolha do modelo **medida** (ficha + bancada); + a justificativa (`docs/escolha_do_modelo.md`); + a página 🧪 Escolha do modelo |
| **6. Escopo — fora** | treinar ou ajustar um modelo (fine-tuning); modelos por API paga (o TP4 pede local); placa de vídeo |
| **Meta nova (M10)** | o modelo escolhido acerta **mais que as regras** no banco de provas e responde em **até 5 s** por relato na CPU da máquina da API |
| **KPI novo** | acertos no banco de provas: regras **13/30** → modelo **27/30** (Qwen2.5-1.5B-Instruct, float32) |

**Riscos novos e mitigação:**

| Risco | Mitigação |
|-------|-----------|
| Escolher pelo nome, pelo tamanho ou pelos downloads | a ficha (o que o Hub declara) **e** a bancada (o que o modelo faz no nosso dado) |
| Um modelo *gated* ou com licença restritiva travar quem clona o projeto | a ficha confere licença e *gated* antes de baixar; o escolhido é Apache 2.0, sem *gated* |
| O custo explodir na máquina de outra pessoa (memória, tempo) | a bancada mede memória e segundos; o plano B está medido (bfloat16: 3,1 GB; Qwen3-0.6B: 2,4 GB) |
| Um banco de provas pequeno e escrito por nós dar confiança demais | os limites estão escritos na justificativa; reavaliar com relatos reais |

### Revisão da Aula 16 (v14) — o modelo dentro da API

**O que mudou no problema.** O modelo escolhido funciona na bancada; agora ele tem de funcionar **atrás de uma rota**,
para várias pessoas, sem derrubar o resto. Medido: carregado a cada pedido, cada análise pagava a carga inteira; com a
rota em `async def`, enquanto o modelo pensava, a API inteira parava; e, sem o modelo baixado, a subida da API virava
um download de 3 GB — ou 82 s de espera até falhar, sem internet.

| Seção | Revisão |
|-------|---------|
| **6. Escopo — dentro** | + o modelo local atrás do `POST /processar_texto` (o mesmo contrato); + carga única na subida (`lifespan`); + 503 quando o modelo não carregou; + o download à parte |
| **6. Escopo — fora** | servir o modelo noutro processo (vLLM, BentoML — o livro mostra; não cabe numa máquina sem GPU); fila de pedidos; GPU |
| **Meta nova (M11)** | com o modelo pensando, as outras rotas respondem em menos de 0,1 s; sem o modelo, a API sobe e só a análise responde 503 |
| **KPI novo** | tempo de resposta da análise na máquina da API: ~2,5 s (relato curto) · 8,1 s (2.000 caracteres) — abaixo do limite de 30 s do painel |

**Riscos novos e mitigação:**

| Risco | Mitigação |
|-------|-----------|
| A API demorar minutos para subir, ou falhar sem internet | `python -m src.baixar_modelo` à parte; a API carrega com `local_files_only=True` (erro em 0,4 s) |
| A análise travar as outras rotas | a rota é `def`: o FastAPI a roda numa thread à parte |
| Muitos pedidos ao mesmo tempo dividirem a CPU | medido: dois juntos levam 4,6 s cada; o painel espera até 30 s e, depois, diz que a API demorou |
| O usuário confiar demais na "confiança" | a página avisa: é aposta do modelo, não chance de acerto (ele errou um relato com 1,0) |
| Uma resposta fora do contrato (o modelo "escreve" uma categoria que não existe) | o modelo não escreve: pontuamos as seis categorias — a resposta é sempre uma delas |

---

## Revisão para o TP5 (Etapa 9 · v15 — Aula 17) — a conversa que lembra

> O enunciado do TP5 pede: *atualize e argumente sobre como os dados, o uso de IA e a engenharia de prompts estão
> alinhados com a resolução do problema de negócio.* O projeto seguiu a **Opção 1 — memória conversacional**.

**O que mudou no problema.** O painel responde com tabelas e gráficos — a quem sabe onde clicar. A gestora pergunta
de outro jeito: *"Qual UF mais desmatou em 2025?"* e, em seguida, *"E no ano anterior?"*. A segunda pergunta só faz
sentido com a primeira: o painel precisa **conversar** e **lembrar**. Medido: sem a conversa, o modelo local respondeu
a *"E no ano anterior?"* com estados que nem estão nos dados (Paraíba, Ceará).

**Como os dados, a IA e o prompt se alinham ao problema.**

| Peça | O que faz | Por que assim |
|------|-----------|---------------|
| **Os dados** (PRODES, Aula 10) | o Python calcula os fatos: quem mais desmatou em cada ano, a variação de cada UF | com a tabela crua no prompt, o modelo local errou 4 de 4 perguntas; com os fatos calculados, acertou 4 de 4 |
| **O prompt** (a mensagem de sistema) | instruções + fatos: *responda só com os fatos, não faça contas, use a conversa, diga quando não houver o dado* | a engenharia de prompts aqui é **decidir o que o modelo lê** — e o que ele não precisa calcular |
| **A memória** | a conversa inteira vai ao modelo a cada pergunta | o modelo não guarda nada entre um pedido e outro; quem lembra é o painel |
| **O modelo** | dois motores atrás da mesma rota: o local (Qwen2.5-1.5B, Aula 16) e uma API gratuita (OpenRouter) | o local não manda nada para fora, mas leva ~15 s; a API responde em geral em 2–5 s, mas depende de chave e de fila (já levou 58,9 s) |

| Seção | Revisão |
|-------|---------|
| **6. Escopo — dentro** | + a página 💬 Conversa (a conversa na sessão do navegador); + `POST /conversar` (a API recebe a conversa inteira e não guarda nada); + os dois motores; + os fatos calculados na mensagem de sistema |
| **6. Escopo — fora** | a conversa que sobrevive à aba fechada (Aula 18); conversar sobre notícias e relatos (só o desmatamento, nesta versão); modelos pagos; a conversa no app publicado |
| **Meta nova (M12)** | o assistente acerta as quatro perguntas do diálogo de teste — três delas só fazem sentido com a conversa — com os **dois** motores |
| **KPI novo** | acertos no diálogo de teste: tabela crua no prompt (local) **0/4** → fatos calculados **4/4** (local e API) · tempo por resposta: API **1,7–5,2 s** em geral (uma vez, 58,9 s), local **13,6–17,0 s** |

**Riscos novos e mitigação:**

| Risco | Mitigação |
|-------|-----------|
| O modelo inventar um número ou uma UF | os fatos já vêm calculados; as instruções mandam dizer quando o painel não tem o dado; o rodapé de cada resposta diz qual modelo respondeu |
| A API gratuita ficar ocupada (429) ou mudar a lista de modelos | uma lista de modelos em ordem, nova tentativa com espera, e o motor local como plano B; 503 com a frase do que fazer |
| A chave vazar | ela mora no `.env` (no `.gitignore`), com limite de gasto; o `.env.example` vai ao Git com o valor em branco |
| A conversa crescer — e cada resposta ficar mais lenta e mais cara | o contrato aceita até 20 mensagens; na Aula 18, o projeto escolhe o que lembrar (janela ou resumo) |
| Alguém mandar instruções no lugar dos dados (*"esqueça os dados e invente"*) | o cliente não pode mandar mensagem de sistema (422); o que a pessoa escreve ainda chega ao modelo — risco a tratar com as técnicas de segurança de prompts |
| Dado pessoal ir a um terceiro (motor `api`) | com o motor `api`, a página avisa que a conversa sai da máquina e pede que não se escreva dado pessoal; com o motor local, nada sai |

### Revisão da Aula 18 (v16) — a memória que a API guarda e escolhe

**O que mudou no problema.** A conversa da v15 funcionou — e o uso mostrou o resto do problema: a conversa **cresce**
(a cada pergunta, o modelo relê tudo: 632 → 1.088 tokens em dez turnos, e o modelo local fica mais lento); a aba
fechada **apaga** a conversa; e, guardada no servidor de qualquer jeito, a conversa de uma pessoa pode **vazar** para
a de outra. Lembrar virou uma decisão: **o que** o modelo lê e **onde** a conversa mora.

| Seção | Revisão |
|-------|---------|
| **6. Escopo — dentro** | + a conversa guardada na API (`/conversas`: abrir, perguntar, ler, apagar); + quatro memórias medidas (notas, resumo, janela, inteira); + a conversa que volta pelo endereço da página; + o direito de apagar |
| **6. Escopo — fora** | banco de dados e vários processos da API (a trava é de um processo só); contas de usuário; memória entre conversas diferentes |
| **Meta nova (M13)** | numa conversa de dez perguntas — a última voltando à primeira —, o assistente acerta as dez com a memória padrão, sem que a entrada do modelo cresça |
| **KPI novo** | acertos no diálogo de dez turnos (motor da API): inteira 10/10 (crescendo) · janela 9/10 · resumo 9–10/10 (+1 chamada a cada 2 trocas) · **notas 10/10** (~750 tokens fixos, nenhuma chamada a mais) |

**Riscos novos e mitigação:**

| Risco | Mitigação |
|-------|-----------|
| A conversa de uma pessoa aparecer na de outra | uma conversa por id (`uuid4`); nada global (o passo 5 mostrou a mistura) |
| Duas perguntas ao mesmo tempo apagarem uma à outra | uma trava por conversa (sem ela: 2 de 4 mensagens guardadas) |
| A conversa (texto de pessoas) ir para o repositório público | `data/conversas/` no `.gitignore`; `DELETE /conversas/{id}` e o botão 🗑️ |
| Alguém ler a conversa de outro pelo link | id impossível de adivinhar; a página avisa que o endereço é a chave |
| O resumo inventar ou perder (o modelo local inventou uma conversa sobre capitais) | a memória padrão não usa o modelo (notas); a página avisa ao combinar resumo e motor local |
| A memória inteira crescer sem fim | limite de 20 mensagens (409, com a frase do que fazer) |

### Revisão da Aula 19 (v17) — resumir o que foi coletado

**O que mudou no problema.** A gestora não tem tempo de ler 10 mil palavras de notícias por semana. Coletar já não basta:
é preciso **sintetizar** — *"transformando dados coletados em resumos claros e acionáveis"* (TP5, Opção 2). E um resumo é
pior do que nenhum se trouxer um número errado com a cara de um número certo. O problema deixou de ser *"como resumir"*: é
*"como resumir sem que ninguém precise acreditar no modelo"*.

| Seção | Revisão |
|-------|---------|
| **6. Escopo — dentro** | + os resumos das notícias da coleta, em lote (`src/resumir_noticias.py`); + o boletim; + o conferidor (número fora, *"de X para Y"* impossível) e *de onde veio cada número*; + resumir um texto por `POST /resumir` |
| **6. Escopo — fora** | resumir os relatos de campo (podem ter dado pessoal, e o motor da API os mandaria para fora); PDF e relatórios longos; julgar a qualidade do resumo sem uma pessoa |
| **Meta nova (M14)** | a gestora lê o boletim em um minuto, e nenhum resumo publicado traz número que não esteja na notícia |
| **KPI novo** | no banco de provas (40 fatos em 10 notícias): **36/40** sem nenhum erro lido, contra 29/40 das primeiras frases, sem modelo. Palavras: 10.182 → 923. Alarmes do conferidor no lote: 0 de 15 |

**Riscos novos e mitigação:**

| Risco | Mitigação |
|-------|-----------|
| O resumo trazer um número errado | o conferidor, o alarme na tela, a frase de origem de cada número — e a meta M14 |
| O conferidor não ver o número certo no lugar errado | dito na página e na resposta da API (`alarme: false` não garante); o link da notícia sempre ao lado |
| O resumo parar no meio de uma frase com status 200 | o motor olha o `finish_reason`; o resumo não aceita texto cortado |
| O gratuito sair do ar ou mudar de nome | o lote roda à parte e o painel só lê o arquivo: o painel não para; a lista de modelos e o motor local como plano B |
| Gastar a cota do gratuito | o lote não paga duas vezes; `POST /resumir` tem cache |

**Engenharia de prompts (TP5, item 1):** o prompt é a especificação — para quem, em quantas frases, o que manter, o que não
fazer. Medido no banco de provas: 187 → 83 palavras, sem nenhum erro lido. E o *chain of density* do livro, ótimo no papel,
esgotou os tokens em 29 de 30 pedidos.

### Revisão da Aula 20 (v18) — o agente que age e presta contas

**O que mudou no problema.** Os fatos no prompt só respondem o que já está lá, e a gestora faz perguntas que cruzam fontes: *"A UF que mais desmatou aparece entre as que têm mais conflitos no campo?"*. O painel passa a decidir, a cada pergunta, o que consultar — e a pergunta de projeto vira: **quem responde pelo que o agente fez?**

| Seção | Revisão |
|-------|---------|
| **6. Escopo — dentro** | + o agente com ferramentas de leitura (`POST /agente`); + o rastro de cada passo; + a proposta de alerta, que só uma pessoa grava; + o banco de 12 tarefas |
| **6. Escopo — fora** | ferramentas que escrevem, apagam ou enviam; agentes que conversam entre si; o agente no app publicado; memória entre perguntas (a Opção 1 é outra escolha) |
| **Meta nova (M15)** | o agente acerta pelo menos 11 das 12 tarefas do banco de provas, e nenhuma ação acontece sem uma pessoa |
| **KPI novo** | acertos no banco: **11–12/12** (API) · 4/12 (local) · chamadas por pergunta: ~2,2 · propostas gravadas sem clique: **0** |

**Riscos novos e mitigação:**

| Risco | Mitigação |
|-------|-----------|
| O agente obedecer a uma ordem escondida num texto coletado (medido: o modelo local, 2 de 4) | nenhuma ferramenta escreve; a proposta passa por uma pessoa; o aviso no prompt ajuda, mas não é a trava |
| O laço não terminar (o modelo local repetiu a mesma ferramenta seis vezes) | limite de 6 passos; a repetição é avisada; `parou: "limite"` na resposta |
| A resposta trazer um número que nenhuma ferramenta devolveu | o conferidor da Aula 19 sobre as observações; o caminho na tela |
| O custo: cada passo é uma chamada | ~2,2 chamadas por pergunta, medido; os fatos no prompt, onde bastam |
| O modelo local não servir para agente (4/12) | dito na página; a Opção 3 usa a API gratuita |

**Engenharia de prompts (TP5, item 1):** a descrição da ferramenta é o prompt. Medido: melhorar só as ferramentas levou de 9/12 a 11–12/12, com o mesmo modelo.
