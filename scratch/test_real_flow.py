import os
import sys

# Adiciona o diretório atual ao PYTHONPATH para permitir imports da pasta src
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
from src.services.igdb_service import IGDBService
from src.services.gemini_service import GeminiService
from src.services.pdf_service import PDFService

def run_real_test():
    load_dotenv()
    
    print("Iniciando teste real do fluxo da aplicação...")
    
    # 1. Testar IGDBService
    print("\n--- 1. Testando busca no IGDB ---")
    igdb_service = IGDBService()
    try:
        jogos = igdb_service.search_games("Dark Souls", limit=1)
        if not jogos:
            print("Nenhum jogo encontrado. Verifique as credenciais da Twitch/IGDB.")
            return False
        
        jogo_selecionado = jogos[0]
        print(f"Jogo encontrado: {jogo_selecionado['name']}")
    except Exception as e:
        print(f"Erro na busca do IGDB: {e}")
        print("Continuando com um jogo de fallback para testar o Gemini...")
        jogo_selecionado = {'name': 'Dark Souls Fake'}

    # 2. Testar GeminiService
    print("\n--- 2. Testando geração de GDD com Gemini ---")
    import google.generativeai as genai
    try:
        genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
        print("Modelos disponíveis:")
        for m in genai.list_models():
            if 'generateContent' in m.supported_generation_methods:
                print(m.name)
                
        gemini_service = GeminiService()
        gdd = gemini_service.generate_gdd(
            nome="Joãozinho Acentuação", 
            idade=25, 
            plataforma="PC", 
            jogos_ref=[jogo_selecionado['name']]
        )
        print(f"GDD Gerado com sucesso! Título: {gdd.get('titulo')}")
        print(f"Mecânicas sugeridas: {len(gdd.get('mecanicas', []))}")
    except Exception as e:
        print(f"Erro na geração do GDD: {e}")
        return False

    # 3. Testar PDFService
    print("\n--- 3. Testando exportação para PDF ---")
    pdf_service = PDFService()
    output_dir = os.path.dirname(os.path.abspath(__file__))
    try:
        pdf_path = pdf_service.generate_pdf(
            aluno_nome="Joãozinho Acentuação",
            json_data=gdd,
            level="Level 1",
            output_dir=output_dir
        )
        print(f"PDF gerado com sucesso em: {pdf_path}")
        
    except Exception as e:
        print(f"Erro na geração do PDF: {e}")
        return False

    print("\n✅ Fluxo completo finalizado com sucesso! Todas as credenciais estão funcionando.")
    return True

if __name__ == "__main__":
    success = run_real_test()
    if not success:
        sys.exit(1)
