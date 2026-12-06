"""Configuração comum dos testes.

Nenhum teste chama o Gemini de verdade nem lê o seu .env real: antes de cada teste, as
variáveis do Gemini são apagadas e a "raiz do projeto" passa a ser uma pasta temporária vazia.
"""

import os

import pytest

import src.config

VARIAVEIS = [
    "GEMINI_API_KEY",
    "GEMINI_MODELO",
    "GEMINI_TEMPERATURA",
    "GEMINI_MAX_TOKENS",
    "GEMINI_TIMEOUT_SEGUNDOS",
]


@pytest.fixture(autouse=True)
def ambiente_isolado(monkeypatch, tmp_path):
    for nome in VARIAVEIS:
        monkeypatch.delenv(nome, raising=False)
    monkeypatch.setattr(src.config, "RAIZ", tmp_path)
    yield
    # O load_dotenv escreve direto no os.environ; limpamos para não vazar para o próximo teste
    for nome in VARIAVEIS:
        os.environ.pop(nome, None)


@pytest.fixture
def chave_falsa():
    return "chave-de-teste-123"
