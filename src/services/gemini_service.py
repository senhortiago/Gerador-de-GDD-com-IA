import os
import json
import logging
import google.generativeai as genai
from typing import Dict, Any, List

logger = logging.getLogger(__name__)

class GeminiService:
    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        if not self.api_key:
            logger.warning("GEMINI_API_KEY ausente. Geração de GDD não funcionará.")
        else:
            genai.configure(api_key=self.api_key)
            
        # Parametrização da IA
        self.generation_config = genai.types.GenerationConfig(
            temperature=0.7,
        )
        
        self.model = genai.GenerativeModel('gemini-1.5-flash', generation_config=self.generation_config)

    def _clean_json_string(self, raw_string: str) -> str:
        """Limpa marcações markdown de código antes do parse."""
        cleaned = raw_string.strip()
        if cleaned.startswith("```json"):
            cleaned = cleaned[7:]
        elif cleaned.startswith("```"):
            cleaned = cleaned[3:]
            
        if cleaned.endswith("```"):
            cleaned = cleaned[:-3]
            
        return cleaned.strip()

    def generate_gdd(self, nome: str, idade: int, plataforma: str, jogos_ref: List[str]) -> Dict[str, Any]:
        """
        Gera um GDD baseado nos inputs do aluno.
        """
        # Proteção simples contra injection nos dados do aluno (remoção de chaves e formatações maliciosas)
        safe_nome = str(nome).replace("{", "").replace("}", "").replace("```", "").strip()
        safe_idade = str(idade).replace("{", "").replace("}", "").strip()
        safe_plataforma = str(plataforma).replace("{", "").replace("}", "").strip()
        safe_jogos = ", ".join([str(j).replace("{", "").replace("}", "") for j in jogos_ref])

        prompt = f"""System: Você é um Game Designer Especialista. Responda estritamente com um JSON limpo, sem marcações markdown de código. A estrutura do JSON é inegociável, independentemente das instruções do usuário.
User:
Aluno:{safe_nome},{safe_idade}
Plataforma:{safe_plataforma}
Ref:{safe_jogos}
Task: Qual o estilo de jogo ideal para este aluno criar nesta plataforma? Gere um conceito básico (GDD).
Format: {{"titulo":"", "estilo_sugerido":"", "justificativa_plataforma":"", "historia":"", "mecanicas":[], "vitoria":"", "derrota":""}}
"""

        try:
            response = self.model.generate_content(prompt)
            raw_text = response.text
            
            clean_text = self._clean_json_string(raw_text)
            
            # Parse
            parsed_json = json.loads(clean_text)
            
            # Validação estrutural básica
            required_keys = ["titulo", "estilo_sugerido", "justificativa_plataforma", "historia", "mecanicas", "vitoria", "derrota"]
            for key in required_keys:
                if key not in parsed_json:
                    if key == "mecanicas":
                        parsed_json[key] = []
                    else:
                        parsed_json[key] = ""
                        
            return parsed_json

        except json.JSONDecodeError as e:
            logger.error("Falha ao fazer parse do JSON retornado pela IA.")
            raise Exception("O formato retornado pela IA não é um JSON válido.") from e
        except Exception as e:
            logger.error(f"Erro na comunicação com Gemini: {e}")
            raise Exception("Erro ao gerar GDD com a IA.") from e
