"""Testes do fluxo completo e dos logs, com o Gemini simulado (sem chamada real)."""

import json

import pytest

import src.main
from src.config import Config
from src.erros import CredencialInvalidaError
from src.registro import configurar_log

CHAVE = "chave-super-secreta-123"
FICHA = "Paciente: João Pereira - tel (11) 90000-1234\nDr. Marcos Lima, dia 15/12 às 9h30\nquer usar Mounjaro"
RESPOSTA_DO_GEMINI = json.dumps(
    {
        "paciente": "João Pereira",
        "telefone": "(11) 90000-1234",
        "medico": "Dr. Marcos Lima",
        "data": "15/12",
        "hora": "09:30",
        "motivo": "quer usar Mounjaro",
    }
)


@pytest.fixture
def fluxo(monkeypatch):
    """Prepara o main.py com configuração, ficha e Gemini falsos."""
    monkeypatch.setattr(src.main, "carregar_config", lambda: Config(chave_api=CHAVE))
    monkeypatch.setattr(src.main, "ler_ficha", lambda: FICHA)

    def usar_gemini(resposta=RESPOSTA_DO_GEMINI, erro=None):
        def chamar_llm_falso(prompt, config):
            if erro:
                raise erro
            return resposta

        monkeypatch.setattr(src.main, "chamar_llm", chamar_llm_falso)

    return usar_gemini


def test_fluxo_completo_gera_os_cards(fluxo, capsys):
    fluxo()
    assert src.main.executar() == 0
    saida = capsys.readouterr().out
    assert "CARD PARA O MÉDICO" in saida
    assert "Olá, João!" in saida
    assert "[FALTA: endereço]" in saida


def test_erro_previsto_mostra_mensagem_curta_sem_traceback(fluxo, capsys):
    fluxo(erro=CredencialInvalidaError("O Google recusou a chave da API."))
    assert src.main.executar() == 1
    erro = capsys.readouterr().err
    assert "❌ O Google recusou a chave da API." in erro
    assert "Traceback" not in erro
    assert CHAVE not in erro


def test_resposta_quebrada_do_gemini(fluxo, capsys):
    fluxo(resposta="isso não é JSON")
    assert src.main.executar() == 1
    assert "formato inesperado" in capsys.readouterr().err


def test_log_nao_tem_dados_sensiveis(fluxo, tmp_path):
    arquivo = configurar_log(tmp_path)
    fluxo()
    src.main.executar()
    fluxo(erro=CredencialInvalidaError("O Google recusou a chave da API."))
    src.main.executar()

    log = arquivo.read_text(encoding="utf-8")
    assert "resposta do Gemini em" in log  # o log registrou o que aconteceu...
    assert "erro previsto: CredencialInvalidaError" in log
    for dado_sensivel in [CHAVE, "João", "Pereira", "90000-1234", "Mounjaro", "Marcos"]:
        assert dado_sensivel not in log  # ...mas não o conteúdo
