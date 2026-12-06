"""Testes da montagem dos cards e do cálculo das datas (sem LLM)."""

from datetime import date

import pytest

from src.cards import interpretar_data, montar_cards
from src.prompt import CAMPOS

HOJE = date(2026, 12, 5)  # um sábado

DADOS_COMPLETOS = {
    "paciente": "João Pereira",
    "telefone": "(11) 90000-1234",
    "medico": "Dr. Marcos Lima",
    "especialidade": "Medicina do Esporte",
    "local": "Hospital Vida Centro",
    "endereco": "Av. Brasil, 1500",
    "data": "15/12",
    "hora": "09:30",
    "motivo": "quer começar a usar Mounjaro",
    "valor": "R$ 450,00",
}


@pytest.mark.parametrize(
    "texto, esperado",
    [
        ("15/12", date(2026, 12, 15)),
        ("5/12", date(2026, 12, 5)),  # hoje ainda vale
        ("05/01", date(2027, 1, 5)),  # já passou este ano -> ano que vem
        ("15/12/2027", date(2027, 12, 15)),
        ("31/02", None),  # data impossível
        ("amanhã", None),
        ("", None),
        (None, None),
    ],
)
def test_interpretar_data(texto, esperado):
    assert interpretar_data(texto, HOJE) == esperado


def secao(cards: str, titulo: str) -> str:
    """Devolve só o texto de um dos 4 cards."""
    depois_do_titulo = cards.split(titulo, 1)[1]
    return depois_do_titulo.split("\n===", 1)[0]  # até o título do próximo card


def test_lembrete_e_aviso_usam_datas_calculadas_pelo_python():
    cards = montar_cards(DADOS_COMPLETOS, HOJE)
    assert "LEMBRETE 24 HORAS ANTES (enviar em 14/12/2026)" in cards  # véspera
    assert "AVISO NO DIA DA CONSULTA (enviar em 15/12/2026)" in cards
    assert "amanhã, 15/12" in cards  # o erro do nível Básico foi "amanhã, dia 14/12"
    assert "terça-feira, 15/12/2026" in cards


def test_card_do_medico_nao_tem_endereco_nem_valor():
    medico = secao(montar_cards(DADOS_COMPLETOS, HOJE), "CARD PARA O MÉDICO")
    assert "João Pereira" in medico and "Mounjaro" in medico
    assert "Av. Brasil" not in medico
    assert "R$" not in medico


def test_mensagens_do_paciente_nao_citam_o_motivo():
    cards = montar_cards(DADOS_COMPLETOS, HOJE)
    para_o_paciente = cards.split("CONFIRMAÇÃO PARA O PACIENTE", 1)[1]
    assert "Mounjaro" not in para_o_paciente
    assert "Av. Brasil, 1500" in para_o_paciente
    assert "R$ 450,00" in para_o_paciente


def test_campos_faltando_viram_aviso_e_nao_sao_inventados():
    dados = dict.fromkeys(CAMPOS)
    dados.update(paciente="ana souza", data="15/12", hora="14:00")
    cards = montar_cards(dados, HOJE)
    assert cards.startswith("⚠️  Faltam na ficha:")
    assert "[FALTA: endereço]" in cards
    assert "[FALTA: valor]" in cards
    assert "Olá, Ana!" in cards


def test_data_invalida_pede_verificacao():
    dados = dict(DADOS_COMPLETOS, data="31/02")
    cards = montar_cards(dados, HOJE)
    assert "[VERIFICAR: data '31/02']" in cards
    assert "enviar em [defina a data da consulta]" in cards
