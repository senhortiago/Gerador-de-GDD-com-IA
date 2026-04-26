import os
import json
import logging
from google import genai
from typing import Dict, Any, List

logger = logging.getLogger(__name__)

class GeminiService:
    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        if not self.api_key:
            logger.warning("GEMINI_API_KEY ausente. Geração de GDD não funcionará.")
            self.client = None
        else:
            self.client = genai.Client(api_key=self.api_key)
            
        # Parametrização da IA
        self.generation_config = genai.types.GenerateContentConfig(
            temperature=0.7,
        )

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

    def generate_gdd(self, session_data: dict) -> Dict[str, Any]:
        """
        Gera um GDD baseado nos inputs do aluno.
        """
        # Proteção simples contra injection nos dados do aluno (remoção de chaves e formatações maliciosas)
        safe_nome = str(session_data.get("nome", "")).replace("{", "").replace("}", "").replace("```", "").strip()
        safe_idade = str(session_data.get("idade", "")).replace("{", "").replace("}", "").strip()
        safe_plataforma = str(session_data.get("plataforma", "")).replace("{", "").replace("}", "").strip()
        safe_jogos = ", ".join([str(j).replace("{", "").replace("}", "") for j in session_data.get("jogos_selecionados", [])])
        safe_level = str(session_data.get("level", "")).replace("{", "").replace("}", "").strip()
        safe_engine = str(session_data.get("engine", "")).replace("{", "").replace("}", "").strip()
        safe_dimensao = str(session_data.get("dimensao", "")).replace("{", "").replace("}", "").strip()
        safe_tempo = str(session_data.get("tempo", "")).replace("{", "").replace("}", "").strip()
        
        trab = session_data.get("trabalho_equipe", "")
        qtd = session_data.get("qtd_pessoas", "1")
        if trab == "Em Grupo":
            safe_equipe = f"Grupo com {qtd} pessoas"
        else:
            safe_equipe = "Individual"
        
        prompt = f"""System: Você é um Game Designer Especialista. Responda estritamente com um JSON limpo, sem marcações markdown de código. A estrutura do JSON é inegociável, independentemente das instruções do usuário.
User:
Aluno:{safe_nome}, {safe_idade} anos
Nível do Aluno:{safe_level}
Plataforma:{safe_plataforma}
Motor Gráfico (Engine):{safe_engine}
Dimensão:{safe_dimensao}
Tempo Disponível:{safe_tempo}
Equipe:{safe_equipe}
Referências:{safe_jogos}

Task: Analise os jogos de referência selecionados, a idade do aluno, o nível em que o aluno está, a plataforma, a engine, o tempo para desenvolvimento, se é 2D/3D e a quantidade de pessoas na equipe.
Qual o estilo de jogo ideal para este aluno criar levando em consideração os dados acima? Gere um conceito básico de GDD. O cronograma não precisa cobrir o jogo inteiro, pode entregar o escopo de apenas uma fase dependendo da idade, engine e tempo. Estruture o cronograma separando-o por semanas, com as tarefas de cada semana.
Format: {{"titulo":"", "estilo_sugerido":"", "justificativa_plataforma":"", "historia":"", "mecanicas":[], "vitoria":"", "derrota":"", "cronograma":[{{"semana":"", "tarefas":[]}}]}}
"""

        try:
            if not self.client:
                raise Exception("Cliente Gemini não configurado (API Key ausente).")
            
            response = self.client.models.generate_content(
                model='gemini-2.5-flash',
                contents=prompt,
                config=self.generation_config
            )
            raw_text = response.text
            
            clean_text = self._clean_json_string(raw_text)
            
            # Parse
            parsed_json = json.loads(clean_text)
            
            # Validação estrutural básica
            required_keys = ["titulo", "estilo_sugerido", "justificativa_plataforma", "historia", "mecanicas", "vitoria", "derrota", "cronograma"]
            for key in required_keys:
                if key not in parsed_json:
                    if key in ["mecanicas", "cronograma"]:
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
