import os
from PySide6.QtWidgets import QMainWindow, QVBoxLayout, QWidget, QHBoxLayout, QLabel, QPushButton, QStackedWidget, QGraphicsBlurEffect
from PySide6.QtCore import Qt, QPoint
from PySide6.QtGui import QMouseEvent, QColor
from src.ui.screens import IdentificationForm, GameSelector, LoadingOverlay, ResultPanel

class CustomTitleBar(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(50)
        self.setObjectName("TitleBar")
        self.setAttribute(Qt.WA_StyledBackground)
        
        layout = QHBoxLayout(self)
        layout.setContentsMargins(20, 0, 20, 0)
        layout.setAlignment(Qt.AlignVCenter)
        
        self.logo = QLabel("🔴") # Simple icon
        self.title = QLabel("GDD GENERATOR AI")
        self.title.setStyleSheet("color: #F8F9FA; font-weight: 800; letter-spacing: 1px; font-size: 14px;")
        
        self.btn_minimize = QPushButton("–") # En dash
        self.btn_minimize.setFixedSize(16, 16)
        self.btn_minimize.setCursor(Qt.PointingHandCursor)
        self.btn_minimize.setObjectName("MinimizeButton")
        self.btn_minimize.clicked.connect(self.window().showMinimized)
        
        self.btn_maximize = QPushButton("+")
        self.btn_maximize.setFixedSize(16, 16)
        self.btn_maximize.setCursor(Qt.PointingHandCursor)
        self.btn_maximize.setObjectName("MaximizeButton")
        self.btn_maximize.clicked.connect(self.toggle_maximize)
        
        self.btn_close = QPushButton("×") # Multiplication sign
        self.btn_close.setFixedSize(16, 16)
        self.btn_close.setCursor(Qt.PointingHandCursor)
        self.btn_close.setObjectName("CloseButton")
        self.btn_close.clicked.connect(self.window().close)
        
        layout.addWidget(self.logo)
        layout.addWidget(self.title)
        layout.addStretch()
        
        # macOS style buttons container
        self.controls_layout = QHBoxLayout()
        self.controls_layout.setSpacing(10)
        self.controls_layout.setContentsMargins(0, 0, 0, 0)
        self.controls_layout.addWidget(self.btn_close)
        self.controls_layout.addWidget(self.btn_minimize)
        self.controls_layout.addWidget(self.btn_maximize)
        layout.addLayout(self.controls_layout)
        
        self.startPos = None

    def mousePressEvent(self, event: QMouseEvent):
        if event.button() == Qt.LeftButton:
            self.startPos = event.globalPosition().toPoint()

    def mouseMoveEvent(self, event: QMouseEvent):
        if self.startPos:
            delta = event.globalPosition().toPoint() - self.startPos
            self.window().move(self.window().pos() + delta)
            self.startPos = event.globalPosition().toPoint()

    def mouseDoubleClickEvent(self, event: QMouseEvent):
        if event.button() == Qt.LeftButton:
            self.toggle_maximize()

    def toggle_maximize(self):
        if self.window().isMaximized():
            self.window().showNormal()
        else:
            self.window().showMaximized()

    def mouseReleaseEvent(self, event: QMouseEvent):
        self.startPos = None

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Window)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.resize(1200, 800)
        self.setObjectName("MainWindow")
        
        central_widget = QWidget()
        central_widget.setObjectName("MainWindow")
        self.setCentralWidget(central_widget)
        
        self.main_layout = QVBoxLayout(central_widget)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(0)
        
        # Title Bar
        self.title_bar = CustomTitleBar(self)
        self.main_layout.addWidget(self.title_bar)
        
        # Content Area
        self.content_container = QWidget()
        self.content_layout = QHBoxLayout(self.content_container)
        self.content_layout.setContentsMargins(30, 30, 30, 30)
        self.content_layout.setSpacing(30)
        
        # Left Panel: Form
        self.form_panel = IdentificationForm()
        self.form_panel.setFixedWidth(350)
        self.content_layout.addWidget(self.form_panel)
        
        # Right Panel: Game Selector or Result
        self.right_stack = QStackedWidget()
        
        self.game_selector = GameSelector()
        self.result_panel = ResultPanel()
        
        self.right_stack.addWidget(self.game_selector)
        self.right_stack.addWidget(self.result_panel)
        
        self.content_layout.addWidget(self.right_stack)
        
        self.main_layout.addWidget(self.content_container)
        
        # Loading Overlay (covers everything)
        self.loading_overlay = LoadingOverlay(self)
        
        self._load_styles()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.loading_overlay.resize(self.size())

    def show_loading(self, show=True):
        if show:
            # Apply blur to background
            blur = QGraphicsBlurEffect(self)
            blur.setBlurRadius(15)
            self.content_container.setGraphicsEffect(blur)
            
            self.loading_overlay.show()
            self.loading_overlay.raise_()
        else:
            # Remove blur
            self.content_container.setGraphicsEffect(None)
            self.loading_overlay.hide()

    def show_result(self):
        self.right_stack.setCurrentIndex(1)
        self.result_panel.show()

    def show_selector(self):
        self.right_stack.setCurrentIndex(0)

    def _load_styles(self):
        style_path = os.path.join(os.path.dirname(__file__), "styles.qss")
        if os.path.exists(style_path):
            with open(style_path, "r", encoding="utf-8") as f:
                self.setStyleSheet(f.read())
