import sys
import time
from src.cli import apresentar_erro, apresentar_resultado, capturar_entrada
from src.config import carregar_configuracao
from src.exceptions import ErroAplicacao
from src.llm_service import chamar_modelo, tratar_resposta
from src.logger import configurar_logger
from src.prompt import preparar_solicitacao


def executar_fluxo() -> int:
    """Orquestra as etapas da aplicação registrando eventos operacionais seguros."""
    logger = configurar_logger()
    inicio_total = time.perf_counter()
    logger.info("EXECUCAO_INICIADA")

    try:
        config = carregar_configuracao()
        logger.info(
            "CONFIGURACAO_CARREGADA | modelo=%s | timeout=%ss",
            config.modelo,
            config.timeout_segundos,
        )

        relato = capturar_entrada()
        logger.info("ENTRADA_VALIDADA | tamanho_caracteres=%d", len(relato))

        prompt = preparar_solicitacao(relato)
        logger.info("SOLICITACAO_PREPARADA | tamanho_prompt=%d", len(prompt))

        print("\nAnalisando relato com o assistente veterinário...")
        inicio_chamada = time.perf_counter()
        resposta_bruta = chamar_modelo(prompt, config)
        duracao_ms = int((time.perf_counter() - inicio_chamada) * 1000)
        logger.info("CHAMADA_MODELO_CONCLUIDA | duracao_ms=%d", duracao_ms)

        relatorio_final = tratar_resposta(resposta_bruta)
        logger.info(
            "RESPOSTA_VALIDADA | tamanho_relatorio=%d", len(relatorio_final)
        )

        apresentar_resultado(relatorio_final)

        total_ms = int((time.perf_counter() - inicio_total) * 1000)
        logger.info(
            "EXECUCAO_CONCLUIDA_COM_SUCESSO | duracao_total_ms=%d", total_ms)
        return 0

    except ErroAplicacao as erro:
        logger.warning(
            "FALHA_PREVISIVEL | categoria=%s | motivo=%s",
            type(erro).__name__,
            erro,
        )
        apresentar_erro(erro)
        return 1

    except KeyboardInterrupt:
        logger.info("EXECUCAO_INTERROMPIDA_PELO_USUARIO")
        print("\nOperação cancelada pelo usuário.")
        return 130

    except Exception as erro:
        logger.error("ERRO_INTERNO_INESPERADO | tipo=%s", type(erro).__name__)
        apresentar_erro(
            ErroAplicacao(
                "Ocorreu um erro interno inesperado na aplicação. "
                "Verifique sua configuração e tente novamente."
            )
        )
        return 1


if __name__ == "__main__":
    sys.exit(executar_fluxo())
