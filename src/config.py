"""Carregamento e validação da configuração (arquivo .env).

Todos os parâmetros do LLM ficam no .env: dá para trocar o modelo, a temperatura, o limite de
tokens e o tempo limite sem mexer no código. Se um parâmetro não estiver no .env, vale o padrão.
"""

import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv

from src.erros import ConfiguracaoError, CredencialAusenteError

# Pasta raiz do projeto (onde ficam o .env e o .env.example)
RAIZ = Path(__file__).resolve().parent.parent

TEXTO_DE_EXEMPLO = "cole_sua_chave_aqui"

# Valores usados quando o parâmetro não está no .env
PADRAO_MODELO = "gemini-3.5-flash-lite"
PADRAO_TEMPERATURA = 0.2  # baixa: para extrair dados queremos respostas estáveis, não criativas
PADRAO_MAX_TOKENS = 1024  # o JSON da ficha tem poucas centenas de tokens
PADRAO_TIMEOUT_SEGUNDOS = 30.0


@dataclass(frozen=True)
class Config:
    # repr=False: se alguém der print(config), a chave NÃO aparece na tela nem no log
    chave_api: str = field(repr=False)
    modelo: str = PADRAO_MODELO
    temperatura: float = PADRAO_TEMPERATURA
    max_tokens: int = PADRAO_MAX_TOKENS
    timeout_segundos: float = PADRAO_TIMEOUT_SEGUNDOS


def carregar_config() -> Config:
    """Lê o .env e confere cada valor. Nunca mostra o valor da chave nas mensagens."""
    arquivo_env = RAIZ / ".env"
    # Se a variável já existir no terminal, ela vale mais que o .env (útil para testes)
    load_dotenv(arquivo_env)

    return Config(
        chave_api=ler_chave(arquivo_env),
        modelo=ler_texto("GEMINI_MODELO", PADRAO_MODELO),
        temperatura=ler_numero("GEMINI_TEMPERATURA", PADRAO_TEMPERATURA, minimo=0, maximo=2),
        max_tokens=int(ler_numero("GEMINI_MAX_TOKENS", PADRAO_MAX_TOKENS, minimo=1, maximo=65536, inteiro=True)),
        timeout_segundos=ler_numero("GEMINI_TIMEOUT_SEGUNDOS", PADRAO_TIMEOUT_SEGUNDOS, minimo=0.001, maximo=600),
    )


def ler_chave(arquivo_env: Path) -> str:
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
    return chave


def ler_texto(nome: str, padrao: str) -> str:
    valor = os.getenv(nome, "").strip()
    return valor or padrao


def ler_numero(nome: str, padrao: float, minimo: float, maximo: float, inteiro: bool = False) -> float:
    texto = os.getenv(nome, "").strip()
    if not texto:
        return padrao

    tipo = "um número inteiro" if inteiro else "um número"
    try:
        # Aceita vírgula ou ponto como separador decimal (0,7 ou 0.7)
        valor = int(texto) if inteiro else float(texto.replace(",", "."))
    except ValueError:
        raise ConfiguracaoError(
            f"{nome} no .env precisa ser {tipo} entre {minimo:g} e {maximo:g} (veio '{texto}')."
        ) from None

    if not minimo <= valor <= maximo:
        raise ConfiguracaoError(
            f"{nome} no .env precisa ser {tipo} entre {minimo:g} e {maximo:g} (veio '{texto}')."
        )
    return valor
