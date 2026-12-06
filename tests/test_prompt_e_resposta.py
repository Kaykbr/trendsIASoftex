"""Testes da montagem do prompt e do tratamento da resposta do Gemini (sem LLM)."""

from datetime import date

import pytest

from src.erros import EntradaInvalidaError, RespostaInvalidaError
from src.prompt import CAMPOS, montar_prompt
from src.resposta import interpretar_resposta


def test_prompt_tem_a_ficha_a_data_e_todos_os_campos():
    prompt = montar_prompt("Paciente: Ana, dia 15", date(2026, 12, 5))
    assert "Paciente: Ana, dia 15" in prompt
    assert "05/12/2026" in prompt
    for campo in CAMPOS:
        assert f'"{campo}"' in prompt


def test_resposta_valida_e_campos_ausentes_viram_none():
    dados = interpretar_resposta('{"paciente": "Ana Souza", "valor": "R$ 380,00", "endereco": null}')
    assert dados["paciente"] == "Ana Souza"
    assert dados["valor"] == "R$ 380,00"
    assert dados["endereco"] is None
    assert dados["telefone"] is None  # nem veio no JSON
    assert set(dados) == set(CAMPOS)


def test_aceita_json_dentro_de_bloco_de_codigo():
    dados = interpretar_resposta('```json\n{"paciente": "Ana"}\n```')
    assert dados["paciente"] == "Ana"


def test_converte_numeros_e_textos_nulos():
    dados = interpretar_resposta('{"paciente": "Ana", "valor": 380, "hora": "null", "local": "  "}')
    assert dados["valor"] == "380"
    assert dados["hora"] is None
    assert dados["local"] is None


@pytest.mark.parametrize("texto", [None, "", "   "])
def test_resposta_vazia(texto):
    with pytest.raises(RespostaInvalidaError, match="vazia"):
        interpretar_resposta(texto)


@pytest.mark.parametrize(
    "texto",
    [
        "Claro! Aqui estão os cards...",  # texto livre
        '["paciente", "Ana"]',  # JSON, mas é uma lista
        '{"cor": "azul"}',  # JSON sem nenhum campo da ficha
        '{"paciente": "Ana"',  # JSON cortado no meio
    ],
)
def test_resposta_em_formato_inesperado(texto):
    with pytest.raises(RespostaInvalidaError, match="formato inesperado"):
        interpretar_resposta(texto)


def test_ficha_sem_nenhum_dado():
    with pytest.raises(EntradaInvalidaError, match="Não encontrei"):
        interpretar_resposta('{"paciente": null, "data": null}')
