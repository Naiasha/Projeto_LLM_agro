from src.exceptions import ErroEntradaInvalida


def preparar_solicitacao(relato: str) -> str:
    """Monta o prompt estruturado de manejo sanitário a partir do relato validado."""
    relato_limpo = (relato or "").strip()
    if not relato_limpo:
        raise ErroEntradaInvalida(
            "Não é possível preparar a solicitação com um relato vazio."
        )

    return f"""
Você é um assistente técnico veterinário. Analise o relato de manejo sanitário abaixo e organize as informações de forma clara, objetiva e fiel aos dados informados, usando exatamente estes tópicos:

- **Identificação do animal/lote:**
- **Sintomas / Motivo do Tratamento:**
- **Medicamento Utilizado:**
- **Dosagem e Frequência:**
- **Efeitos Colaterais Observados:**
- **Recomendações e Cuidados Adicionais:**

Caso alguma informação não tenha sido mencionada no relato, preencha o campo com "Não informado no relato". Não invente dados clínicos.

Relato do aplicador/produtor:
"{relato_limpo}"
""".strip()