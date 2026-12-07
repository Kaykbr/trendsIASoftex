# Relatório de execução — P0: Cards de agendamento para a CRC

- **Autor:** Kayky Bezerra da Silva (GitHub: Kaykbr)
- **Repositório:** https://github.com/Kaykbr/trendsIASoftex
- **Tags:** `p0-basico`, `p0-intermediario`, `p0-avancado`
- **Vídeo:** https://youtu.be/jmmWUVm-QrY
- **LLM:** Google Gemini (Google AI Studio, plano gratuito), modelo `gemini-3.5-flash-lite`
- **Ambiente:** Windows 11, Python 3.12.10, `google-genai` 3.7.0, `python-dotenv` 1.2.4, `pytest` 9.2.0

---

## 1. Evolução por nível

### Básico (`p0-basico`)
- Comecei com outro problema ("anotação livre → lista de tarefas") só para ter a primeira chamada ao
  Gemini funcionando: chave no `.env`, dependências no `requirements.txt`, repositório público.
- Troquei o problema por um **caso real**: minha amiga é atendente de CRC numa clínica e escreve à mão
  as mensagens de cada agendamento. A versão básica mandava a ficha ao Gemini e pedia os 4 textos
  prontos (card do médico, confirmação, lembrete de 24 h e aviso no dia).
- Fichas fictícias de exemplo em `exemplos/`.

### Intermediário (`p0-intermediario`, PR #1)
- Código separado em módulos: entrada, configuração, prompt, chamada ao LLM, resposta, cards e erros.
- **Mudança de arquitetura:** o Gemini passou a devolver só os **dados em JSON**; o **Python monta os
  cards** com modelos fixos e **calcula as datas** (motivo: erro real descrito na seção 4).
- Entrada vazia bloqueada; mensagens claras para `.env` ausente, chave vazia/inválida, modelo
  inexistente, sem internet, timeout, Gemini indisponível e resposta vazia ou fora do formato.
- `.env.example`, `.gitignore`, README com instalação, execução, exemplos e tabela de testes.
- Primeiro pull request (branch `feature/erros` → `main`).

### Avançado (`p0-avancado`, PR #2)
- Parâmetros do LLM no `.env` (modelo, temperatura, max tokens, timeout), com padrão e validação.
- Log em `logs/cards.log` **sem dados sensíveis** (só tamanhos, tempos, campos e tipos de erro).
- **61 testes automáticos** com `pytest` e o Gemini simulado (mock), sem internet e sem chave.
- Validação em ambiente limpo: clone novo seguindo só o README; problemas registrados no README.

---

## 2. Decisões principais

| Decisão | Alternativa considerada | Justificativa |
|---|---|---|
| Resolver o problema real da CRC da minha amiga | Manter "anotação → lista de tarefas" | Problema real, com usuário de verdade e saída fácil de avaliar (os cards estão certos ou não). A ficha não tem formato fixo, então o LLM se justifica |
| O LLM só **extrai os dados em JSON**; o Python monta os cards e calcula as datas | Pedir ao LLM os 4 textos prontos (como no Básico) | No Básico o LLM errou a data do lembrete. Datas e modelos de mensagem são regras fixas: o Python faz sempre certo. O LLM fica só com o que precisa de interpretação |
| Cada card leva só o necessário e nada é inventado (`[FALTA: ...]`) | Um texto único com todos os dados | Dados de saúde (LGPD): o médico não precisa do valor; a mensagem do paciente aparece na tela bloqueada, então não cita remédios. Inventar endereço ou valor seria pior do que avisar que falta |
| Gemini pelo AI Studio, plano gratuito, temperatura 0.2 | LLM institucional (Devel) via Docker | O Devel era opcional; o Gemini grátis era mais rápido de configurar dentro do prazo. Temperatura baixa porque a tarefa é extrair dados, não criar texto |
| Testes com o Gemini simulado (mock) | Só testes manuais com chamada real | Rodam em menos de 1 s, sem gastar o limite grátis e sem expor a chave. Permitem testar erros difíceis de provocar de verdade (503, 429, resposta quebrada) |

---

## 3. Testes e resultados

Testes **reais** chamam o Gemini de verdade; testes **simulados** trocam o Gemini por um falso ou
alteram a configuração só durante o teste. Além da tabela, há **61 testes automáticos** (`pytest`,
todos simulados): `61 passed`.

| Teste | Entrada ou situação | Resultado esperado | Resultado obtido |
|---|---|---|---|
| Ficha completa (real) | `exemplos/ficha_ficticia.txt` | 4 cards; lembrete na véspera | ✅ 4 cards; lembrete em 11/12 para consulta em 12/12 |
| Ficha incompleta (real) | `exemplos/ficha_incompleta.txt` (sem endereço, "dia 15 as 14h") | Dados padronizados e aviso do que falta | ✅ `⚠️ Faltam na ficha: local, endereço` e `[FALTA: ...]` nos cards |
| Ficha estilo WhatsApp (real) | Abreviações (`pct`, `cardio`, `8h`, `R$520`) e ano 2027 | Dados padronizados | ✅ Cardiologia, 08:00, R$ 520,00, lembrete em 02/01/2027 |
| Ficha vazia (real) | Só Enter | Envio bloqueado e orientação | ✅ `❌ A ficha está vazia...` sem chamar o Gemini |
| Texto sem agendamento (real) | Texto qualquer sem dados | Mensagem clara | ✅ `❌ Não encontrei nenhum dado de agendamento...` |
| Credencial ausente (simulado) | Sem arquivo `.env` | Informar sem expor dados | ✅ `❌ Arquivo .env não encontrado...` |
| Credencial inválida (real) | `GEMINI_API_KEY=chave-errada` | Fim controlado | ✅ `❌ O Google recusou a chave da API...`, código de saída 1, sem traceback |
| Falha de comunicação (real) | Proxy inexistente (`HTTPS_PROXY=http://127.0.0.1:9`) | Mensagem compreensível | ✅ `❌ Não foi possível conectar ao Gemini...` |
| Timeout (real) | `GEMINI_TIMEOUT_SEGUNDOS=0.001` | Mensagem de tempo esgotado | ✅ `❌ O Gemini demorou demais...` |
| Modelo inexistente (real) | `GEMINI_MODELO=modelo-que-nao-existe` | Mensagem de configuração | ✅ `❌ O modelo '...' não foi encontrado...` |
| Parâmetro inválido (real) | `GEMINI_TEMPERATURA=quente` | Bloqueio antes da chamada | ✅ Mensagem de configuração inválida |
| Resposta cortada (real) | `GEMINI_MAX_TOKENS=15` | Mensagem de formato inesperado | ✅ `❌ O Gemini respondeu num formato inesperado...` |
| Resposta vazia / não-JSON (simulado) | Gemini falso devolve `""` ou texto solto | Mensagem clara | ✅ Mensagens de resposta vazia e de formato inesperado |
| Data impossível (simulado) | `31/02` | Não calcular data errada | ✅ `[VERIFICAR: data '31/02']` |
| Log sem dados sensíveis (simulado) | Execução com nome, telefone, remédio e chave falsos | Nenhum desses no log | ✅ `test_log_nao_tem_dados_sensiveis` passa |
| Ambiente limpo (real) | Clone novo seguindo só o README | Instala e roda | ✅ Instalação ok, 61 testes, cards gerados |

---

## 4. Falhas e limitações

### Falha real 1: o LLM errou a data do lembrete
- **O que aconteceu:** no nível Básico, com a ficha incompleta (consulta "dia 15"), o lembrete de 24 h
  gerado pelo Gemini dizia "amanhã, dia 14/12", mas a consulta era em 15/12.
- **Como foi identificado:** conferindo a saída real do programa contra a ficha de exemplo.
- **Como foi tratado:** mudei a arquitetura no Intermediário. O Gemini só extrai os campos em JSON
  e o Python calcula a véspera e monta os textos. Há testes automáticos para as datas (véspera,
  virada de ano e data impossível).
- **Por que ainda permanece em parte:** o Gemini ainda **interpreta** a ficha. Se a ficha for muito
  confusa, ele pode ler um dado errado (ex.: trocar o dia). Por isso o atendente precisa conferir os
  cards antes de enviar.

### Falha real 2: modelo indisponível (erro 404)
- **O que aconteceu:** o modelo `gemini-2.5-flash` devolveu 404 para a minha conta nova.
- **Como foi identificado:** primeira execução real.
- **Como foi tratado:** troquei para `gemini-3.5-flash-lite`, o 404 virou uma mensagem clara
  ("modelo não encontrado") e o modelo passou a ser configurável no `.env`.
- **Por que permanece:** a lista de modelos depende do Google e pode mudar.

### Outras limitações
- Sem o ano na ficha, o programa supõe a **próxima vez** que a data acontece.
- O programa **não avisa** quando a consulta cai num domingo ou feriado (ex.: a ficha de teste
  "03/01/2027" é um domingo e passou sem alerta).
- Depende de internet e do limite do plano gratuito.
- **Não pode ser usado com dados reais de pacientes** no plano gratuito (o Google pode usar o
  conteúdo). Todos os testes usaram dados fictícios.
- No PowerShell 5.1, ler o log sem `-Encoding utf8` mostra os acentos quebrados (documentado no README).

---

## 5. Uso de IA

| Item | Descrição |
|---|---|
| **Ferramentas** | Claude, Antigravity e Gemini |
| **Tarefas delegadas** | Configuração do ambiente; IA utilizada no código; IA utilizada no apoio à edição do vídeo |
| **O que eu decidi** | A convenção de commits (semânticos, em pt-BR, com emoji), a estrutura do código em módulos e os serviços e LLMs usados (Gemini pelo Google AI Studio, GitHub) |
| **Resultado aproveitado** | Estrutura do código, tratamento de erros, testes com mock, logs e documentação |
| **Correções feitas** | Trocar o modelo após o 404; mudar o Básico para "LLM extrai + Python monta" depois do erro de data; corrigir um teste que recortava o card errado; corrigir o timeout (precisava ser número inteiro em milissegundos); documentar o `-Encoding utf8` do log |
| **Como verifiquei** | Rodando o programa de verdade com fichas fictícias, provocando cada erro (chave errada, sem `.env`, sem internet, timeout), rodando os 61 testes e instalando do zero num clone limpo seguindo só o README |

---

## 6. Reflexão final

O principal aprendizado foi aplicar um LLM em um caso real. A solução desenvolvida é simples, mas gera
valor ao economizar tempo da atendente e reduzir erros no processo. Também aprendi que a IA não precisa
executar todas as etapas da solução. Inicialmente, o Gemini gerava as mensagens completas, mas cometeu
erros na data dos lembretes. Quando passei a utilizá-lo apenas para extrair os dados e deixei os
cálculos de datas sob responsabilidade do Python, o resultado se tornou muito mais confiável.

A competência que mais desenvolvi foi o tratamento de erros e a realização de testes. Antes, eu focava
principalmente no cenário ideal de funcionamento. Neste projeto, precisei prever situações como falta
de internet, chave de API incorreta e respostas inválidas do modelo, e aprendi a validar essas situações
utilizando um Gemini simulado, sem depender de chamadas reais à API.

Trabalhar com IA acelerou significativamente o desenvolvimento, principalmente na configuração do
ambiente e na criação de testes. No entanto, foi necessário validar tudo por meio de execução prática,
pois nem sempre as sugestões funcionavam na primeira tentativa: enfrentei erros de modelo (404) e
falhas em testes que recortavam o card incorretamente. Com isso, aprendi que é fundamental compreender
cada parte da solução para conseguir explicar, validar e corrigir os problemas quando eles surgem.

O projeto resolve a etapa de geração das mensagens: a atendente cola as informações da ficha e recebe
os quatro textos prontos, seguindo o padrão da clínica. Para o uso no dia a dia, ainda seria necessário
adotar um serviço de IA adequado ao tratamento seguro de dados de saúde, atendendo à LGPD, e uma
interface mais amigável do que o terminal, melhorias que estavam fora do escopo do P0.

Se pudesse refazer o projeto, começaria pelo problema real desde o início, em vez de alterar o foco
durante o desenvolvimento. Na aplicação, acrescentaria avisos quando a consulta cair em um domingo ou
feriado e o processamento de várias fichas de uma vez, tornando a ferramenta mais prática para o uso
diário.
