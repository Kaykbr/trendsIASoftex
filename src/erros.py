"""Erros esperados do programa.

Cada erro já carrega uma mensagem pronta para o usuário. O main.py captura todos eles
(pela classe-mãe ErroP0) e mostra só a mensagem, sem o traceback do Python.
"""


class ErroP0(Exception):
    """Classe-mãe: qualquer erro previsto, com mensagem compreensível."""


class EntradaInvalidaError(ErroP0):
    """A ficha digitada está vazia, grande demais ou sem dados de agendamento."""


class ConfiguracaoError(ErroP0):
    """O .env está ausente ou tem algum valor inválido (ex.: modelo inexistente)."""


class CredencialAusenteError(ConfiguracaoError):
    """A chave GEMINI_API_KEY não foi informada."""


class CredencialInvalidaError(ErroP0):
    """O Google recusou a chave (inválida, revogada ou sem permissão)."""


class LLMIndisponivelError(ErroP0):
    """O Gemini está fora do ar, sobrecarregado ou o limite gratuito acabou."""


class FalhaComunicacaoError(ErroP0):
    """Não foi possível conectar ao Gemini (sem internet, proxy, firewall...)."""


class TempoEsgotadoError(ErroP0):
    """O Gemini demorou mais que o tempo limite para responder."""


class RespostaInvalidaError(ErroP0):
    """O Gemini respondeu vazio ou num formato diferente do JSON combinado."""
