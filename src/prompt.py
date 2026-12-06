"""Preparação da solicitação (prompt) enviada ao Gemini.

Decisão: o Gemini só EXTRAI os dados da ficha em JSON. Quem monta as mensagens e calcula
as datas é o Python (src/cards.py). No nível Básico o próprio Gemini escrevia as mensagens
e errou a data do lembrete de 24h ("amanhã, dia 14/12" para uma consulta em 15/12).
"""

from datetime import date

# Campos que o Gemini deve devolver (as chaves do JSON)
CAMPOS = [
    "paciente",
    "telefone",
    "medico",
    "especialidade",
    "local",
    "endereco",
    "data",
    "hora",
    "motivo",
    "valor",
]

PROMPT = """Você extrai dados de fichas de agendamento da CRC (central de relacionamento com o
cliente) de uma clínica. Hoje é {hoje}.

Leia a ficha abaixo e responda SOMENTE com um objeto JSON com exatamente estas chaves:
- "paciente": nome completo do paciente
- "telefone": telefone do paciente
- "medico": nome do médico, com "Dr." ou "Dra."
- "especialidade": especialidade do médico (ex.: "Medicina do Esporte")
- "local": nome do hospital, clínica ou unidade
- "endereco": endereço do local
- "data": data da consulta no formato DD/MM (ou DD/MM/AAAA, se a ficha tiver o ano)
- "hora": hora da consulta no formato HH:MM
- "motivo": motivo da consulta e interesse do paciente, em uma frase curta
- "valor": valor da consulta no formato "R$ 0,00"

Regras:
- Use SOMENTE o que está escrito na ficha. Nunca invente nem deduza dados que não estão nela.
- Se uma informação não estiver na ficha, use null.
- Não calcule datas: copie a data como está na ficha, apenas no formato pedido.

Ficha:
\"\"\"
{ficha}
\"\"\"
"""


def montar_prompt(ficha: str, hoje: date) -> str:
    return PROMPT.format(hoje=hoje.strftime("%d/%m/%Y"), ficha=ficha)
