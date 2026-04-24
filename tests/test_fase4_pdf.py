import os
import tempfile
import pytest
from unittest.mock import patch
from src.services.pdf_service import PDFService

def test_generate_pdf_success():
    """Testa se o arquivo PDF é gerado corretamente."""
    service = PDFService()
    json_data = {
        "titulo": "Cyber Game",
        "estilo_sugerido": "RPG",
        "justificativa_plataforma": "PC",
        "historia": "Uma história incrível.",
        "mecanicas": ["Pular", "Correr"],
        "vitoria": "Chegar ao fim.",
        "derrota": "Morrer.",
        "cronograma": "Fazer em 2 meses."
    }
    session_data = {
        "nome": "Lucas",
        "idade": 18,
        "level": "Level1",
        "plataforma": "PC",
        "engine": "Godot",
        "dimensao": "2D",
        "tempo": "2 meses",
        "trabalho_equipe": "Individual",
        "qtd_pessoas": "1",
        "jogos_selecionados": ["Mario"]
    }
    
    with tempfile.TemporaryDirectory() as temp_dir:
        filepath = service.generate_pdf(session_data, json_data, temp_dir)
        
        assert os.path.exists(filepath)
        assert filepath.endswith(".pdf")
        assert "GDD_Lucas_CyberGame_Level1_" in filepath

def test_generate_pdf_permission_error(caplog):
    """Testa tentativas de escrita em pastas bloqueadas pelo SO (Simular erro e garantir log sem crash)."""
    service = PDFService()
    json_data = {"titulo": "Test"}
    session_data = {"nome": "Lucas", "level": "Level1"}
    
    with tempfile.TemporaryDirectory() as temp_dir:
        # Mocking the open function to raise PermissionError
        with patch('builtins.open', side_effect=PermissionError("Mock Permission Denied")):
            with pytest.raises(Exception, match="Permissão negada"):
                service.generate_pdf(session_data, json_data, temp_dir)
                
        assert "Erro de permissão ao tentar salvar" in caplog.text

def test_generate_pdf_memory_leak():
    """Valida vazamento de memória simulando repetidas gerações de arquivo."""
    import tracemalloc
    service = PDFService()
    json_data = {"titulo": "MemTest", "historia": "A"*5000}
    session_data = {"nome": "Teste", "level": "Level2"}
    
    tracemalloc.start()
    snapshot1 = tracemalloc.take_snapshot()
    
    with tempfile.TemporaryDirectory() as temp_dir:
        for _ in range(5):
            filepath = service.generate_pdf(session_data, json_data, temp_dir)
            
    snapshot2 = tracemalloc.take_snapshot()
    tracemalloc.stop()
    
    stats = snapshot2.compare_to(snapshot1, 'lineno')
    total_diff = sum(stat.size_diff for stat in stats)
    
    # Allow some python-level memory overhead but fail if resources aren't closed 
    assert total_diff < 5 * 1024 * 1024, f"Possível memory leak no gerador de PDF: {total_diff} bytes"
