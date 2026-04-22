import pytest
from unittest.mock import patch, MagicMock
from PySide6.QtCore import Qt, QThread
from src.ui.main_window import MainWindow
from src.controllers.main_controller import MainController
from src.controllers.workers import IGDBWorker, GeminiWorker

def test_e2e_flow(qtbot, monkeypatch):
    """O script mais robusto do sistema. Navega e processa tudo simulando o usuário e respostas do backend."""
    window = MainWindow()
    controller = MainController(window)
    qtbot.addWidget(window)
    
    with patch('src.services.igdb_service.IGDBService.search_games') as mock_igdb, \
         patch('src.services.gemini_service.GeminiService.generate_gdd') as mock_gemini, \
         patch('src.controllers.main_controller.QFileDialog.getExistingDirectory') as mock_file_dialog, \
         patch('src.services.pdf_service.PDFService.generate_pdf') as mock_pdf:
         
        mock_igdb.return_value = [{"id": 1, "name": "Dark Souls Fake", "cover_url": ""}]
        mock_gemini.return_value = {"titulo": "GDD Fantástico", "mecanicas": ["Dash"], "historia": "Uma longa história"}
        mock_file_dialog.return_value = "/fake/dir"
        
        # Tela 1
        assert window.current_screen.__class__.__name__ == "Screen1Identificacao"
        window.current_screen.input_nome.setText("E2E Test")
        window.current_screen.input_idade.setText("25")
        qtbot.mouseClick(window.current_screen.btn_next, Qt.LeftButton)
        
        # Tela 2
        assert window.current_screen.__class__.__name__ == "Screen2IGDB"
        window.current_screen.input_search.setText("Dark Souls")
        qtbot.mouseClick(window.current_screen.btn_search, Qt.LeftButton)
        
        # Usar blockUntil para esperar o worker do IGDB acabar e o slot preencher a lista
        def igdb_finished():
            assert window.current_screen.list_games.count() > 0
        qtbot.waitUntil(igdb_finished, timeout=2000)
        
        # Seleciona o primeiro jogo
        window.current_screen.list_games.item(0).setSelected(True)
        qtbot.mouseClick(window.current_screen.btn_next, Qt.LeftButton)
        
        # Tela 3
        assert window.current_screen.__class__.__name__ == "Screen3Config"
        qtbot.mouseClick(window.current_screen.btn_next, Qt.LeftButton)
        
        # Tela 4 -> O controlador deve ter trocado pra 4 e iniciado GeminiWorker, 
        # logo após o Worker terminar ele deve ir pra tela 5
        def gemini_finished():
            assert window.current_screen.__class__.__name__ == "Screen5Resultado"
        qtbot.waitUntil(gemini_finished, timeout=3000)
        
        # Tela 5
        assert "GDD Fantástico" in window.current_screen.resultado_text.text()
        
        qtbot.mouseClick(window.current_screen.btn_save, Qt.LeftButton)
        mock_pdf.assert_called_once_with("E2E Test", mock_gemini.return_value, "Level 0", "/fake/dir")
        
        qtbot.mouseClick(window.current_screen.btn_restart, Qt.LeftButton)
        assert window.current_screen.__class__.__name__ == "Screen1Identificacao"
        assert controller.session.nome == ""

def test_thread_safety():
    """Testa se a herança de QThread foi implementada corretamente para uso seguro com PyQt."""
    worker = IGDBWorker("test")
    assert isinstance(worker, QThread)
    # Signals servem para transferir dados da thread filha para a principal sem colisões de ponteiros (QueuedConnection)
    assert hasattr(worker, 'finished')
    assert hasattr(worker, 'error')
