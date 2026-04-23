import os
import requests
import logging
from typing import List, Dict, Optional

logger = logging.getLogger(__name__)

class IGDBService:
    BASE_URL = "https://api.igdb.com/v4"

    def __init__(self, client_id: Optional[str] = None, client_secret: Optional[str] = None):
        self.client_id = client_id or os.getenv("TWITCH_CLIENT_ID")
        self.client_secret = client_secret or os.getenv("TWITCH_CLIENT_SECRET")
        self.access_token = None

        if not self.client_id or not self.client_secret:
            logger.warning("Credenciais da IGDB ausentes. A busca de jogos pode não funcionar.")
        else:
            self._generate_access_token()

    def _generate_access_token(self):
        url = "https://id.twitch.tv/oauth2/token"
        data = {
            "client_id": self.client_id,
            "client_secret": self.client_secret,
            "grant_type": "client_credentials"
        }
        try:
            response = requests.post(url, data=data, timeout=10)
            response.raise_for_status()
            self.access_token = response.json().get("access_token")
        except Exception as e:
            logger.error(f"Falha ao gerar o access token da Twitch: {e}")

    def get_headers(self) -> dict:
        if not self.access_token:
            self._generate_access_token()
        return {
            "Client-ID": self.client_id,
            "Authorization": f"Bearer {self.access_token}"
        }

    def search_games(self, query: str, limit: int = 10) -> List[Dict]:
        """
        Busca jogos pelo nome e retorna ID, Nome, Sumário e Link da capa.
        """
        endpoint = f"{self.BASE_URL}/games"
        body = f'search "{query}"; fields id, name, summary, cover.url, genres.name; limit {limit};'

        try:
            response = requests.post(endpoint, headers=self.get_headers(), data=body, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            return self._format_results(data)
        except requests.exceptions.RequestException as e:
            error_msg = f"Erro na API IGDB."
            if hasattr(e, 'response') and e.response is not None:
                error_msg += f" Status: {e.response.status_code}. Detalhes: {e.response.text}"
            logger.error(error_msg)
            raise Exception(f"Falha de conexão com a API IGDB: {error_msg}") from e

    def get_popular_games(self, limit: int = 10) -> List[Dict]:
        """
        Retorna os jogos mais populares/jogados baseado no rating_count.
        """
        endpoint = f"{self.BASE_URL}/games"
        # Rating count é um bom proxy para popularidade
        body = f'fields id, name, summary, cover.url, genres.name; sort total_rating_count desc; where total_rating_count != n & cover != n; limit {limit};'

        try:
            response = requests.post(endpoint, headers=self.get_headers(), data=body, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            return self._format_results(data)
        except requests.exceptions.RequestException as e:
            logger.error(f"Erro ao buscar jogos populares: {e}")
            return []

    def _format_results(self, data: List[Dict]) -> List[Dict]:
        results = []
        for game in data:
            cover_url = None
            if 'cover' in game and 'url' in game['cover']:
                url = game['cover']['url']
                if url.startswith('//'):
                    url = 'https:' + url
                cover_url = url.replace('t_thumb', 't_720p')
            
            summary = game.get("summary", "Sem descrição disponível.")
            if len(summary) > 150:
                summary = summary[:147] + "..."

            results.append({
                "id": game.get("id"),
                "name": game.get("name"),
                "summary": summary,
                "cover_url": cover_url,
                "genres": [g['name'] for g in game.get('genres', [])]
            })
        return results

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
