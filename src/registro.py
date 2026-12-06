"""Logs simples em arquivo (logs/cards.log).

Regra de ouro: o log registra O QUE ACONTECEU, nunca O CONTEÚDO. Não entram chave da API,
nome, telefone, motivo da consulta nem o texto da ficha; só tamanhos, tempos, nomes de
campos e tipos de erro.
"""

import logging
from pathlib import Path

NOME_DO_LOGGER = "cards_crc"

log = logging.getLogger(NOME_DO_LOGGER)
log.addHandler(logging.NullHandler())  # sem configurar, o log não escreve nada (ex.: nos testes)
log.propagate = False  # não mistura com os logs internos das bibliotecas


def configurar_log(pasta: Path) -> Path:
    """Liga o log no arquivo pasta/cards.log e devolve o caminho dele."""
    pasta.mkdir(parents=True, exist_ok=True)
    arquivo = pasta / "cards.log"

    handler = logging.FileHandler(arquivo, encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s | %(levelname)-7s | %(message)s"))

    log.handlers = [handler]
    log.setLevel(logging.INFO)
    return arquivo
