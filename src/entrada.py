"""Captura e validação da ficha do paciente digitada no terminal."""

from src.erros import EntradaInvalidaError

LIMITE_CARACTERES = 5000


def ler_ficha(ler=input) -> str:
    """Lê várias linhas até uma linha vazia (ou o fim da entrada).

    O parâmetro `ler` existe para os testes poderem simular o teclado.
    """
    print("Cole a ficha do paciente. Para terminar, deixe uma linha vazia e pressione Enter:")
    linhas = []
    while True:
        try:
            linha = ler()
        except EOFError:  # entrada acabou (ex.: ficha vinda de um arquivo)
            break
        if linha.strip() == "":
            break
        linhas.append(linha)
    return "\n".join(linhas)


def validar_ficha(ficha: str) -> str:
    """Bloqueia ficha vazia ou grande demais ANTES de gastar uma chamada ao Gemini."""
    ficha = ficha.strip()
    if not ficha:
        raise EntradaInvalidaError(
            "A ficha está vazia. Cole os dados do paciente (nome, telefone, médico, "
            "data, hora, local, motivo e valor) e tente de novo."
        )
    if len(ficha) > LIMITE_CARACTERES:
        raise EntradaInvalidaError(
            f"A ficha tem {len(ficha)} caracteres; o limite é {LIMITE_CARACTERES}. "
            "Cole a ficha de um paciente por vez."
        )
    return ficha
