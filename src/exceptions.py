class ErroAplicacao(Exception):
    """Classe base para erros previsíveis e amigáveis da aplicação."""


class ErroEntradaInvalida(ErroAplicacao):
    """Lançada quando o usuário não informa um relato válido."""


class ErroConfiguracao(ErroAplicacao):
    """Lançada quando há problema no arquivo .env ou nos parâmetros gerais."""


class ErroCredencialAusente(ErroConfiguracao):
    """Lançada quando GEMINI_API_KEY não está definida ou está vazia."""


class ErroCredencialInvalida(ErroConfiguracao):
    """Lançada quando GEMINI_API_KEY tem formato inválido ou é recusada pela API."""


class ErroModeloIndisponivel(ErroAplicacao):
    """Lançada quando o modelo escolhido não existe, está fora do ar ou sem cota."""


class ErroFalhaComunicacao(ErroAplicacao):
    """Lançada quando ocorre falha de rede ou conexão com o serviço de IA."""


class ErroTimeoutModelo(ErroAplicacao):
    """Lançada quando o modelo excede o tempo limite de resposta."""


class ErroRespostaInvalida(ErroAplicacao):
    """Lançada quando o modelo retorna conteúdo vazio ou fora do padrão esperado."""