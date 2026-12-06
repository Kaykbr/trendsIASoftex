"""P0 - Cards de agendamento para a CRC (nível Intermediário).

Problema: o atendente da CRC (central de relacionamento com o cliente) de uma clínica monta uma
ficha geral do paciente e, a partir dela, escreve à mão um card para o médico e as mensagens
para o paciente (confirmação, lembrete de 24 horas e aviso no dia).

Fluxo (cada etapa num módulo):
    config.py     -> carrega e valida o .env
    entrada.py    -> lê e valida a ficha digitada
    prompt.py     -> monta o pedido ao Gemini
    llm_client.py -> chama o Gemini e traduz os erros
    resposta.py   -> confere o JSON devolvido
    cards.py      -> monta os 4 cards e calcula as datas

Como rodar (na pasta do projeto):
    .venv\\Scripts\\python -m src.main
"""

import sys
from datetime import date

from src.cards import montar_cards
from src.config import carregar_config
from src.entrada import ler_ficha, validar_ficha
from src.erros import ErroP0
from src.llm_client import chamar_llm
from src.prompt import montar_prompt
from src.resposta import interpretar_resposta


def configurar_terminal_utf8():
    """Garante acentos e emojis mesmo quando a saída vai para um arquivo ou pipe no Windows."""
    for fluxo in (sys.stdin, sys.stdout, sys.stderr):
        if hasattr(fluxo, "reconfigure"):
            fluxo.reconfigure(encoding="utf-8")


def executar() -> int:
    """Roda o fluxo completo. Devolve 0 se deu certo e 1 se houve erro."""
    try:
        # A configuração vem primeiro: se faltar a chave, o usuário descobre
        # antes de perder tempo colando a ficha.
        config = carregar_config()
        ficha = validar_ficha(ler_ficha())
        hoje = date.today()

        print("\nGerando os cards...\n")
        texto = chamar_llm(montar_prompt(ficha, hoje), config)
        dados = interpretar_resposta(texto)

        print(montar_cards(dados, hoje))
        return 0

    except ErroP0 as erro:  # erros previstos: só a mensagem, sem traceback
        print(f"\n❌ {erro}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:  # Ctrl+C
        print("\nOperação cancelada.", file=sys.stderr)
        return 1
    except Exception as erro:  # qualquer outra coisa: um bug nosso
        print(f"\n❌ Erro inesperado ({type(erro).__name__}). Tente de novo.", file=sys.stderr)
        return 1


def main():
    configurar_terminal_utf8()
    sys.exit(executar())


if __name__ == "__main__":
    main()
