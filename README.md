# Sistema de registro e análise de manejo sanitário animal

Aplicação em python para automatizar a estruturação de relatos informados de manejo sanitário e tratamentos veterinários em relatórios técnicos,
utilizando a API do GOOGLE Gemini

---

## Tecnologias utilizadas
- **Python 3.14**
- **Google GenAI SDK ("Google-genai")** - Integração com o modelo de Linguagem LLM ('gemini-3.8-flash')
- **python-dotenv** - Gestão segura de variáveis de ambiente
- **pathlib** - Resolução e manipulação nativa de caminhos de arquivos no sistema operacional.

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

## Próximos passos
- Verificar a criação de estruturas após a leitura da api além da solicitada
- verificar a adequação das informações com o que ocorre no campo
- avançar para itens intermediários e avançados

---

## Como executar o projeto (ainda rodando somente no terminal do editor)

1º Clone o repositório
2º Instalar as dependências: ex.: python -m pip install google-genai python-dotenv
3º Configurar as varáveis de ambiente (.env)
4º Configurar o gitignore para proteger as chaves, caso for commit
5º Executar a aplicação no terminal: python main.py

---

## Estrutura do projeto

```text
.
├── main.py          # Código principal da aplicação
├── .env.example     # Modelo de configuração das variáveis de ambiente
├── .gitignore       # Arquivos ignorados pelo controle de versão
└── README.md        # Documentação do projeto
