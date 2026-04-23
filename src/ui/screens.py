from PySide6.QtWidgets import (QWidget, QVBoxLayout, QLabel, 
                             QPushButton, QLineEdit, QComboBox, QGraphicsBlurEffect, 
                             QListWidget, QAbstractItemView, QHBoxLayout, QFrame, QGraphicsDropShadowEffect)
from PySide6.QtGui import QColor, QIcon
from PySide6.QtCore import Qt, QSize
import os

ASSETS_DIR = os.path.join(os.path.dirname(__file__), "assets")

class GlassPanel(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # Container externo para a Sombra
        self.bg_widget = QFrame(self)
        self.bg_widget.setAttribute(Qt.WA_StyledBackground)
        
        self.shadow = QGraphicsDropShadowEffect(self)
        self.shadow.setBlurRadius(30)
        self.shadow.setXOffset(0)
        self.shadow.setYOffset(10)
        self.shadow.setColor(QColor(0, 0, 0, 180))
        self.bg_widget.setGraphicsEffect(self.shadow)
        
        # Widget interno para o Blur e Estilo Glass (Rounded)
        self.blur_widget = QWidget(self.bg_widget)
        self.blur_widget.setObjectName("GlassPanelInner")
        self.blur_widget.setProperty("class", "GlassPanel")
        
        self.blur_effect = QGraphicsBlurEffect(self)
        self.blur_effect.setBlurRadius(15)
        self.blur_widget.setGraphicsEffect(self.blur_effect)

        # Widget para a borda (separado para não borrar)
        self.border_widget = QFrame(self.bg_widget)
        self.border_widget.setObjectName("GlassPanelBorder")
        self.border_widget.setAttribute(Qt.WA_StyledBackground)
        
        # O layout principal fica no widget de conteúdo
        self.content_widget = QWidget(self)
        self.layout = QVBoxLayout(self.content_widget)
        self.layout.setContentsMargins(25, 25, 25, 25)
        self.layout.setSpacing(10)
        
        main_layout = QVBoxLayout(self)
        margin = 15
        main_layout.setContentsMargins(margin, margin, margin, margin)
        main_layout.addWidget(self.content_widget)

    def resizeEvent(self, event):
        self.bg_widget.resize(self.size())
        # O blur_widget e border_widget devem deixar um espaço (margin) para a sombra respirar e aparecer arredondada
        margin = 15
        geom = (margin, margin, self.width() - 2*margin, self.height() - 2*margin)
        self.blur_widget.setGeometry(*geom)
        self.border_widget.setGeometry(*geom)
        super().resizeEvent(event)

class IdentificationForm(GlassPanel):
    def __init__(self, parent=None):
        super().__init__(parent)
        
        title = QLabel("Identificação")
        title.setObjectName("TitleLabel")
        self.layout.addWidget(title)
        
        subtitle = QLabel("Dados do autor e do projeto")
        subtitle.setObjectName("SubtitleLabel")
        self.layout.addWidget(subtitle)
        
        self.layout.addWidget(QLabel("Nome Completo", objectName="FieldLabel"))
        self.input_nome = QLineEdit()
        self.input_nome.setPlaceholderText("Ex: Hideo Kojima")
        self.layout.addWidget(self.input_nome)
        
        self.layout.addWidget(QLabel("Idade", objectName="FieldLabel"))
        self.input_idade = QLineEdit()
        self.input_idade.setPlaceholderText("Ex: 35")
        self.layout.addWidget(self.input_idade)
        
        self.layout.addWidget(QLabel("Nível de Detalhe", objectName="FieldLabel"))
        self.combo_level = QComboBox()
        self.combo_level.addItems(["Level 0 (Resumo)", "Level 1 (Básico)", "Level 2 (Médio)", "Level 3 (Completo)", "Level 4 (Hardcore)"])
        self.layout.addWidget(self.combo_level)

        self.layout.addWidget(QLabel("Plataforma Alvo", objectName="FieldLabel"))
        self.combo_plataforma = QComboBox()
        self.combo_plataforma.addItems(["PC", "Mobile", "Console", "Web", "Cross-platform"])
        self.layout.addWidget(self.combo_plataforma)

        self.layout.addWidget(QLabel("Motor Gráfico (Engine)", objectName="FieldLabel"))
        self.combo_engine = QComboBox()
        self.combo_engine.addItems(["Unity", "Unreal Engine 5", "Godot", "Gamemaker", "Custom Engine"])
        self.layout.addWidget(self.combo_engine)
        
        self.layout.addWidget(QLabel("Tempo de Desenvolvimento", objectName="FieldLabel"))
        self.input_tempo = QLineEdit()
        self.input_tempo.setPlaceholderText("Ex: 6 meses")
        self.layout.addWidget(self.input_tempo)
        
        self.layout.addStretch()
        
        self.btn_generate = QPushButton(" Gerar GDD")
        self.btn_generate.setIcon(QIcon(os.path.join(ASSETS_DIR, "generate.png")))
        self.btn_generate.setIconSize(QSize(20, 20))
        self.btn_generate.setEnabled(False)
        self.btn_generate.setFixedHeight(50)
        self.layout.addWidget(self.btn_generate)

class GameSelector(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(15)
        
        # Header area
        header_layout = QVBoxLayout()
        title = QLabel("Templates por Gênero")
        title.setObjectName("TitleLabel")
        header_layout.addWidget(title)
        
        subtitle = QLabel("Selecione jogos famosos para basear a estrutura do seu GDD.")
        subtitle.setObjectName("SubtitleLabel")
        header_layout.addWidget(subtitle)
        self.main_layout.addLayout(header_layout)
        
        # Search area
        search_panel = GlassPanel()
        search_panel.layout.setContentsMargins(10, 10, 10, 10)
        
        search_layout = QHBoxLayout()
        self.input_search = QLineEdit()
        self.input_search.setPlaceholderText("Buscar modelos de jogos famosos...")
        search_layout.addWidget(self.input_search)
        
        self.btn_search = QPushButton(" Buscar")
        self.btn_search.setIcon(QIcon(os.path.join(ASSETS_DIR, "search.png")))
        self.btn_search.setIconSize(QSize(16, 16))
        self.btn_search.setFixedWidth(120)
        search_layout.addWidget(self.btn_search)
        
        search_panel.content_widget.layout().addLayout(search_layout)
        self.main_layout.addWidget(search_panel)
        
        # List area
        self.list_games = QListWidget()
        self.list_games.setSelectionMode(QAbstractItemView.MultiSelection)
        self.main_layout.addWidget(self.list_games)

class LoadingOverlay(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("LoadingOverlay")
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setAlignment(Qt.AlignCenter)
        
        self.panel = GlassPanel()
        self.panel.setFixedSize(450, 250)
        
        title = QLabel("Gerando GDD...")
        title.setObjectName("TitleLabel")
        title.setAlignment(Qt.AlignCenter)
        self.panel.layout.addWidget(title)
        
        self.loading_lbl = QLabel("Aguarde enquanto a IA processa suas ideias...")
        self.loading_lbl.setObjectName("SubtitleLabel")
        self.loading_lbl.setAlignment(Qt.AlignCenter)
        self.loading_lbl.setWordWrap(True)
        self.panel.layout.addWidget(self.loading_lbl)
        
        self.main_layout.addWidget(self.panel)
        self.hide() # Hidden by default

class ResultPanel(GlassPanel):
    def __init__(self, parent=None):
        super().__init__(parent)
        title = QLabel("Resultado GDD")
        title.setObjectName("TitleLabel")
        self.layout.addWidget(title)
        
        self.resultado_text = QLabel("Seu GDD foi gerado com sucesso!")
        self.resultado_text.setWordWrap(True)
        self.layout.addWidget(self.resultado_text)
        
        self.layout.addStretch()
        
        self.btn_save = QPushButton(" Salvar PDF")
        self.btn_save.setIcon(QIcon(os.path.join(ASSETS_DIR, "pdf.png")))
        self.btn_save.setIconSize(QSize(18, 18))
        self.btn_save.setFixedHeight(45)
        self.layout.addWidget(self.btn_save)
        
        self.btn_restart = QPushButton(" Fazer Outro")
        self.btn_restart.setIcon(QIcon(os.path.join(ASSETS_DIR, "restart.png")))
        self.btn_restart.setIconSize(QSize(18, 18))
        self.btn_restart.setObjectName("SecondaryButton") # Optional: style differently
        self.btn_restart.setFixedHeight(40)
        self.layout.addWidget(self.btn_restart)
        self.hide()
