import os
from dataclasses import dataclass
from pathlib import Path
from dotenv import load_dotenv

from src.exceptions import (
    ErroConfiguracao,
    ErroCredencialAusente,
    ErroCredencialInvalida,
)

CHAVES_PLACEHOLDER = {
    "sua_chave_aqui",
    "sua_chave_real_aqui",
    "your_api_key_here",
    "coloque_sua_chave_aqui",
}


@dataclass(frozen=True)
class ConfiguracaoApp:
    api_key: str
    modelo: str
    timeout_segundos: int

    def __repr__(self) -> str:
        # Garante que a chave nunca seja exposta em logs ou prints
        return (
            f"ConfiguracaoApp(api_key='***OCULTA***', "
            f"modelo='{self.modelo}', timeout_segundos={self.timeout_segundos})"
        )


def carregar_configuracao(caminho_env: Path | None = None) -> ConfiguracaoApp:
    """Carrega e valida as configurações de acesso a partir do .env e do ambiente."""
    if caminho_env is None:
        caminho_env = Path(__file__).resolve().parent.parent / ".env"

    if caminho_env.exists():
        load_dotenv(dotenv_path=caminho_env, override=True, encoding="utf-8-sig")

    api_key = (os.getenv("GEMINI_API_KEY") or "").strip()
    modelo = (os.getenv("GEMINI_MODEL") or "gemini-1.5-flash").strip()
    timeout_raw = (os.getenv("GEMINI_TIMEOUT_SEGUNDOS") or "30").strip()

    if not caminho_env.exists() and not api_key:
        raise ErroConfiguracao(
            "Arquivo de configuração '.env' não encontrado e nenhuma variável de ambiente "
            "de acesso foi definida. Crie o arquivo '.env' com base no '.env.example'."
        )

    if not api_key:
        raise ErroCredencialAusente(
            "A credencial de acesso (GEMINI_API_KEY) está ausente ou vazia. "
            "Preencha a chave no arquivo '.env' antes de executar o sistema."
        )

    if (
        api_key.lower() in CHAVES_PLACEHOLDER
        or len(api_key) < 20
        or " " in api_key
    ):
        raise ErroCredencialInvalida(
            "A credencial configurada em GEMINI_API_KEY possui formato inválido. "
            "Verifique se copiou a chave completa do Google AI Studio sem espaços."
        )

    if not modelo:
        raise ErroConfiguracao(
            "O nome do modelo (GEMINI_MODEL) está vazio na configuração."
        )

    try:
        timeout_segundos = int(timeout_raw)
        if timeout_segundos <= 0:
            raise ValueError
    except ValueError as exc:
        raise ErroConfiguracao(
            "Configuração inválida para GEMINI_TIMEOUT_SEGUNDOS. "
            "Informe um número inteiro positivo (ex: 30)."
        ) from exc

    return ConfiguracaoApp(
        api_key=api_key,
        modelo=modelo,
        timeout_segundos=timeout_segundos,
    )