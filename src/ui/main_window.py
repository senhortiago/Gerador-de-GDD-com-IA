import os
from PySide6.QtWidgets import QMainWindow, QVBoxLayout, QWidget, QHBoxLayout, QLabel, QPushButton
from PySide6.QtCore import Qt, QPoint
from PySide6.QtGui import QMouseEvent

class CustomTitleBar(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(40)
        self.setStyleSheet("background-color: rgba(26, 11, 12, 0.8);")
        
        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 0, 10, 0)
        
        self.title = QLabel("GDD Generator")
        self.title.setStyleSheet("color: #F8F9FA; font-weight: bold;")
        
        self.btn_close = QPushButton("X")
        self.btn_close.setFixedSize(30, 30)
        self.btn_close.setStyleSheet("background-color: transparent; color: #F8F9FA;")
        self.btn_close.clicked.connect(self.window().close)
        
        layout.addWidget(self.title)
        layout.addStretch()
        layout.addWidget(self.btn_close)
        
        self.startPos = None

    def mousePressEvent(self, event: QMouseEvent):
        if event.button() == Qt.LeftButton:
            self.startPos = event.globalPosition().toPoint()

    def mouseMoveEvent(self, event: QMouseEvent):
        if self.startPos:
            delta = event.globalPosition().toPoint() - self.startPos
            self.window().move(self.window().pos() + delta)
            self.startPos = event.globalPosition().toPoint()

    def mouseReleaseEvent(self, event: QMouseEvent):
        self.startPos = None

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        # Configuração de Qt.FramelessWindowHint
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Window)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.resize(1024, 768)
        self.setObjectName("MainWindow")
        
        central_widget = QWidget()
        central_widget.setObjectName("MainWindow")
        self.setCentralWidget(central_widget)
        
        self.main_layout = QVBoxLayout(central_widget)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(0)
        
        self.title_bar = CustomTitleBar(self)
        self.main_layout.addWidget(self.title_bar)
        
        self.current_screen = None
        self._load_styles()
        
        # Start at screen 1
        self.navigate_to(1)

    def navigate_to(self, screen_index):
        from src.ui.screens import Screen1Identificacao, Screen2IGDB, Screen3Config, Screen4Loading, Screen5Resultado
        
        if self.current_screen:
            # Delete old screen to prevent memory leaks as required
            self.main_layout.removeWidget(self.current_screen)
            self.current_screen.deleteLater()
            self.current_screen = None

        if screen_index == 1:
            self.current_screen = Screen1Identificacao()
        elif screen_index == 2:
            self.current_screen = Screen2IGDB()
        elif screen_index == 3:
            self.current_screen = Screen3Config()
        elif screen_index == 4:
            self.current_screen = Screen4Loading()
        elif screen_index == 5:
            self.current_screen = Screen5Resultado()

        self.main_layout.addWidget(self.current_screen)

    def _load_styles(self):
        style_path = os.path.join(os.path.dirname(__file__), "styles.qss")
        if os.path.exists(style_path):
            with open(style_path, "r", encoding="utf-8") as f:
                self.setStyleSheet(f.read())
