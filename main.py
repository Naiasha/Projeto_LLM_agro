import os
from pathlib import Path
from google import genai
from dotenv import load_dotenv

# Carregar variáveis de ambiente do arquivo .env para tentar resolver o problema da não localização do arquivo .env
#ENV_PATH = Path(__file__).resolve().parent / ".env"
#ARQUIVO_ENV = ENV_PATH / ".env"

#load_dotenv(dotenv_path=ARQUIVO_ENV, override=True, encoding="utf-8-sig")
load_dotenv(override=True, encoding="utf-8-sig")


def main():
    print("Registro de manejo sanitário animal")

    # Teste de diagnóstico (remover após a validação do funcionamento)
    #print(f"[DEBUG] Procurando .env em: {ARQUIVO_ENV}")
    #print(f"[DEBUG] O arquivo .env existe? {ARQUIVO_ENV.exists()}")

    # Entrada da informação do tratamento e do animal
    descritor = input(
        "\nDigite o relato do tratamento ou aplicação realizada: ").strip()

    # Validação da informação de forma simples
    if not descritor:
        print("Nenhum relato fornecido. Encerrando o programa.")
        return

    # Buscar a chave da API do Google GenAI no arquivo .env
    api_key = os.getenv("GOOGLE_GENAI_API_KEY")

    # Montar o prompt focado em saúde e tratamento animal
    prompt = f"""
    Você é um assistente técnico veterinário. O usuário forneceu o seguinte relato de tratamento ou aplicação realizada: "{descritor}".
    Analise o relato abaixo e organize as informações de forma clara e concisa, destacando os pontos principais 
    relacionados à saúde e ao manejo sanitário do animal, no seguinte formato:
    -**Identificação do animal/lote:**
    -**Sintomas / Motivo do Tratamento: **
    -**Medicamento Utilizado: **
    -**Dosagem e Frequência: **
    -**Efeitos Colaterais Observados: **
    -**Recomendações e Cuidados Adicionais: **
    - **Investigação da causa:**
    - **Monitoramento:**
    - **Período de Carência:**
    - **Orientação Profissional:**

    Relato do aplicador/produtor:
    "{descritor}"
"""

# Script para teste de prompt para análise do relato do manejo sanitário animal
    # Exibir o prompt para o usuário
    # print("\nPrompt gerado para análise do relato:")
    # print(prompt)

    print("\nAnalisando o relato fornecido...")

    try:
        # Chamada à API do Google GenAI para análise do relato
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model="gemini-3.8-flash",
            contents=prompt,
        )

        print("\n--- RESPOSTA DA IA ---")
        print(response.text)

    except Exception as e:
        print(f"\n[ERRO] Falha ao comunicar com a API da IA: {e}")


if __name__ == "__main__":
    main()
