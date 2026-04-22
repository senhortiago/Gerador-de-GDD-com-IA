import os
import tracemalloc
import pytest
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt
from src.ui.main_window import MainWindow

def test_visual_blur_effect_applied(qtbot):
    """Testes para assegurar que o QGraphicsBlurEffect está aplicado."""
    window = MainWindow()
    qtbot.addWidget(window)
    
    # Navega para tela 1
    window.navigate_to(1)
    
    # Verifica se a tela atual tem o GlassPanel com efeito Blur no bg_widget
    panel = window.current_screen.panel
    effect = panel.bg_widget.graphicsEffect()
    assert effect is not None, "QGraphicsBlurEffect não aplicado ao GlassPanel!"
    assert effect.blurRadius() > 0, "BlurRadius deve ser configurado."

def test_screen_navigation(qtbot):
    """Teste simulando cliques avançando da Tela 1 até a Tela 5."""
    window = MainWindow()
    qtbot.addWidget(window)
    
    assert window.current_screen.__class__.__name__ == "Screen1Identificacao"
    
    qtbot.mouseClick(window.current_screen.btn_next, Qt.LeftButton)
    assert window.current_screen.__class__.__name__ == "Screen2IGDB"
    
    qtbot.mouseClick(window.current_screen.btn_next, Qt.LeftButton)
    assert window.current_screen.__class__.__name__ == "Screen3Config"

    qtbot.mouseClick(window.current_screen.btn_next, Qt.LeftButton)
    assert window.current_screen.__class__.__name__ == "Screen4Loading"

    qtbot.mouseClick(window.current_screen.btn_next, Qt.LeftButton)
    assert window.current_screen.__class__.__name__ == "Screen5Resultado"

def test_ui_memory_leak(qtbot):
    """
    O teste deve transitar entre as 5 telas umas 20 vezes, medir a RAM usada, 
    e comprovar que os QWidget antigos estão sendo destruídos (deleteLater) 
    e não acumulando invisíveis.
    """
    window = MainWindow()
    qtbot.addWidget(window)
    
    tracemalloc.start()
    snapshot1 = tracemalloc.take_snapshot()
    
    # Transita 20 vezes pelo fluxo inteiro
    for _ in range(20):
        window.navigate_to(1)
        QApplication.processEvents()
        window.navigate_to(2)
        QApplication.processEvents()
        window.navigate_to(3)
        QApplication.processEvents()
        window.navigate_to(4)
        QApplication.processEvents()
        window.navigate_to(5)
        QApplication.processEvents()
        
    window.navigate_to(1)
    QApplication.processEvents()
    
    snapshot2 = tracemalloc.take_snapshot()
    tracemalloc.stop()
    
    stats = snapshot2.compare_to(snapshot1, 'lineno')
    total_diff = sum(stat.size_diff for stat in stats)
    
    # Limite aceitável em torno de 5MB para overhead do Python.
    # Se os widgets de PyQt não fossem deletados (deleteLater), o vazamento seria gigantesco em 100 telas criadas.
    assert total_diff < 5 * 1024 * 1024, f"Vazamento de memória excessivo na navegação de UI: {total_diff} bytes"
