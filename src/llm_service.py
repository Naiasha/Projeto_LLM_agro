import httpx
from google import genai
from google.genai import types
from google.genai.errors import APIError

from src.config import ConfiguracaoApp
from src.exceptions import (
    ErroCredencialInvalida,
    ErroFalhaComunicacao,
    ErroModeloIndisponivel,
    ErroRespostaInvalida,
    ErroTimeoutModelo,
)

SECOES_OBRIGATORIAS = (
    "Identificação",
    "Sintomas",
    "Medicamento",
)


def _sanitizar_segredo(texto: str, segredo: str) -> str:
    """Remove qualquer ocorrência acidental da chave de API em mensagens de erro."""
    if segredo and segredo in texto:
        return texto.replace(segredo, "***OCULTA***")
    return texto


def chamar_modelo(
    prompt: str,
    config: ConfiguracaoApp,
    client_injetado: genai.Client | None = None,
) -> str | None:
    """Realiza a chamada ao modelo Gemini aplicando timeout e traduzindo falhas."""
    try:
        cliente = client_injetado or genai.Client(
            api_key=config.api_key,
            http_options=types.HttpOptions(timeout=config.timeout_segundos * 1000),
        )
        resposta = cliente.models.generate_content(
            model=config.modelo,
            contents=prompt,
        )
        return getattr(resposta, "text", None)

    except (TimeoutError, httpx.TimeoutException) as exc:
        raise ErroTimeoutModelo(
            f"O serviço de IA excedeu o tempo limite de {config.timeout_segundos}s para responder. "
            "Tente novamente em alguns instantes."
        ) from exc

    except (ConnectionError, OSError, httpx.ConnectError, httpx.NetworkError) as exc:
        raise ErroFalhaComunicacao(
            "Falha de comunicação com o serviço de IA. Verifique sua conexão com a internet."
        ) from exc

    except APIError as exc:
        mensagem_segura = _sanitizar_segredo(str(exc), config.api_key).lower()
        codigo = getattr(exc, "code", None)

        if codigo in (401, 403) or (
            codigo == 400 and ("api_key" in mensagem_segura or "api key" in mensagem_segura)
        ):
            raise ErroCredencialInvalida(
                "A credencial de acesso foi recusada pela API do Google Gemini. "
                "Verifique se a chave está correta, ativa e sem restrições indevidas."
            ) from exc

        if codigo == 504 or "deadline" in mensagem_segura or "timeout" in mensagem_segura:
            raise ErroTimeoutModelo(
                "O servidor do modelo demorou muito para processar a solicitação (timeout)."
            ) from exc

        if codigo in (404, 429, 500, 503):
            raise ErroModeloIndisponivel(
                f"O modelo '{config.modelo}' está indisponível no momento ou atingiu o limite de uso "
                f"(código {codigo}). Verifique o nome do modelo no '.env' ou tente mais tarde."
            ) from exc

        raise ErroFalhaComunicacao(
            "Ocorreu uma falha inesperada na comunicação com o provedor de IA."
        ) from exc


def tratar_resposta(texto_bruto: str | None) -> str:
    """Valida se a resposta do modelo não está vazia e segue a estrutura esperada."""
    if texto_bruto is None or not texto_bruto.strip():
        raise ErroRespostaInvalida(
            "O modelo retornou uma resposta vazia. Tente detalhar melhor o relato e envie novamente."
        )

    texto_limpo = texto_bruto.strip()

    secoes_encontradas = sum(
        1 for secao in SECOES_OBRIGATORIAS if secao.lower() in texto_limpo.lower()
    )
    if secoes_encontradas < 2:
        raise ErroRespostaInvalida(
            "A resposta recebida veio em um formato inesperado e não contém a estrutura "
            "do relatório veterinário. Tente executar novamente."
        )

    return texto_limpo