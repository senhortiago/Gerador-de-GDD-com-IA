from PySide6.QtWidgets import (QWidget, QVBoxLayout, QLabel, 
                             QPushButton, QLineEdit, QComboBox, QGraphicsBlurEffect, QListWidget, QAbstractItemView)
from PySide6.QtCore import Qt

class GlassPanel(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # Fundo borrado (não afeta os filhos)
        self.bg_widget = QWidget(self)
        self.bg_widget.setProperty("class", "GlassPanel")
        
        blur = QGraphicsBlurEffect(self)
        blur.setBlurRadius(15)
        self.bg_widget.setGraphicsEffect(blur)
        
        # O layout principal fica no widget de conteúdo que não possui blur
        self.content_widget = QWidget(self)
        self.layout = QVBoxLayout(self.content_widget)
        self.layout.setContentsMargins(20, 20, 20, 20)
        
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.addWidget(self.content_widget)

    def resizeEvent(self, event):
        # Mantém o fundo sincronizado com o tamanho do painel
        self.bg_widget.resize(self.size())
        super().resizeEvent(event)

class BaseScreen(QWidget):
    def __init__(self):
        super().__init__()
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setAlignment(Qt.AlignCenter)
        
        self.panel = GlassPanel()
        self.main_layout.addWidget(self.panel)

class Screen1Identificacao(BaseScreen):
    def __init__(self):
        super().__init__()
        title = QLabel("1. Identificação")
        title.setObjectName("TitleLabel")
        self.panel.layout.addWidget(title)
        
        self.input_nome = QLineEdit()
        self.input_nome.setPlaceholderText("Seu Nome")
        self.panel.layout.addWidget(self.input_nome)
        
        self.input_idade = QLineEdit()
        self.input_idade.setPlaceholderText("Sua Idade")
        self.panel.layout.addWidget(self.input_idade)
        
        self.btn_next = QPushButton("Próximo")
        self.panel.layout.addWidget(self.btn_next)

class Screen2IGDB(BaseScreen):
    def __init__(self):
        super().__init__()
        title = QLabel("2. Referências IGDB")
        title.setObjectName("TitleLabel")
        self.panel.layout.addWidget(title)
        
        self.input_search = QLineEdit()
        self.input_search.setPlaceholderText("Buscar Jogos...")
        self.panel.layout.addWidget(self.input_search)
        
        self.btn_search = QPushButton("Buscar")
        self.panel.layout.addWidget(self.btn_search)
        
        self.list_games = QListWidget()
        self.list_games.setSelectionMode(QAbstractItemView.MultiSelection)
        self.panel.layout.addWidget(self.list_games)
        
        self.btn_next = QPushButton("Próximo")
        self.panel.layout.addWidget(self.btn_next)

class Screen3Config(BaseScreen):
    def __init__(self):
        super().__init__()
        title = QLabel("3. Configurações do Projeto")
        title.setObjectName("TitleLabel")
        self.panel.layout.addWidget(title)
        
        self.combo_level = QComboBox()
        self.combo_level.addItems(["Level 0", "Level 1", "Level 2", "Level 3", "Level 4"])
        self.panel.layout.addWidget(self.combo_level)

        self.combo_plataforma = QComboBox()
        self.combo_plataforma.addItems(["PC", "Mobile", "Console", "Web"])
        self.panel.layout.addWidget(self.combo_plataforma)

        self.input_tempo = QLineEdit()
        self.input_tempo.setPlaceholderText("Tempo estimado (ex: 3 meses)")
        self.panel.layout.addWidget(self.input_tempo)
        
        self.combo_engine = QComboBox()
        self.combo_engine.addItems(["Unity", "Unreal", "Godot", "Outro"])
        self.panel.layout.addWidget(self.combo_engine)
        
        self.btn_next = QPushButton("Gerar GDD")
        self.panel.layout.addWidget(self.btn_next)

class Screen4Loading(BaseScreen):
    def __init__(self):
        super().__init__()
        title = QLabel("4. Gerando GDD...")
        title.setObjectName("TitleLabel")
        self.panel.layout.addWidget(title)
        
        self.loading_lbl = QLabel("Aguarde a IA processar suas ideias...")
        self.loading_lbl.setAlignment(Qt.AlignCenter)
        self.panel.layout.addWidget(self.loading_lbl)

class Screen5Resultado(BaseScreen):
    def __init__(self):
        super().__init__()
        title = QLabel("5. Resultado GDD")
        title.setObjectName("TitleLabel")
        self.panel.layout.addWidget(title)
        
        self.resultado_text = QLabel("Seu GDD foi gerado com sucesso!")
        self.panel.layout.addWidget(self.resultado_text)
        
        self.btn_save = QPushButton("Salvar PDF")
        self.panel.layout.addWidget(self.btn_save)
        
        self.btn_restart = QPushButton("Fazer Outro")
        self.panel.layout.addWidget(self.btn_restart)
