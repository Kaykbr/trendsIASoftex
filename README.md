# Cards de agendamento para a CRC 🩺

Projeto P0 do programa **TrendsIA (Softex)**: uma aplicação Python de terminal que usa um LLM
(Google Gemini) para transformar a **ficha de um paciente** em **mensagens prontas** para o médico
e para o paciente.

> 🎥 **Vídeo de apresentação:** _(link será adicionado aqui)_

---

## O problema

> Um atendente de CRC (central de relacionamento com o cliente) de uma clínica, que agenda
> consultas, precisa transformar a **ficha geral do paciente** em um **card para o médico** e em
> **mensagens de confirmação, lembrete de 24 horas e aviso no dia** para o paciente, porque hoje
> escreve cada mensagem à mão, o que toma tempo e causa erros (data errada, informação esquecida).

**Quem tem a necessidade:** um atendente de CRC de uma clínica (caso real de um familiar do autor).
Para cada agendamento ele monta uma ficha com hospital, nome, telefone, médico, dia, hora, motivo,
interesse e valor, e depois reescreve essas informações em várias mensagens.

## Por que usar um LLM

- **A ficha não tem formato fixo.** Cada atendente anota de um jeito: `dra carla mendes endocrino,
  dia 15 as 14h`, `consulta 380`, `usg`, `Dia 12/12 às 9h30`... Uma regra fixa (regex) não entende
  todas as variações; o LLM entende e devolve os dados padronizados.
- **O LLM só extrai; o Python escreve.** O Gemini devolve os dados em JSON e o Python monta as
  mensagens com **modelos fixos** e **calcula as datas**. Assim as mensagens saem sempre no padrão
  da clínica e o LLM não inventa nada no texto final.

## Como funciona

```
ficha (texto livre) ──► Gemini extrai os campos (JSON) ──► Python monta os 4 cards
```

| Card | Para quem | O que leva |
|---|---|---|
| 🩺 Card do médico | Médico | Nome, telefone, data, hora e motivo. **Sem** endereço e valor (ele já sabe onde atende) |
| ✅ Confirmação | Paciente | Data, hora, médico, local com endereço e valor. **Sem** citar medicamentos ou o motivo |
| ⏰ Lembrete 24h | Paciente | Enviado na véspera (data calculada pelo Python) |
| 📍 Aviso no dia | Paciente | Enviado no dia da consulta |

Cada card leva **só o que quem recebe precisa saber**. A mensagem do paciente pode aparecer na tela
bloqueada do celular, então ela não cita remédios nem o motivo da consulta.

Se faltar alguma informação na ficha, o programa **não inventa**: escreve `[FALTA: endereço]`, por
exemplo, e avisa no topo quais dados estão faltando.

### Organização do código

| Arquivo | Responsabilidade |
|---|---|
| `src/main.py` | Fluxo principal e exibição das mensagens de erro |
| `src/config.py` | Carrega o `.env` e valida a chave |
| `src/entrada.py` | Lê a ficha no terminal e bloqueia entrada vazia |
| `src/prompt.py` | Monta o pedido (prompt) ao Gemini |
| `src/llm_client.py` | Chama o Gemini e traduz os erros técnicos |
| `src/resposta.py` | Confere se a resposta é o JSON esperado |
| `src/cards.py` | Monta os 4 cards e calcula as datas |
| `src/erros.py` | Tipos de erro, cada um com mensagem para o usuário |
| `src/registro.py` | Log em `logs/cards.log`, sem dados sensíveis |
| `tests/` | Testes automáticos (`pytest`), sem chamar o Gemini |

## Limites do projeto

- Funciona **só no terminal**, uma ficha por vez. Não envia mensagens pelo WhatsApp: o atendente
  copia e cola.
- Não guarda nada: sem banco de dados e sem histórico.
- ⚠️ **Não use com dados reais de pacientes.** Fichas de clínica têm dados de saúde (LGPD), e o plano
  gratuito do Gemini pode usar o conteúdo enviado para melhorar os produtos do Google. Todos os
  exemplos deste repositório são **fictícios**.

---

## Instalação

Testado com **Python 3.12.10** no **Windows 11** (PowerShell). Também é preciso ter o **Git**.

```powershell
git clone https://github.com/Kaykbr/trendsIASoftex.git
cd trendsIASoftex
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
```

> Se acabou de instalar o Python ou o Git, **feche e abra o terminal** antes desses comandos; senão
> aparece "Python was not found" ou "git não é reconhecido".

Bibliotecas usadas (versões fixas no `requirements.txt`):

| Biblioteca | Versão | Para quê |
|---|---|---|
| `google-genai` | 3.7.0 | Chamar o Gemini |
| `python-dotenv` | 1.2.4 | Ler a chave e os parâmetros do arquivo `.env` |
| `pytest` | 9.2.0 | Rodar os testes automáticos |

## Configuração do acesso ao LLM

- **Provedor:** Google Gemini, pelo Google AI Studio (plano gratuito, **sem** ativar faturamento)
- **Modelo:** `gemini-3.5-flash-lite`

1. Crie uma chave em https://aistudio.google.com/apikey.
2. Crie o arquivo `.env` a partir do modelo:
   ```powershell
   copy .env.example .env
   ```
3. Abra o `.env` (`notepad .env`) e troque o texto de exemplo pela sua chave:
   ```
   GEMINI_API_KEY=sua_chave_aqui
   ```
   Sem aspas e sem espaços. O `.env` está no `.gitignore`, então **a chave nunca vai para o GitHub**.

### Parâmetros do LLM

Os parâmetros ficam no `.env` e podem ser trocados **sem mexer no código**. Se uma linha faltar ou
ficar vazia, vale o padrão. Um valor inválido (ex.: `GEMINI_TEMPERATURA=quente`) gera uma mensagem
de configuração inválida.

| Variável | Padrão | Faixa aceita | Para quê |
|---|---|---|---|
| `GEMINI_MODELO` | `gemini-3.5-flash-lite` | nome de um modelo do Gemini | Qual modelo usar |
| `GEMINI_TEMPERATURA` | `0.2` | 0 a 2 | Baixa = respostas estáveis, ideal para extrair dados |
| `GEMINI_MAX_TOKENS` | `1024` | 1 a 65536 | Tamanho máximo da resposta |
| `GEMINI_TIMEOUT_SEGUNDOS` | `30` | 0.001 a 600 | Quanto esperar antes de desistir |

Para testar um valor só uma vez, sem editar o `.env`, use uma variável no terminal (ela vale mais
que o `.env`):

```powershell
$env:GEMINI_TEMPERATURA = "0.8"
.venv\Scripts\python -m src.main
Remove-Item Env:GEMINI_TEMPERATURA
```

## Execução

```powershell
.venv\Scripts\python -m src.main
```

Cole a ficha, deixe uma **linha vazia** e pressione **Enter**.

> 💡 Não é preciso ativar o venv. Se o PowerShell bloquear o `.venv\Scripts\activate` ("a execução
> de scripts foi desabilitada"), use o comando acima, que chama o Python do venv diretamente.

Para usar uma ficha salva em arquivo:

```powershell
cmd /c ".venv\Scripts\python -m src.main < exemplos\ficha_ficticia.txt"
```

## Exemplos de entrada e saída

**Entrada** ([`exemplos/ficha_ficticia.txt`](exemplos/ficha_ficticia.txt), dados fictícios):

```
Hospital Vida Centro - Av. Brasil, 1500, Centro, São Paulo
Paciente: João Pereira - tel (11) 90000-1234
Médico: Dr. Marcos Lima - medicina do esporte
Dia 12/12 às 9h30
Motivo: quer começar a usar Mounjaro pra emagrecer, também quer saber sobre reposição de testosterona
Interesse: acompanhamento mensal
Valor da consulta: R$ 450,00
```

**Saída** (execução real em 05/12/2026):

```
=== 🩺 CARD PARA O MÉDICO ===
Paciente: João Pereira
Telefone: (11) 90000-1234
Data: sábado, 12/12/2026 às 09:30
Motivo: Quer começar a usar Mounjaro pra emagrecer e saber sobre reposição de testosterona

=== ✅ CONFIRMAÇÃO PARA O PACIENTE (enviar agora) ===
Olá, João! Sua consulta está confirmada.
📅 sábado, 12/12/2026 às 09:30
👨‍⚕️ Dr. Marcos Lima (medicina do esporte)
📍 Hospital Vida Centro – Av. Brasil, 1500, Centro, São Paulo
💰 Valor da consulta: R$ 450,00
Qualquer dúvida, é só responder esta mensagem.

=== ⏰ LEMBRETE 24 HORAS ANTES (enviar em 11/12/2026) ===
Olá, João! Passando para lembrar que sua consulta é amanhã, 12/12, às 09:30, com Dr. Marcos Lima.
📍 Hospital Vida Centro – Av. Brasil, 1500, Centro, São Paulo
Caso não possa comparecer, avise a gente por aqui.

=== 📍 AVISO NO DIA DA CONSULTA (enviar em 12/12/2026) ===
Bom dia, João! Sua consulta é hoje, às 09:30.
📍 Hospital Vida Centro – Av. Brasil, 1500, Centro, São Paulo
Até já!
```

**Ficha incompleta e bagunçada** ([`exemplos/ficha_incompleta.txt`](exemplos/ficha_incompleta.txt)):

```
paciente ana souza 11 90000-5678
dra carla mendes endocrino, dia 15 as 14h
quer avaliar uso de GH
consulta 380
```

O programa entende `endocrino`, `dia 15 as 14h` e `consulta 380`, e **avisa o que falta** em vez de
inventar:

```
⚠️  Faltam na ficha: local, endereço
...
📍 [FALTA: local] – [FALTA: endereço]
💰 Valor da consulta: R$ 380,00
```

## Tratamento de erros

Nenhum erro previsto mostra o traceback do Python: aparece só uma mensagem curta, e o programa
termina com código de saída 1.

| Situação | Mensagem |
|---|---|
| Ficha vazia | `❌ A ficha está vazia. Cole os dados do paciente (...) e tente de novo.` |
| Ficha sem dados de agendamento | `❌ Não encontrei nenhum dado de agendamento na ficha. (...)` |
| Sem arquivo `.env` | `❌ Arquivo .env não encontrado. Crie-o a partir do modelo com 'copy .env.example .env' (...)` |
| Chave vazia no `.env` | `❌ A chave GEMINI_API_KEY está vazia no arquivo .env. (...)` |
| Chave ainda com o texto de exemplo | `❌ A GEMINI_API_KEY no .env ainda está com o texto de exemplo. (...)` |
| Chave inválida | `❌ O Google recusou a chave da API (inválida, apagada ou sem permissão). (...)` |
| Modelo inexistente | `❌ O modelo '...' não foi encontrado ou não está disponível para a sua conta.` |
| Sem internet | `❌ Não foi possível conectar ao Gemini. Verifique sua conexão com a internet (...)` |
| Demora demais (30 s) | `❌ O Gemini demorou demais para responder (tempo limite esgotado). (...)` |
| Gemini fora do ar ou limite gratuito atingido | `❌ O Gemini está indisponível no momento (...)` / `❌ O limite de uso do plano gratuito (...)` |
| Resposta vazia ou fora do formato JSON | `❌ O Gemini devolveu uma resposta vazia.` / `❌ O Gemini respondeu num formato inesperado (...)` |

As mensagens **nunca mostram a chave**.

## Logs

Cada execução registra o que aconteceu em `logs/cards.log` (a pasta está no `.gitignore`):

```
2026-12-05 22:48:10,458 | INFO    | início da execução
2026-12-05 22:48:10,458 | INFO    | configuração: modelo=gemini-3.5-flash-lite temperatura=0.2 max_tokens=1024 timeout=30.0s
2026-12-05 22:48:10,459 | INFO    | ficha recebida: 110 caracteres, 4 linhas
2026-12-05 22:48:11,900 | INFO    | resposta do Gemini em 1.44 s (269 caracteres)
2026-12-05 22:48:11,900 | INFO    | campos extraídos: 8 de 10; faltando: ['local', 'endereco']
2026-12-05 22:48:11,900 | INFO    | fim: cards gerados
2026-12-05 22:48:17,048 | WARNING | erro previsto: ConfiguracaoError
```

O log registra **o que aconteceu**, nunca **o conteúdo**: não entram a chave, o nome, o telefone, o
motivo da consulta nem o texto da ficha. Só tamanhos, tempos, nomes de campos e tipos de erro. Um
teste automático (`test_log_nao_tem_dados_sensiveis`) confere isso.

Para ver o log no PowerShell com os acentos certos:

```powershell
Get-Content logs\cards.log -Encoding utf8 -Tail 20
```

### Como reproduzir os erros de credencial e de rede

```powershell
# Chave inválida (a variável do terminal vale mais que o .env):
$env:GEMINI_API_KEY = "chave-errada"
.venv\Scripts\python -m src.main
Remove-Item Env:GEMINI_API_KEY

# Sem .env (credencial ausente):
Rename-Item .env .env.bak
.venv\Scripts\python -m src.main
Rename-Item .env.bak .env

# Falha de comunicação (desligue o Wi-Fi ou use um proxy inexistente):
$env:HTTPS_PROXY = "http://127.0.0.1:9"
.venv\Scripts\python -m src.main
Remove-Item Env:HTTPS_PROXY
```

## Testes

### Testes automáticos (simulados, sem chamar o Gemini)

```powershell
.venv\Scripts\python -m pytest
```

Resultado esperado: `61 passed`. Os testes **não usam a internet nem a sua chave**: o Gemini é
trocado por um falso (mock), e o `.env` real não é lido (cada teste usa uma pasta temporária).

| Arquivo | O que testa |
|---|---|
| `tests/test_entrada.py` | Leitura da ficha, bloqueio de ficha vazia ou grande demais |
| `tests/test_config.py` | `.env` ausente, chave vazia ou de exemplo, parâmetros válidos e inválidos, chave fora do `print` |
| `tests/test_prompt_e_resposta.py` | Montagem do prompt; JSON válido, vazio, cortado ou sem os campos |
| `tests/test_cards.py` | Cálculo das datas (véspera, ano seguinte, 31/02), privacidade de cada card, `[FALTA: ...]` |
| `tests/test_llm_client.py` | Parâmetros enviados ao Gemini; tradução de erros 400/403/404/429/503, rede e timeout |
| `tests/test_main.py` | Fluxo completo, mensagem sem traceback e **log sem dados sensíveis** |

### Testes manuais

Os testes manuais foram feitos de duas formas:

- **Reais:** chamada de verdade ao Gemini, com a chave do autor.
- **Simulados:** sem chamar o Gemini. A função que chama o LLM é trocada por uma falsa, que devolve
  uma resposta quebrada de propósito, ou a configuração é alterada só durante o teste.

| # | Situação | Tipo | Resultado obtido |
|---|---|---|---|
| 1 | Ficha completa | Real | ✅ 4 cards corretos, datas certas |
| 2 | Ficha incompleta e bagunçada | Real | ✅ Dados padronizados, `[FALTA: local]` e `[FALTA: endereço]` |
| 3 | Ficha vazia | Real (bloqueada antes de chamar o Gemini) | ✅ Mensagem de ficha vazia |
| 4 | Texto sem dados de agendamento | Real | ✅ Mensagem "não encontrei dados" |
| 5 | Chave inválida | Real | ✅ Mensagem de chave recusada |
| 6 | Chave com o texto de exemplo | Real (bloqueada antes de chamar o Gemini) | ✅ Mensagem de configuração |
| 7 | Chave vazia | Real (bloqueada antes de chamar o Gemini) | ✅ Mensagem de chave vazia |
| 8 | Sem `.env` | Simulado | ✅ Mensagem de `.env` não encontrado |
| 9 | Sem internet (proxy inexistente) | Real | ✅ Mensagem de falha de conexão |
| 10 | Modelo inexistente | Real (configuração alterada no teste) | ✅ Mensagem de modelo não encontrado |
| 11 | Timeout (limite de 1 ms) | Real (configuração alterada no teste) | ✅ Mensagem de tempo esgotado |
| 12 | Resposta vazia | Simulado | ✅ Mensagem de resposta vazia |
| 13 | Resposta que não é JSON | Simulado | ✅ Mensagem de formato inesperado |
| 14 | JSON sem os campos esperados | Simulado | ✅ Mensagem de formato inesperado |
| 15 | JSON dentro de ` ```json ` com data impossível (31/02) | Simulado | ✅ Moldura removida, data marcada como `[VERIFICAR]` |
| 16 | `GEMINI_TEMPERATURA=quente` | Real (bloqueado antes de chamar o Gemini) | ✅ Mensagem de configuração inválida |
| 17 | `GEMINI_MAX_TOKENS=15` (resposta cortada pelo limite) | Real | ✅ Mensagem de formato inesperado |
| 18 | `GEMINI_MODELO=modelo-que-nao-existe` | Real | ✅ Mensagem de modelo não encontrado |
| 19 | `GEMINI_TIMEOUT_SEGUNDOS=0.001` | Real | ✅ Mensagem de tempo esgotado |

### Validação em ambiente limpo

Em 05/12/2026 o projeto foi clonado do GitHub numa pasta nova (branch `feature/avancado`), num
Windows 11 com Python 3.12.10, seguindo **só este README**: `git clone` → `python -m venv .venv` →
`pip install -r requirements.txt` → `copy .env.example .env` → chave no `.env` → `pytest` →
execução com `exemplos\ficha_ficticia.txt`.

Resultado: instalação sem erros, **61 testes passando** e cards gerados com o Gemini real.

Problemas encontrados ao longo do projeto e como foram resolvidos:

| Problema | Como foi identificado | Correção |
|---|---|---|
| `.venv\Scripts\activate` bloqueado ("a execução de scripts foi desabilitada") | Primeira execução no PowerShell do autor | O README usa `.venv\Scripts\python` direto, sem ativar |
| "Python was not found" logo após instalar o Python | Terminal aberto antes da instalação | Aviso no README para reabrir o terminal |
| `pip` mostra um aviso em vermelho sobre nova versão do pip | Validação em ambiente limpo | É só um aviso (a instalação termina com sucesso); não precisa fazer nada |
| `Get-Content logs\cards.log` mostra "extraÃ­dos" em vez de "extraídos" | Validação em ambiente limpo | O arquivo está certo (UTF-8); o README indica `-Encoding utf8` para ler |

## Limitações conhecidas

- O Gemini pode **interpretar errado** uma ficha muito confusa. Por isso o atendente deve conferir os
  cards antes de enviar.
- Sem o ano na ficha, o programa supõe a **próxima vez** que a data acontece (ex.: em dezembro,
  "05/01" vira janeiro do ano seguinte).
- Dependência de internet e do plano gratuito do Gemini (limite de uso por minuto e por dia).

## Uso de IA no desenvolvimento

Este projeto foi desenvolvido com apoio do **Claude** (assistente de IA), conforme permitido pela
política do curso. Os detalhes (o que foi delegado, o que foi corrigido e como foi verificado) estão
no `RELATORIO_EXECUCAO.md`.
