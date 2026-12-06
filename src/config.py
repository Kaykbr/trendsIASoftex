"""Carregamento e validação da configuração (arquivo .env)."""

import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv

from src.erros import ConfiguracaoError, CredencialAusenteError

# Pasta raiz do projeto (onde ficam o .env e o .env.example)
RAIZ = Path(__file__).resolve().parent.parent

MODELO = "gemini-3.5-flash-lite"
TIMEOUT_SEGUNDOS = 30
TEXTO_DE_EXEMPLO = "cole_sua_chave_aqui"


@dataclass(frozen=True)
class Config:
    # repr=False: se alguém der print(config), a chave NÃO aparece na tela
    chave_api: str = field(repr=False)
    modelo: str
    timeout_segundos: int


def carregar_config() -> Config:
    """Lê o .env e confere a chave. Nunca mostra o valor da chave nas mensagens."""
    arquivo_env = RAIZ / ".env"
    # Se a variável já existir no terminal, ela vale mais que o .env (útil para testes)
    load_dotenv(arquivo_env)

    chave = os.getenv("GEMINI_API_KEY", "").strip()

    if not chave:
        if not arquivo_env.exists():
            raise CredencialAusenteError(
                "Arquivo .env não encontrado. Crie-o a partir do modelo com "
                "'copy .env.example .env' e coloque sua chave em GEMINI_API_KEY."
            )
        raise CredencialAusenteError(
            "A chave GEMINI_API_KEY está vazia no arquivo .env. "
            "Crie uma chave em https://aistudio.google.com/apikey e cole no .env."
        )

    if chave == TEXTO_DE_EXEMPLO:
        raise ConfiguracaoError(
            "A GEMINI_API_KEY no .env ainda está com o texto de exemplo. "
            "Troque pelo valor da sua chave."
        )

    if " " in chave or chave[0] in "\"'":
        raise ConfiguracaoError(
            "A GEMINI_API_KEY no .env tem espaços ou aspas. "
            "Deixe a linha assim: GEMINI_API_KEY=sua_chave (sem aspas e sem espaços)."
        )

    return Config(chave_api=chave, modelo=MODELO, timeout_segundos=TIMEOUT_SEGUNDOS)
