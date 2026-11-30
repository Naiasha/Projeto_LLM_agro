import logging
import os
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import MagicMock, patch

from google.genai.errors import APIError

from main import executar_fluxo
from src.cli import capturar_entrada
from src.config import ConfiguracaoApp, carregar_configuracao
from src.exceptions import (
    ErroConfiguracao,
    ErroCredencialAusente,
    ErroCredencialInvalida,
    ErroEntradaInvalida,
    ErroFalhaComunicacao,
    ErroModeloIndisponivel,
    ErroRespostaInvalida,
    ErroTimeoutModelo,
)
from src.llm_service import chamar_modelo, tratar_resposta
from src.logger import configurar_logger
from src.prompt import preparar_solicitacao


class TestLogicaLocalSimulada(unittest.TestCase):
    """Testes da lógica local executados sem chamadas reais ao LLM."""

    def test_validacao_entrada_vazia_e_valida(self):
        with patch("builtins.input", return_value="   "):
            with self.assertRaises(ErroEntradaInvalida):
                capturar_entrada()

        with patch("builtins.input", return_value="Bovino 12 recebeu 5ml de dipirona"):
            resultado = capturar_entrada()
            self.assertEqual(resultado, "Bovino 12 recebeu 5ml de dipirona")

    def test_preparacao_solicitacao(self):
        prompt = preparar_solicitacao("Bezerro 08 com diarreia tratado com soro oral")
        self.assertIn("Identificação do animal/lote", prompt)
        self.assertIn("Bezerro 08 com diarreia tratado com soro oral", prompt)

    def test_carregamento_configuracao(self):
        with TemporaryDirectory() as tmp_dir:
            env_file = Path(tmp_dir) / ".env"
            env_file.write_text(
                "GEMINI_API_KEY=AIzaSyChaveSimuladaValida1234567890\n"
                "GEMINI_MODEL=gemini-3.5-flash\n"
                "GEMINI_TIMEOUT_SEGUNDOS=25\n",
                encoding="utf-8",
            )
            with patch.dict(os.environ, {}, clear=True):
                config = carregar_configuracao(caminho_env=env_file)
                self.assertEqual(config.modelo, "gemini-3.5-flash")
                self.assertEqual(config.timeout_segundos, 25)
                self.assertNotIn("AIzaSyChaveSimuladaValida1234567890", repr(config))

    def test_credencial_ausente_e_invalida(self):
        with TemporaryDirectory() as tmp_dir:
            env_vazio = Path(tmp_dir) / ".env"
            env_vazio.write_text("GEMINI_API_KEY=\n", encoding="utf-8")
            with patch.dict(os.environ, {}, clear=True):
                with self.assertRaises(ErroCredencialAusente):
                    carregar_configuracao(caminho_env=env_vazio)

            env_invalido = Path(tmp_dir) / ".env"
            env_invalido.write_text("GEMINI_API_KEY=chave_curta\n", encoding="utf-8")
            with patch.dict(os.environ, {}, clear=True):
                with self.assertRaises(ErroCredencialInvalida) as ctx:
                    carregar_configuracao(caminho_env=env_invalido)
                self.assertNotIn("chave_curta", str(ctx.exception))

    def test_tratamento_resposta_simulada_e_erros_simulados(self):
        config = ConfiguracaoApp(
            api_key="AIzaSyChaveValidaSimulada1234567890",
            modelo="gemini-3.5-flash",
            timeout_segundos=10,
        )

        # 1. Resposta simulada válida
        cliente_ok = MagicMock()
        cliente_ok.models.generate_content.return_value = MagicMock(
            text=(
                "- **Identificação do animal/lote:** Garrote 45\n"
                "- **Sintomas / Motivo do Tratamento:** Febre\n"
                "- **Medicamento Utilizado:** Terramicina 10ml\n"
                "- **Dosagem e Frequência:** Dose única\n"
                "- **Efeitos Colaterais Observados:** Não informado no relato\n"
                "- **Recomendações e Cuidados Adicionais:** Observar temperatura."
            )
        )
        bruto = chamar_modelo("Prompt teste", config, client_injetado=cliente_ok)
        tratado = tratar_resposta(bruto)
        self.assertIn("Garrote 45", tratado)

        # 2. Erro simulado: resposta vazia
        with self.assertRaises(ErroRespostaInvalida):
            tratar_resposta("")

        # 3. Erro simulado: timeout
        cliente_timeout = MagicMock()
        cliente_timeout.models.generate_content.side_effect = TimeoutError()
        with self.assertRaises(ErroTimeoutModelo):
            chamar_modelo("Prompt teste", config, client_injetado=cliente_timeout)

        # 4. Erro simulado: falha de comunicação
        cliente_rede = MagicMock()
        cliente_rede.models.generate_content.side_effect = ConnectionError()
        with self.assertRaises(ErroFalhaComunicacao):
            chamar_modelo("Prompt teste", config, client_injetado=cliente_rede)

        # 5. Erro simulado: modelo indisponível (404)
        cliente_404 = MagicMock()
        cliente_404.models.generate_content.side_effect = APIError(
            code=404, response_json={"error": {"message": "Not found"}}
        )
        with self.assertRaises(ErroModeloIndisponivel):
            chamar_modelo("Prompt teste", config, client_injetado=cliente_404)

    def test_logs_nao_armazenam_credenciais_nem_dados_sensiveis(self):
        chave_secreta = "AIzaSySegredoAbsolutoNaoGravarNoLog999"
        relato_sensivel = "Produtor Joao Silva aplicou Ivermectina no Lote 77 Fazenda Boa Vista"

        with TemporaryDirectory() as tmp_dir:
            arquivo_log = Path(tmp_dir) / "teste.log"
            logger_teste = configurar_logger(
                nome="logger_auditoria_teste", caminho_arquivo=arquivo_log
            )

            config_simulada = ConfiguracaoApp(
                api_key=chave_secreta,
                modelo="gemini-3.5-flash",
                timeout_segundos=15,
            )

            with (
                patch("main.configurar_logger", return_value=logger_teste),
                patch("main.carregar_configuracao", return_value=config_simulada),
                patch("builtins.input", return_value=relato_sensivel),
                patch(
                    "main.chamar_modelo",
                    return_value=(
                        "- **Identificação do animal/lote:** Lote 77\n"
                        "- **Sintomas / Motivo do Tratamento:** Controle parasitário\n"
                        "- **Medicamento Utilizado:** Ivermectina\n"
                    ),
                ),
            ):
                codigo_saida = executar_fluxo()

            for handler in list(logger_teste.handlers):
                handler.close()
                logger_teste.removeHandler(handler)

            self.assertEqual(codigo_saida, 0)
            conteudo_log = arquivo_log.read_text(encoding="utf-8")

            self.assertIn("EXECUCAO_CONCLUIDA_COM_SUCESSO", conteudo_log)
            self.assertNotIn(chave_secreta, conteudo_log)
            self.assertNotIn("Joao Silva", conteudo_log)
            self.assertNotIn("Fazenda Boa Vista", conteudo_log)
            self.assertNotIn("Ivermectina", conteudo_log)


class TestIntegracaoReal(unittest.TestCase):
    """Teste com chamada real à API do Google Gemini (opcional)."""

    @unittest.skipUnless(
        os.getenv("EXECUTAR_TESTE_REAL") == "1",
        "Defina EXECUTAR_TESTE_REAL=1 para executar a chamada real ao LLM.",
    )
    def test_chamada_real_gemini(self):
        config = carregar_configuracao()
        prompt = preparar_solicitacao(
            "Apliquei 10ml de Terramicina no garrote 45 que estava com febre hoje."
        )
        resposta_bruta = chamar_modelo(prompt, config)
        relatorio = tratar_resposta(resposta_bruta)
        self.assertIn("Identificação", relatorio)


if __name__ == "__main__":
    unittest.main()