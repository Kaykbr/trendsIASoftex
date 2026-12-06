"""P0 - Organizador de anotações (nível Básico).

Fluxo: lê a anotação no terminal -> monta o pedido -> envia ao Gemini -> mostra a lista de tarefas.

Como rodar (na pasta do projeto, com o .venv ativado):
    python -m src.main
"""

import os
from datetime import date

from dotenv import load_dotenv
from google import genai

MODELO = "gemini-3.5-flash-lite"

PROMPT = """Você organiza anotações soltas em listas de tarefas.
Hoje é {hoje}.

Leia a anotação abaixo e extraia SOMENTE as tarefas (coisas que alguém precisa fazer).
Para cada tarefa, informe:
- a prioridade (ALTA, MÉDIA ou BAIXA), considerando prazos e urgência;
- o prazo em formato DD/MM, se der para deduzir (ex.: "amanhã", "sexta"); senão, escreva "sem prazo".

Responda só com a lista, ordenada da prioridade mais alta para a mais baixa, neste formato:
1. [ALTA] Tarefa (prazo: DD/MM)

Se não houver nenhuma tarefa, responda apenas: Nenhuma tarefa encontrada.

Anotação:
\"\"\"
{texto}
\"\"\"
"""


def main():
    # 1. Carrega a chave do arquivo .env (ela não fica escrita no código)
    load_dotenv()
    chave = os.getenv("GEMINI_API_KEY")

    # 2. Lê a anotação, que pode ter várias linhas; uma linha vazia encerra
    print("Cole sua anotação. Para terminar, deixe uma linha vazia e pressione Enter:")
    linhas = []
    while True:
        linha = input()
        if linha == "":
            break
        linhas.append(linha)
    texto = "\n".join(linhas)

    # 3. Monta o pedido (prompt) e envia ao Gemini
    pedido = PROMPT.format(hoje=date.today().strftime("%d/%m/%Y"), texto=texto)
    cliente = genai.Client(api_key=chave)
    resposta = cliente.models.generate_content(model=MODELO, contents=pedido)

    # 4. Mostra o resultado
    print("\n=== Lista de tarefas ===")
    print(resposta.text)


if __name__ == "__main__":
    main()
