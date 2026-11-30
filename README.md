# Sistema de registro e análise de manejo sanitário animal

Aplicação em python para automatizar a estruturação de relatos informados de manejo sanitário e tratamentos veterinários em relatórios técnicos,
utilizando a API do GOOGLE Gemini

---

## Tecnologias utilizadas
- **Python 3.14**
- **Google GenAI SDK ("Google-genai")** - Integração com o modelo de Linguagem LLM ('gemini-3.8-flash')
- **python-dotenv** - Gestão segura de variáveis de ambiente
- **logging**, **pathlib**, **dataclasses**, **unittest** — Módulos da biblioteca padrão do Python para observabilidade, manipulação de caminhos e testes automatizados.

---

## Funcionalidades
- Entrada interativa via linha de comando (CLI) para digitação de relatos de campo.
- Processamento em linguagem natural usando prompt estruturado para o domínio veterinário.
- Padronização automática dos dados nos seguintes tópicos:
  - Identificação do animal/lote
  - Sintomas / Motivo do Tratamento
  - Medicamento Utilizado
  - Dosagem e Frequência
  - Efeitos Colaterais Observados
  - Recomendações e Cuidados Adicionais
  - Investigação da causa:
  - Monitoramento:
  - Período de Carência:
  - Orientação Profissional:

---

## Arquitetura e Separação de Responsabilidades

| Módulo | Responsabilidade |
| :--- | :--- |
| `src/config.py` | **Carregamento da configuração:** lê o `.env`, valida credencial, modelo e timeout, ocultando segredos. |
| `src/cli.py` | **Captura da entrada e apresentação do resultado:** bloqueia entradas vazias e exibe o relatório ou mensagens amigáveis. |
| `src/prompt.py` | **Preparação da solicitação:** monta o prompt técnico veterinário com regras de extração e recomendações. |
| `src/llm_service.py` | **Chamada ao modelo e tratamento da resposta:** executa a requisição com timeout, traduz falhas e valida o retorno. |
| `src/logger.py` | **Registros de execução (Observabilidade):** grava eventos operacionais em `logs/execucao.log` sem armazenar segredos ou dados pessoais. |
| `src/exceptions.py` | Define exceções de domínio para cada cenário previsível de erro. |
| `main.py` | Orquestra o fluxo completo medindo etapas e tempos de resposta. |

## Como executar o projeto (ainda rodando somente no terminal do editor)

1º Clone o repositório
2º Instalar as dependências: ex.: python -m pip install google-genai python-dotenv
3º Configurar as varáveis de ambiente (.env)
4º Configurar o gitignore para proteger as chaves, caso for commit
5º Executar a aplicação no terminal: python main.py

---

## Validação em ambiente limpo e rgistro de correções
1 . Identificador de modelo descontinuado (404 NOT_FOUND):

  Problema: O identificador gemini-1.5-flash retornou erro 404 para chaves recém-criadas na API.

  Correção: Atualização do modelo padrão para gemini-3.5-flash no .env.example, src/config.py e documentação, além da parametrização via variável GEMINI_MODEL.

2. Codificação BOM no .env em ambiente Windows:

  Problema: Arquivos .env salvos com assinatura UTF-8 BOM impediam a leitura correta da primeira chave pelo python-dotenv.

  Correção: Inclusão explícita de encoding="utf-8-sig" e override=True em src/config.py.

3. Campo de recomendações técnicas preenchido como "Não informado":

  Problema: A regra restritiva de não inferir fatos fazia o modelo omitir orientações veterinárias no último tópico.

  Correção: Refinamento do prompt em src/prompt.py diferenciando extração literal dos dados clínicos da geração de recomendações práticas de manejo (em análise).

## Estrutura do projeto

```text
.
├── logs/                  # Criada automaticamente em tempo de execução (ignorada no Git) - Política de Privacidade nos Logs: 
                             Nenhuma chave de API, token, nome de produtor, identificação de propriedade ou relato clínico é gravado no arquivo de log.
│   └── execucao.log
├── src/
│   ├── __init__.py
│   ├── logger.py          # NOVO: Registro seguro de execução (sem segredos/dados sensíveis)
│   ├── exceptions.py      # Exceções de domínio
│   ├── config.py          # Carregamento e validação de configuração
│   ├── prompt.py          # Preparação da solicitação
│   ├── llm_service.py     # Chamada ao modelo e tratamento da resposta
│   └── cli.py             # Interface CLI
├── tests/
│   ├── __init__.py
│   └── test_aplicacao.py  # Testes locais simulados + teste de auditoria de logs + teste real
├── main.py                # Orquestrador com rastreamento de etapas e tempo de execução
├── requirements.txt       # Versões explícitas das bibliotecas
├── .env.example           # Modelo de variáveis de ambiente
├── .gitignore             # Ignora .env, .venv e logs/
└── README.md              # Documentação completa com histórico de validação em ambiente limpo
