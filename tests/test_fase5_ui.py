import os
import pytest
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt
from src.ui.main_window import MainWindow
from unittest.mock import MagicMock

def test_layout_structure(qtbot):
    """Verifica se a estrutura de layout dividido foi criada corretamente."""
    window = MainWindow()
    qtbot.addWidget(window)
    
    assert window.form_panel is not None
    assert window.game_selector is not None
    assert window.right_stack.currentWidget() == window.game_selector

def test_visual_blur_effect_applied(qtbot):
    """Testes para assegurar que o QGraphicsBlurEffect está aplicado aos painéis."""
    window = MainWindow()
    qtbot.addWidget(window)
    
    # Verifica se o FormPanel tem o GlassPanelBg com efeito Blur
    effect = window.form_panel.bg_widget.graphicsEffect()
    assert effect is not None, "QGraphicsBlurEffect não aplicado ao FormPanel!"
    assert effect.blurRadius() > 0, "BlurRadius deve ser configurado."

def test_validation_rule(qtbot):
    """
    Testa a regra: 'Só consegue enviar tendo todos os campos preenchidos'.
    """
    from src.controllers.main_controller import MainController
    window = MainWindow()
    controller = MainController(window)
    qtbot.addWidget(window)
    
    # Inicialmente desativado
    assert window.form_panel.btn_generate.isEnabled() is False
    
    # Preenche campos parcialmente
    window.form_panel.input_nome.setText("Teste")
    assert window.form_panel.btn_generate.isEnabled() is False
    
    window.form_panel.input_idade.setText("30")
    assert window.form_panel.btn_generate.isEnabled() is False
    
    window.form_panel.input_tempo.setText("1 mes")
    assert window.form_panel.btn_generate.isEnabled() is False
    
    # Adiciona um jogo (seleção)
    window.game_selector.list_games = MagicMock()
    # Mockando a seleção real do card, ou preenchendo diretamente no controller para simplificar o teste de UI,
    # mas o MainController lê do `window.game_selector.selected_games_data`.
    window.game_selector.selected_games_data = [{"id": 1, "name": "Jogo Teste"}]
    
    controller.validate_form() # Chama manualmente para testar o bypass do signal mock
    
    # Agora deve estar habilitado, porque o combobox de trabalho padrao é "Individual"
    assert window.form_panel.btn_generate.isEnabled() is True
    
    # Mudar para 'Em Grupo' deve desativar o botão se a qtd não estiver preenchida
    window.form_panel.combo_trabalho.setCurrentText("Em Grupo")
    assert window.form_panel.btn_generate.isEnabled() is False
    
    window.form_panel.input_qtd.setText("4")
    assert window.form_panel.btn_generate.isEnabled() is True

    # Se limpar um campo base, deve desativar de novo
    window.form_panel.input_nome.clear()
    assert window.form_panel.btn_generate.isEnabled() is False

def test_loading_overlay_visibility(qtbot):
    """Verifica se o overlay de loading funciona."""
    window = MainWindow()
    window.show() # Ensure window is visible for isVisible() to work on children
    qtbot.addWidget(window)
    
    assert window.loading_overlay.isVisible() is False
    window.show_loading(True)
    QApplication.processEvents()
    assert window.loading_overlay.isVisible() is True
    window.show_loading(False)
    QApplication.processEvents()
    assert window.loading_overlay.isVisible() is False
