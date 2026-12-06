"""P0 - Cards de agendamento para a CRC (nível Básico).

Problema: o atendente da CRC (central de relacionamento com o cliente) de uma clínica monta uma
ficha geral do paciente e, a partir dela, escreve à mão um card para o médico e as mensagens
para o paciente (confirmação, lembrete de 24 horas e aviso no dia).

Fluxo: lê a ficha no terminal -> monta o pedido -> envia ao Gemini -> mostra os cards.

Como rodar (na pasta do projeto):
    .venv\\Scripts\\python -m src.main
"""

import os
from datetime import date

from dotenv import load_dotenv
from google import genai

MODELO = "gemini-3.5-flash-lite"

PROMPT = """Você ajuda o atendente da CRC (central de relacionamento com o cliente) de uma clínica.
Hoje é {hoje}.

A partir da ficha do paciente abaixo, escreva as 4 mensagens a seguir, nesta ordem e com
exatamente estes títulos:

=== CARD PARA O MÉDICO ===
Somente: nome do paciente, telefone, data, hora e motivo da consulta.
Não coloque endereço nem valor (o médico já sabe onde atende).

=== CARD PARA O PACIENTE (CONFIRMAÇÃO) ===
Mensagem cordial de WhatsApp com: nome do paciente, data, hora, médico e especialidade,
local com endereço e valor da consulta.
Não cite medicamentos nem detalhes do motivo da consulta (a mensagem pode aparecer na tela
bloqueada do celular).

=== LEMBRETE 24 HORAS ANTES ===
Mensagem curta lembrando que a consulta é amanhã, com hora, médico e local com endereço.

=== AVISO NO DIA DA CONSULTA ===
Mensagem curta lembrando que a consulta é hoje, com hora e local com endereço.

Regras:
- Use SOMENTE as informações da ficha. Nunca invente endereço, valor, médico, data ou hora.
- Se faltar alguma informação, escreva [FALTA: nome da informação] no lugar dela.
- Datas no formato DD/MM e horas no formato HH:MM.

Ficha do paciente:
\"\"\"
{ficha}
\"\"\"
"""


def main():
    # 1. Carrega a chave do arquivo .env (ela não fica escrita no código)
    load_dotenv()
    chave = os.getenv("GEMINI_API_KEY")

    # 2. Lê a ficha, que tem várias linhas; uma linha vazia encerra
    print("Cole a ficha do paciente. Para terminar, deixe uma linha vazia e pressione Enter:")
    linhas = []
    while True:
        linha = input()
        if linha == "":
            break
        linhas.append(linha)
    ficha = "\n".join(linhas)

    # 3. Monta o pedido (prompt) e envia ao Gemini
    pedido = PROMPT.format(hoje=date.today().strftime("%d/%m/%Y"), ficha=ficha)
    cliente = genai.Client(api_key=chave)
    resposta = cliente.models.generate_content(model=MODELO, contents=pedido)

    # 4. Mostra os cards
    print()
    print(resposta.text)


if __name__ == "__main__":
    main()
