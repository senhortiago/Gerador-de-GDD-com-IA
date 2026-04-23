import os
import pytest
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt
from src.ui.main_window import MainWindow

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
    window.game_selector.list_games.addItem("Jogo Teste")
    window.game_selector.list_games.item(0).setSelected(True)
    
    # Agora deve estar habilitado
    assert window.form_panel.btn_generate.isEnabled() is True
    
    # Se limpar um campo, deve desativar de novo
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
