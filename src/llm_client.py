"""Chamada ao Gemini e tradução dos erros técnicos para mensagens compreensíveis."""

from google import genai
from google.genai import errors, types

from src.config import Config
from src.erros import (
    ConfiguracaoError,
    CredencialInvalidaError,
    ErroP0,
    FalhaComunicacaoError,
    LLMIndisponivelError,
    TempoEsgotadoError,
)


def chamar_llm(prompt: str, config: Config) -> str | None:
    """Envia o prompt e devolve o texto da resposta (que deve ser um JSON)."""
    cliente = genai.Client(
        api_key=config.chave_api,
        http_options=types.HttpOptions(
            timeout=int(config.timeout_segundos * 1000),  # a biblioteca usa milissegundos
            retry_options=types.HttpRetryOptions(attempts=2),  # tenta de novo 1 vez
        ),
    )
    try:
        resposta = cliente.models.generate_content(
            model=config.modelo,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",  # responde em JSON, não em texto livre
                temperature=config.temperatura,
                max_output_tokens=config.max_tokens,
            ),
        )
    except errors.APIError as erro:
        # O Gemini recebeu o pedido e respondeu com um código de erro
        raise traduzir_erro_api(erro, config.modelo) from None
    except Exception as erro:
        # O pedido nem chegou ao Gemini (rede) ou demorou demais
        raise traduzir_erro_de_rede(erro) from None
    return resposta.text


def traduzir_erro_api(erro: errors.APIError, modelo: str) -> ErroP0:
    codigo = erro.code
    detalhes = str(erro.details)

    if codigo in (401, 403) or "API_KEY_INVALID" in detalhes or "API key not valid" in detalhes:
        return CredencialInvalidaError(
            "O Google recusou a chave da API (inválida, apagada ou sem permissão). "
            "Confira a GEMINI_API_KEY no .env ou crie uma nova em https://aistudio.google.com/apikey."
        )
    if codigo == 404:
        return ConfiguracaoError(
            f"O modelo '{modelo}' não foi encontrado ou não está disponível para a sua conta."
        )
    if codigo == 429:
        return LLMIndisponivelError(
            "O limite de uso do plano gratuito do Gemini foi atingido. Espere um minuto e tente de novo."
        )
    if codigo >= 500:
        return LLMIndisponivelError(
            f"O Gemini está indisponível no momento (erro {codigo}). Tente de novo em alguns minutos."
        )
    return LLMIndisponivelError(f"O Gemini recusou o pedido (erro {codigo} {erro.status}).")


def traduzir_erro_de_rede(erro: Exception) -> Exception:
    # Os erros de rede vêm da biblioteca httpx2, usada por dentro do google-genai.
    # Olhamos o nome das classes para não depender de importar essa biblioteca.
    nomes = {classe.__name__ for classe in type(erro).__mro__}

    if "TimeoutException" in nomes or isinstance(erro, TimeoutError):
        return TempoEsgotadoError(
            "O Gemini demorou demais para responder (tempo limite esgotado). Tente de novo."
        )
    if "TransportError" in nomes or isinstance(erro, ConnectionError):
        return FalhaComunicacaoError(
            "Não foi possível conectar ao Gemini. Verifique sua conexão com a internet e tente de novo."
        )
    return erro  # erro inesperado: deixa passar para o main.py tratar
