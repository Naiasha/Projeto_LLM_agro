import logging
from pathlib import Path


def configurar_logger(
    nome: str = "manejo_veterinario",
    caminho_arquivo: Path | None = None,
) -> logging.Logger:
    """Configura registros simples em arquivo e console sem armazenar dados sensíveis."""
    logger = logging.getLogger(nome)
    if logger.handlers:
        return logger

    logger.setLevel(logging.INFO)
    formato = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-7s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    if caminho_arquivo is None:
        pasta_logs = Path(__file__).resolve().parent.parent / "logs"
        pasta_logs.mkdir(parents=True, exist_ok=True)
        caminho_arquivo = pasta_logs / "execucao.log"
    else:
        caminho_arquivo.parent.mkdir(parents=True, exist_ok=True)

    handler_arquivo = logging.FileHandler(caminho_arquivo, encoding="utf-8")
    handler_arquivo.setFormatter(formato)
    logger.addHandler(handler_arquivo)

    return logger
