"""Apresentação: monta os 4 cards a partir dos dados extraídos.

Os textos são modelos fixos (o padrão da clínica) e as datas são calculadas pelo Python,
não pelo Gemini. Cada card leva só o que quem recebe precisa saber.
"""

import re
from datetime import date, timedelta

DIAS_DA_SEMANA = [
    "segunda-feira",
    "terça-feira",
    "quarta-feira",
    "quinta-feira",
    "sexta-feira",
    "sábado",
    "domingo",
]

NOMES_DOS_CAMPOS = {
    "paciente": "nome do paciente",
    "telefone": "telefone",
    "medico": "médico",
    "especialidade": "especialidade",
    "local": "local",
    "endereco": "endereço",
    "data": "data",
    "hora": "hora",
    "motivo": "motivo",
    "valor": "valor",
}


def falta(campo: str) -> str:
    return f"[FALTA: {NOMES_DOS_CAMPOS[campo]}]"


def interpretar_data(texto: str | None, hoje: date) -> date | None:
    """Aceita DD/MM ou DD/MM/AAAA. Sem ano, usa a próxima vez que essa data acontece."""
    if not texto:
        return None
    achado = re.fullmatch(r"(\d{1,2})/(\d{1,2})(?:/(\d{4}))?", texto.strip())
    if not achado:
        return None
    dia, mes, ano = achado.groups()
    try:
        if ano:
            return date(int(ano), int(mes), int(dia))
        data = date(hoje.year, int(mes), int(dia))
        if data < hoje:  # ex.: hoje é 20/12 e a ficha diz 05/01 -> é o ano que vem
            data = date(hoje.year + 1, int(mes), int(dia))
        return data
    except ValueError:  # data impossível, como 31/02
        return None


def formatar_data(data: date) -> str:
    return f"{DIAS_DA_SEMANA[data.weekday()]}, {data.strftime('%d/%m/%Y')}"


def montar_cards(dados: dict, hoje: date) -> str:
    # Para cada campo: o valor extraído ou o aviso [FALTA: ...]
    v = {campo: valor or falta(campo) for campo, valor in dados.items()}

    data_consulta = interpretar_data(dados["data"], hoje)
    if data_consulta:
        data_texto = formatar_data(data_consulta)
        data_curta = data_consulta.strftime("%d/%m")
        vespera = data_consulta - timedelta(days=1)
        enviar_lembrete = vespera.strftime("%d/%m/%Y") if vespera >= hoje else "hoje (a consulta é muito próxima)"
        enviar_aviso = data_consulta.strftime("%d/%m/%Y")
    else:
        # A data veio vazia ou num formato que não conseguimos entender
        data_texto = data_curta = f"[VERIFICAR: data '{dados['data']}']" if dados["data"] else falta("data")
        enviar_lembrete = enviar_aviso = "[defina a data da consulta]"

    primeiro_nome = dados["paciente"].split()[0].title() if dados["paciente"] else v["paciente"]
    medico = v["medico"] if not dados["especialidade"] else f"{v['medico']} ({dados['especialidade']})"
    local = f"{v['local']} – {v['endereco']}"

    faltando = [NOMES_DOS_CAMPOS[c] for c, valor in dados.items() if valor is None]
    aviso = f"⚠️  Faltam na ficha: {', '.join(faltando)}\n\n" if faltando else ""

    return f"""{aviso}=== 🩺 CARD PARA O MÉDICO ===
Paciente: {v['paciente']}
Telefone: {v['telefone']}
Data: {data_texto} às {v['hora']}
Motivo: {v['motivo']}

=== ✅ CONFIRMAÇÃO PARA O PACIENTE (enviar agora) ===
Olá, {primeiro_nome}! Sua consulta está confirmada.
📅 {data_texto} às {v['hora']}
👨‍⚕️ {medico}
📍 {local}
💰 Valor da consulta: {v['valor']}
Qualquer dúvida, é só responder esta mensagem.

=== ⏰ LEMBRETE 24 HORAS ANTES (enviar em {enviar_lembrete}) ===
Olá, {primeiro_nome}! Passando para lembrar que sua consulta é amanhã, {data_curta}, às {v['hora']}, com {v['medico']}.
📍 {local}
Caso não possa comparecer, avise a gente por aqui.

=== 📍 AVISO NO DIA DA CONSULTA (enviar em {enviar_aviso}) ===
Bom dia, {primeiro_nome}! Sua consulta é hoje, às {v['hora']}.
📍 {local}
Até já!"""
