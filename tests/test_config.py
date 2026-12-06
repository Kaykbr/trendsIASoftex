"""Testes do carregamento da configuração (.env), sem LLM."""

import pytest

import src.config
from src.config import carregar_config
from src.erros import ConfiguracaoError, CredencialAusenteError


def criar_env(conteudo: str):
    (src.config.RAIZ / ".env").write_text(conteudo, encoding="utf-8")


def test_sem_arquivo_env():
    with pytest.raises(CredencialAusenteError, match="não encontrado"):
        carregar_config()


def test_chave_vazia_no_env():
    criar_env("GEMINI_API_KEY=\n")
    with pytest.raises(CredencialAusenteError, match="vazia"):
        carregar_config()


def test_chave_com_texto_de_exemplo():
    criar_env("GEMINI_API_KEY=cole_sua_chave_aqui\n")
    with pytest.raises(ConfiguracaoError, match="texto de exemplo"):
        carregar_config()


def test_chave_com_espaco(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "minha chave")
    with pytest.raises(ConfiguracaoError, match="espaços ou aspas"):
        carregar_config()


def test_valores_padrao(chave_falsa):
    criar_env(f"GEMINI_API_KEY={chave_falsa}\n")
    config = carregar_config()
    assert config.chave_api == chave_falsa
    assert config.modelo == "gemini-3.5-flash-lite"
    assert config.temperatura == 0.2
    assert config.max_tokens == 1024
    assert config.timeout_segundos == 30


def test_parametros_lidos_do_env(chave_falsa):
    criar_env(
        f"GEMINI_API_KEY={chave_falsa}\n"
        "GEMINI_MODELO=outro-modelo\n"
        "GEMINI_TEMPERATURA=0,7\n"
        "GEMINI_MAX_TOKENS=500\n"
        "GEMINI_TIMEOUT_SEGUNDOS=10\n"
    )
    config = carregar_config()
    assert (config.modelo, config.temperatura, config.max_tokens, config.timeout_segundos) == (
        "outro-modelo", 0.7, 500, 10,
    )


@pytest.mark.parametrize(
    "linha",
    [
        "GEMINI_TEMPERATURA=quente",
        "GEMINI_TEMPERATURA=5",
        "GEMINI_MAX_TOKENS=0",
        "GEMINI_MAX_TOKENS=1.5",
        "GEMINI_TIMEOUT_SEGUNDOS=-1",
    ],
)
def test_parametro_invalido(chave_falsa, linha):
    criar_env(f"GEMINI_API_KEY={chave_falsa}\n{linha}\n")
    with pytest.raises(ConfiguracaoError, match="precisa ser"):
        carregar_config()


def test_chave_nao_aparece_no_print_da_config(chave_falsa):
    criar_env(f"GEMINI_API_KEY={chave_falsa}\n")
    assert chave_falsa not in repr(carregar_config())
