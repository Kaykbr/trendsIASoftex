"""Testes da chamada ao Gemini com um cliente FALSO (mock): nenhuma chamada real à internet."""

import pytest
from google.genai import errors

import src.llm_client
from src.config import Config
from src.erros import (
    ConfiguracaoError,
    CredencialInvalidaError,
    FalhaComunicacaoError,
    LLMIndisponivelError,
    TempoEsgotadoError,
)
from src.llm_client import chamar_llm

CONFIG = Config(chave_api="chave-de-teste", modelo="modelo-teste", temperatura=0.3, max_tokens=321)


# Imitações dos erros de rede da biblioteca httpx2 (mesmos nomes de classe)
class TransportError(Exception): ...
class ConnectError(TransportError): ...
class TimeoutException(TransportError): ...
class ConnectTimeout(TimeoutException): ...


def gemini_falso(monkeypatch, *, erro=None, texto='{"paciente": "Ana"}'):
    """Troca o cliente do Gemini por um falso que devolve `texto` ou lança `erro`."""
    chamadas = []

    class RespostaFalsa:
        def __init__(self, texto):
            self.text = texto

    class ModelsFalso:
        def generate_content(self, **kwargs):
            chamadas.append(kwargs)
            if erro:
                raise erro
            return RespostaFalsa(texto)

    class ClienteFalso:
        def __init__(self, **kwargs):
            chamadas.append(kwargs)
            self.models = ModelsFalso()

    monkeypatch.setattr(src.llm_client.genai, "Client", ClienteFalso)
    return chamadas


def erro_api(classe, codigo, mensagem, status="ERRO", motivo=None):
    detalhes = [{"reason": motivo}] if motivo else []
    return classe(codigo, {"error": {"code": codigo, "message": mensagem, "status": status, "details": detalhes}})


def test_sucesso_e_parametros_enviados(monkeypatch):
    chamadas = gemini_falso(monkeypatch, texto='{"paciente": "Ana"}')
    assert chamar_llm("meu prompt", CONFIG) == '{"paciente": "Ana"}'

    criacao_do_cliente, pedido = chamadas
    assert criacao_do_cliente["api_key"] == "chave-de-teste"
    assert criacao_do_cliente["http_options"].timeout == 30000  # 30 s em milissegundos
    assert pedido["model"] == "modelo-teste"
    assert pedido["contents"] == "meu prompt"
    assert pedido["config"].temperature == 0.3
    assert pedido["config"].max_output_tokens == 321
    assert pedido["config"].response_mime_type == "application/json"


@pytest.mark.parametrize(
    "erro, esperado",
    [
        (erro_api(errors.ClientError, 400, "API key not valid.", "INVALID_ARGUMENT", "API_KEY_INVALID"), CredencialInvalidaError),
        (erro_api(errors.ClientError, 403, "Permission denied", "PERMISSION_DENIED"), CredencialInvalidaError),
        (erro_api(errors.ClientError, 404, "model not found", "NOT_FOUND"), ConfiguracaoError),
        (erro_api(errors.ClientError, 429, "quota exceeded", "RESOURCE_EXHAUSTED"), LLMIndisponivelError),
        (erro_api(errors.ServerError, 503, "overloaded", "UNAVAILABLE"), LLMIndisponivelError),
        (ConnectError("conexão recusada"), FalhaComunicacaoError),
        (ConnectionError("sem rede"), FalhaComunicacaoError),
        (ConnectTimeout("timed out"), TempoEsgotadoError),
        (TimeoutError(), TempoEsgotadoError),
    ],
)
def test_traduz_erros(monkeypatch, erro, esperado):
    gemini_falso(monkeypatch, erro=erro)
    with pytest.raises(esperado):
        chamar_llm("prompt", CONFIG)


def test_mensagem_de_erro_nao_mostra_a_chave(monkeypatch):
    gemini_falso(monkeypatch, erro=erro_api(errors.ClientError, 400, "API key not valid.", motivo="API_KEY_INVALID"))
    with pytest.raises(CredencialInvalidaError) as erro:
        chamar_llm("prompt", CONFIG)
    assert "chave-de-teste" not in str(erro.value)


def test_erro_desconhecido_nao_e_escondido(monkeypatch):
    gemini_falso(monkeypatch, erro=ValueError("bug"))
    with pytest.raises(ValueError):
        chamar_llm("prompt", CONFIG)
