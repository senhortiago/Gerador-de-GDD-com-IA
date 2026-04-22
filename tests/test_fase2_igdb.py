import os
import tracemalloc
import pytest
from unittest.mock import patch, MagicMock
from requests.exceptions import ConnectionError
from src.services.igdb_service import IGDBService

@pytest.fixture
def mock_env(monkeypatch):
    monkeypatch.setenv("TWITCH_CLIENT_ID", "fake_client_id")
    monkeypatch.setenv("TWITCH_ACCESS_TOKEN", "fake_access_token")

@patch('src.services.igdb_service.requests.post')
def test_search_games_success(mock_post, mock_env):
    """Testa se a busca formata e extrai os dados corretamente (Mockado)."""
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = [
        {
            "id": 123,
            "name": "Elden Ring",
            "cover": {"id": 456, "url": "//images.igdb.com/igdb/image/upload/t_thumb/co4jni.jpg"}
        }
    ]
    mock_post.return_value = mock_response

    service = IGDBService()
    results = service.search_games("Elden Ring")

    assert len(results) == 1
    assert results[0]["id"] == 123
    assert results[0]["name"] == "Elden Ring"
    assert results[0]["cover_url"] == "https://images.igdb.com/igdb/image/upload/t_720p/co4jni.jpg"

@patch('src.services.igdb_service.requests.post')
def test_search_games_connection_error(mock_post, mock_env):
    """Testa tratamento de erro ao ficar sem internet."""
    mock_post.side_effect = ConnectionError("Sem internet")

    service = IGDBService()
    
    with pytest.raises(Exception, match="Falha de conexão com a API IGDB"):
        service.search_games("Cyberpunk")

def test_security_no_credentials_in_logs(caplog, mock_env):
    """Testa se em caso de erro, chaves de acesso não são vazadas no log."""
    with patch('src.services.igdb_service.requests.post') as mock_post:
        mock_post.side_effect = ConnectionError("Erro com o token: fake_access_token e client: fake_client_id")
        
        service = IGDBService()
        
        with pytest.raises(Exception):
            service.search_games("Test")
            
        # O log da nossa aplicação deve conter aviso seguro
        assert "Erro ao buscar jogos na IGDB" in caplog.text
        # Nossas senhas do mock não devem ter sido printadas via logger no app
        assert "fake_access_token" not in caplog.text
        assert "fake_client_id" not in caplog.text

@patch('src.services.igdb_service.requests.get')
def test_memory_leak_cover_download(mock_get, mock_env):
    """Verifica se o uso de memória não cresce desenfreadamente com tracemalloc."""
    # Criar uma "imagem" grande
    fake_image_data = b"x" * (10 * 1024 * 1024)  # 10 MB
    
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.content = fake_image_data
    mock_get.return_value = mock_response

    service = IGDBService()
    url = "https://fake_url.com/image.jpg"

    tracemalloc.start()
    
    snapshot1 = tracemalloc.take_snapshot()

    # Simulando o download de várias imagens
    for _ in range(5):
        data = service.download_cover(url)
        # Limpar a referência manual para que o GC possa atuar no nosso loop
        del data
        
    snapshot2 = tracemalloc.take_snapshot()
    tracemalloc.stop()

    stats = snapshot2.compare_to(snapshot1, 'lineno')
    total_diff = sum(stat.size_diff for stat in stats)
    
    # O total_diff não deve reter as imagens iteradas (50 MB),
    # deve ser uma margem pequena do escopo do python
    assert total_diff < 5 * 1024 * 1024, f"Possível vazamento de memória: Retendo {total_diff} bytes"
