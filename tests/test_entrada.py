"""Testes da captura e validação da ficha (sem LLM)."""

import pytest

from src.entrada import LIMITE_CARACTERES, ler_ficha, validar_ficha
from src.erros import EntradaInvalidaError


def teclado(*linhas):
    """Simula o usuário digitando as linhas, uma por vez."""
    fila = iter(linhas)

    def ler():
        try:
            return next(fila)
        except StopIteration:
            raise EOFError

    return ler


def test_le_ate_a_linha_vazia():
    ficha = ler_ficha(teclado("Paciente: Ana", "Dia 15/12", "", "isso não entra"))
    assert ficha == "Paciente: Ana\nDia 15/12"


def test_le_ate_o_fim_da_entrada():
    assert ler_ficha(teclado("Paciente: Ana")) == "Paciente: Ana"


@pytest.mark.parametrize("ficha", ["", "   ", "\n\n", " \t \n "])
def test_bloqueia_ficha_vazia(ficha):
    with pytest.raises(EntradaInvalidaError, match="vazia"):
        validar_ficha(ficha)


def test_bloqueia_ficha_grande_demais():
    with pytest.raises(EntradaInvalidaError, match="limite"):
        validar_ficha("a" * (LIMITE_CARACTERES + 1))


def test_aceita_ficha_valida_e_tira_espacos_das_pontas():
    assert validar_ficha("  Paciente: Ana  \n") == "Paciente: Ana"
