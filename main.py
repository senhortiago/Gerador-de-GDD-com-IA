import sys
import os

# Adiciona o diretório atual ao PYTHONPATH para permitir imports da pasta src
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from PySide6.QtWidgets import QApplication
from src.ui.main_window import MainWindow
from src.controllers.main_controller import MainController

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    controller = MainController(window)
    window.show()
    sys.exit(app.exec())
