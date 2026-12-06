"""P0 - Cards de agendamento para a CRC (nível Avançado).

Problema: o atendente da CRC (central de relacionamento com o cliente) de uma clínica monta uma
ficha geral do paciente e, a partir dela, escreve à mão um card para o médico e as mensagens
para o paciente (confirmação, lembrete de 24 horas e aviso no dia).

Fluxo (cada etapa num módulo):
    config.py     -> carrega e valida o .env (chave e parâmetros do LLM)
    entrada.py    -> lê e valida a ficha digitada
    prompt.py     -> monta o pedido ao Gemini
    llm_client.py -> chama o Gemini e traduz os erros
    resposta.py   -> confere o JSON devolvido
    cards.py      -> monta os 4 cards e calcula as datas
    registro.py   -> log em logs/cards.log, sem dados sensíveis

Como rodar (na pasta do projeto):
    .venv\\Scripts\\python -m src.main
"""

import sys
import time
from datetime import date

from src.cards import montar_cards
from src.config import RAIZ, carregar_config
from src.entrada import ler_ficha, validar_ficha
from src.erros import ErroP0
from src.llm_client import chamar_llm
from src.prompt import montar_prompt
from src.registro import configurar_log, log
from src.resposta import interpretar_resposta


def configurar_terminal_utf8():
    """Garante acentos e emojis mesmo quando a saída vai para um arquivo ou pipe no Windows."""
    for fluxo in (sys.stdin, sys.stdout, sys.stderr):
        if hasattr(fluxo, "reconfigure"):
            fluxo.reconfigure(encoding="utf-8")


def executar() -> int:
    """Roda o fluxo completo. Devolve 0 se deu certo e 1 se houve erro."""
    log.info("início da execução")
    try:
        # A configuração vem primeiro: se faltar a chave, o usuário descobre
        # antes de perder tempo colando a ficha.
        config = carregar_config()
        log.info(
            "configuração: modelo=%s temperatura=%s max_tokens=%s timeout=%ss",
            config.modelo, config.temperatura, config.max_tokens, config.timeout_segundos,
        )

        ficha = validar_ficha(ler_ficha())
        log.info("ficha recebida: %d caracteres, %d linhas", len(ficha), ficha.count("\n") + 1)
        hoje = date.today()

        print("\nGerando os cards...\n")
        inicio = time.perf_counter()
        texto = chamar_llm(montar_prompt(ficha, hoje), config)
        log.info("resposta do Gemini em %.2f s (%d caracteres)", time.perf_counter() - inicio, len(texto or ""))

        dados = interpretar_resposta(texto)
        faltando = [campo for campo, valor in dados.items() if valor is None]
        log.info("campos extraídos: %d de %d; faltando: %s", len(dados) - len(faltando), len(dados), faltando or "nenhum")

        print(montar_cards(dados, hoje))
        log.info("fim: cards gerados")
        return 0

    except ErroP0 as erro:  # erros previstos: só a mensagem, sem traceback
        log.warning("erro previsto: %s", type(erro).__name__)
        print(f"\n❌ {erro}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:  # Ctrl+C
        log.warning("cancelado pelo usuário")
        print("\nOperação cancelada.", file=sys.stderr)
        return 1
    except Exception as erro:  # qualquer outra coisa: um bug nosso
        log.error("erro inesperado: %s", type(erro).__name__)
        print(f"\n❌ Erro inesperado ({type(erro).__name__}). Tente de novo.", file=sys.stderr)
        return 1


def main():
    configurar_terminal_utf8()
    configurar_log(RAIZ / "logs")
    sys.exit(executar())


if __name__ == "__main__":
    main()
