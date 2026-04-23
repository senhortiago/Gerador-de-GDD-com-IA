import pytest
from unittest.mock import patch, MagicMock
from PySide6.QtCore import Qt, QThread
from src.ui.main_window import MainWindow
from src.controllers.main_controller import MainController
from src.controllers.workers import IGDBWorker, GeminiWorker

def test_e2e_flow(qtbot, monkeypatch):
    """Simula o fluxo completo no novo layout unificado."""
    window = MainWindow()
    window.show()
    controller = MainController(window)
    qtbot.addWidget(window)
    
    with patch('src.services.igdb_service.IGDBService.search_games') as mock_igdb, \
         patch('src.services.gemini_service.GeminiService.generate_gdd') as mock_gemini, \
         patch('src.services.pdf_service.PDFService.generate_pdf') as mock_pdf:
         
        mock_igdb.return_value = [{"id": 1, "name": "Dark Souls Fake", "cover_url": ""}]
        mock_gemini.return_value = {"titulo": "GDD Fantástico", "mecanicas": ["Dash"], "historia": "Uma longa história"}
        
        # Preenche o formulário
        window.form_panel.input_nome.setText("E2E Test")
        window.form_panel.input_idade.setText("25")
        window.form_panel.input_tempo.setText("3 meses")
        
        # Busca jogo
        window.game_selector.input_search.setText("Dark Souls")
        qtbot.mouseClick(window.game_selector.btn_search, Qt.LeftButton)
        
        # Espera busca terminar
        def igdb_finished():
            assert window.game_selector.list_games.count() > 0
        qtbot.waitUntil(igdb_finished, timeout=2000)
        
        # Seleciona o jogo
        window.game_selector.list_games.item(0).setSelected(True)
        
        # Botão deve estar habilitado
        assert window.form_panel.btn_generate.isEnabled() is True
        
        # Clica em Gerar
        qtbot.mouseClick(window.form_panel.btn_generate, Qt.LeftButton)
        
        # Verifica se loading apareceu
        from PySide6.QtWidgets import QApplication
        QApplication.processEvents()
        assert window.loading_overlay.isVisible() is True
        
        # Espera GeminiWorker terminar e ir para resultado
        def gemini_finished():
            assert window.right_stack.currentWidget() == window.result_panel
            assert window.loading_overlay.isVisible() is False
        qtbot.waitUntil(gemini_finished, timeout=3000)
        
        # Verifica resultado na tela
        assert "GDD Fantástico" in window.result_panel.resultado_text.text()
        
        # Simula salvar (mockando o QFileDialog em outro teste ou aqui se necessário)
        # Por simplicidade, verificamos se o botão de reiniciar limpa tudo
        qtbot.mouseClick(window.result_panel.btn_restart, Qt.LeftButton)
        assert window.right_stack.currentWidget() == window.game_selector
        assert window.form_panel.input_nome.text() == ""

def test_thread_safety():
    """Testa se a herança de QThread foi implementada corretamente."""
    worker = IGDBWorker("test")
    assert isinstance(worker, QThread)
    assert hasattr(worker, 'finished')
    assert hasattr(worker, 'error')
