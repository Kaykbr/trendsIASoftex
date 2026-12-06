"""Tratamento da resposta do Gemini: confere se veio um JSON no formato combinado."""

import json

from src.erros import EntradaInvalidaError, RespostaInvalidaError
from src.prompt import CAMPOS


def interpretar_resposta(texto: str | None) -> dict:
    """Transforma o texto do Gemini em um dicionário com todos os CAMPOS.

    Campos que faltaram viram None (o cards.py mostra [FALTA: ...] no lugar).
    """
    if texto is None or not texto.strip():
        raise RespostaInvalidaError("O Gemini devolveu uma resposta vazia. Tente de novo.")

    texto = remover_bloco_de_codigo(texto.strip())

    try:
        dados = json.loads(texto)
    except json.JSONDecodeError:
        raise RespostaInvalidaError(
            "O Gemini respondeu num formato inesperado (não veio o JSON combinado). Tente de novo."
        ) from None

    if not isinstance(dados, dict) or not any(campo in dados for campo in CAMPOS):
        raise RespostaInvalidaError(
            "O Gemini respondeu num formato inesperado (o JSON não tem os campos da ficha). "
            "Tente de novo."
        )

    resultado = {campo: normalizar(dados.get(campo)) for campo in CAMPOS}

    if all(valor is None for valor in resultado.values()):
        raise EntradaInvalidaError(
            "Não encontrei nenhum dado de agendamento na ficha. Confira se colou a ficha certa."
        )
    return resultado


def remover_bloco_de_codigo(texto: str) -> str:
    """Às vezes o modelo cerca o JSON com ```json ... ```; aqui tiramos essa moldura."""
    if texto.startswith("```"):
        linhas = texto.splitlines()
        linhas = linhas[1:]  # tira a linha ```json
        if linhas and linhas[-1].strip().startswith("```"):
            linhas = linhas[:-1]
        texto = "\n".join(linhas)
    return texto


def normalizar(valor) -> str | None:
    """Converte o valor para texto; vazio, "null" e afins viram None."""
    if valor is None:
        return None
    texto = str(valor).strip()
    if texto.lower() in ("", "null", "none", "n/a"):
        return None
    return texto
