from src.exceptions import ErroEntradaInvalida


def capturar_entrada() -> str:
    """Captura e valida o relato do usuário via terminal, impedindo entradas vazias."""
    print("=== REGISTRO DE MANEJO SANITÁRIO ANIMAL ===")
    relato = input("\nDigite o relato do tratamento ou aplicação realizada: ").strip()

    if not relato:
        raise ErroEntradaInvalida(
            "Entrada vazia detectada. Nenhum dado foi enviado ao modelo. "
            "Informe o animal, os sintomas e o procedimento realizado."
        )

    if len(relato) < 5:
        raise ErroEntradaInvalida(
            "O relato informado é muito curto para análise veterinária. "
            "Forneça mais detalhes sobre o manejo realizado."
        )

    return relato


def apresentar_resultado(relatorio_estruturado: str) -> None:
    """Exibe o relatório técnico estruturado de forma legível."""
    print("\n--- RELATÓRIO DE MANEJO SANITÁRIO ---")
    print(relatorio_estruturado)
    print("-------------------------------------")


def apresentar_erro(erro: Exception) -> None:
    """Exibe mensagens de erro compreensíveis sem expor stack traces técnicos."""
    print(f"\n[ERRO] {erro}")