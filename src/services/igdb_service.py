import os
import requests
import logging
from typing import List, Dict, Optional

logger = logging.getLogger(__name__)

class IGDBService:
    BASE_URL = "https://api.igdb.com/v4"

    def __init__(self, client_id: Optional[str] = None, access_token: Optional[str] = None):
        self.client_id = client_id or os.getenv("TWITCH_CLIENT_ID")
        self.access_token = access_token or os.getenv("TWITCH_ACCESS_TOKEN")

        if not self.client_id or not self.access_token:
            logger.warning("Credenciais da IGDB ausentes. A busca de jogos pode não funcionar.")

    def get_headers(self) -> dict:
        return {
            "Client-ID": self.client_id,
            "Authorization": f"Bearer {self.access_token}"
        }

    def search_games(self, query: str, limit: int = 5) -> List[Dict]:
        """
        Busca jogos pelo nome e retorna ID, Nome e Link da capa em alta qualidade.
        """
        endpoint = f"{self.BASE_URL}/games"
        body = f'search "{query}"; fields id, name, cover.url; limit {limit};'

        try:
            response = requests.post(endpoint, headers=self.get_headers(), data=body, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            results = []
            for game in data:
                cover_url = None
                if 'cover' in game and 'url' in game['cover']:
                    # IGDB retorna URL começando com //images... e tamanho t_thumb
                    # Substituímos para t_1080p ou t_720p para alta qualidade e adicionamos https:
                    url = game['cover']['url']
                    if url.startswith('//'):
                        url = 'https:' + url
                    cover_url = url.replace('t_thumb', 't_720p')
                
                results.append({
                    "id": game.get("id"),
                    "name": game.get("name"),
                    "cover_url": cover_url
                })
            
            return results
        except requests.exceptions.RequestException as e:
            logger.error("Erro ao buscar jogos na IGDB. Detalhes de exceção suprimidos por segurança para não vazar tokens.")
            raise Exception("Falha de conexão com a API IGDB") from e

    def download_cover(self, url: str) -> Optional[bytes]:
        """
        Faz o download da capa do jogo em formato de bytes.
        """
        if not url:
            return None
            
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            return response.content
        except requests.exceptions.RequestException as e:
            logger.error("Erro ao baixar a capa da IGDB.")
            raise Exception("Falha ao baixar imagem") from e
