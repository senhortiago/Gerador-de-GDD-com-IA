from PySide6.QtCore import Qt, QSize, Signal, QThread, QPropertyAnimation, QEasingCurve, QTimer, QPoint, QEvent
from PySide6.QtGui import QColor, QIcon, QPixmap, QImage, QMouseEvent
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QLabel, 
                             QPushButton, QLineEdit, QComboBox, QGraphicsBlurEffect, 
                             QListWidget, QAbstractItemView, QHBoxLayout, QFrame, QGraphicsDropShadowEffect,
                             QScrollArea, QCompleter, QGraphicsOpacityEffect)
import os
import requests

ASSETS_DIR = os.path.join(os.path.dirname(__file__), "assets")

class ImageLoader(QThread):
    finished = Signal(bytes)
    
    def __init__(self, url):
        super().__init__()
        self.url = url
        
    def run(self):
        try:
            if self.url:
                resp = requests.get(self.url, timeout=5)
                if resp.status_code == 200:
                    self.finished.emit(resp.content)
        except:
            pass

class GameCard(QFrame):
    selected = Signal(dict, bool) # data, is_selected
    _active_loaders = set() # Keep loaders alive until they finish
    
    def __init__(self, game_data, parent=None):
        super().__init__(parent)
        self.game_data = game_data
        self.is_selected = False
        self.setObjectName("GameCard")
        self.setFixedWidth(240)
        self.setFixedHeight(320)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(8)
        
        # Cover Image
        self.img_label = QLabel()
        self.img_label.setFixedSize(220, 130)
        self.img_label.setScaledContents(True)
        self.img_label.setStyleSheet("background-color: #2D2D2D; border-radius: 12px;")
        self.img_label.setAlignment(Qt.AlignCenter)
        self.img_label.setText("Carregando...")
        layout.addWidget(self.img_label)
        
        # Title
        self.title_label = QLabel(game_data['name'])
        self.title_label.setObjectName("CardTitle")
        self.title_label.setWordWrap(True)
        layout.addWidget(self.title_label)
        
        # Summary
        summary_text = game_data.get('summary', 'Sem descrição.')
        self.summary_label = QLabel(summary_text)
        self.summary_label.setObjectName("CardSummary")
        self.summary_label.setWordWrap(True)
        self.summary_label.setFixedHeight(64)
        self.summary_label.setAlignment(Qt.AlignTop)
        layout.addWidget(self.summary_label)
        
        layout.addStretch()
        
        # Select Button
        self.btn_select = QPushButton("Selecionar")
        self.btn_select.setFixedHeight(44)
        self.btn_select.setCursor(Qt.PointingHandCursor)
        self.btn_select.clicked.connect(self.toggle_selection)
        layout.addWidget(self.btn_select)
        
        # Load Image
        if game_data.get('cover_url'):
            loader = ImageLoader(game_data['cover_url'])
            self._active_loaders.add(loader)
            loader.finished.connect(self.set_image)
            
            # Cleanup: remove from set and deleteLater
            loader.finished.connect(lambda _, l=loader: self._cleanup_loader(l))
            loader.start()
        else:
            self.img_label.setText("Sem Imagem")

    def _cleanup_loader(self, loader):
        if loader in self._active_loaders:
            self._active_loaders.remove(loader)
        loader.deleteLater()

    def set_image(self, data):
        pixmap = QPixmap()
        pixmap.loadFromData(data)
        pixmap = pixmap.scaled(220, 130, Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)
        
        # Create rounded mask
        rounded_pixmap = QPixmap(pixmap.size())
        rounded_pixmap.fill(Qt.transparent)
        
        from PySide6.QtGui import QPainter, QPainterPath
        painter = QPainter(rounded_pixmap)
        painter.setRenderHint(QPainter.Antialiasing)
        path = QPainterPath()
        path.addRoundedRect(0, 0, pixmap.width(), pixmap.height(), 12, 12)
        painter.setClipPath(path)
        painter.drawPixmap(0, 0, pixmap)
        painter.end()
        
        self.img_label.setPixmap(rounded_pixmap)

    def toggle_selection(self):
        self.is_selected = not self.is_selected
        if self.is_selected:
            self.btn_select.setText("Remover")
            self.btn_select.setObjectName("SelectedBtn")
            self.setProperty("selected", True)
        else:
            self.btn_select.setText("Selecionar")
            self.btn_select.setObjectName("")
            self.setProperty("selected", False)
        
        self.style().unpolish(self)
        self.style().polish(self)
        self.style().unpolish(self.btn_select)
        self.style().polish(self.btn_select)
        
        self.selected.emit(self.game_data, self.is_selected)

class GlassPanel(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # Container externo para a Sombra
        self.bg_widget = QFrame(self)
        self.bg_widget.setObjectName("GlassPanelOuter")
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
        self.layout.setContentsMargins(24, 24, 24, 24)
        self.layout.setSpacing(12)
        
        main_layout = QVBoxLayout(self)
        margin = 16
        main_layout.setContentsMargins(margin, margin, margin, margin)
        main_layout.addWidget(self.content_widget)

    def resizeEvent(self, event):
        self.bg_widget.resize(self.size())
        # O blur_widget e border_widget devem deixar um espaço (margin) para a sombra respirar e aparecer arredondada
        margin = 16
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

        self.layout.addWidget(QLabel("Dimensão do Jogo", objectName="FieldLabel"))
        self.combo_dimensao = QComboBox()
        self.combo_dimensao.addItems(["2D", "3D", "Misto"])
        self.layout.addWidget(self.combo_dimensao)

        self.layout.addWidget(QLabel("Motor Gráfico (Engine)", objectName="FieldLabel"))
        self.combo_engine = QComboBox()
        self.combo_engine.addItems(["Unity", "Unreal Engine 5", "Godot", "Gamemaker", "Gdevelop", "Scratch", "Roblox Studio", "Custom Engine"])
        self.layout.addWidget(self.combo_engine)

        self.layout.addWidget(QLabel("Formato de Trabalho", objectName="FieldLabel"))
        self.combo_trabalho = QComboBox()
        self.combo_trabalho.addItems(["Individual", "Em Grupo"])
        self.layout.addWidget(self.combo_trabalho)

        self.label_qtd = QLabel("Quantidade de pessoas no grupo", objectName="FieldLabel")
        self.layout.addWidget(self.label_qtd)
        self.input_qtd = QLineEdit()
        self.input_qtd.setPlaceholderText("Ex: 3")
        self.layout.addWidget(self.input_qtd)
        
        self.label_qtd.hide()
        self.input_qtd.hide()
        
        # Connect to show/hide qtd field
        self.combo_trabalho.currentTextChanged.connect(self._toggle_qtd_field)
        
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

    def _toggle_qtd_field(self, text):
        if text == "Em Grupo":
            self.label_qtd.show()
            self.input_qtd.show()
        else:
            self.label_qtd.hide()
            self.input_qtd.hide()
            self.input_qtd.clear()

class GameSelector(QWidget):
    selectionChanged = Signal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.selected_games_data = [] # Stores complete data of selected games
        
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(15)
        
        # Header area
        header_layout = QVBoxLayout()
        header_layout.setContentsMargins(16, 8, 16, 0)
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
        
        # Autocomplete setup
        self.completer = QCompleter([])
        self.completer.setCaseSensitivity(Qt.CaseInsensitive)
        self.completer.setFilterMode(Qt.MatchContains)
        self.input_search.setCompleter(self.completer)
        
        search_layout.addWidget(self.input_search)
        
        self.btn_search = QPushButton(" Buscar")
        self.btn_search.setIcon(QIcon(os.path.join(ASSETS_DIR, "search.png")))
        self.btn_search.setIconSize(QSize(16, 16))
        self.btn_search.setFixedWidth(128)
        self.btn_search.setFixedHeight(44)
        search_layout.addWidget(self.btn_search)
        
        search_panel.content_widget.layout().addLayout(search_layout)
        self.main_layout.addWidget(search_panel)
        
        # Results area with Scroll
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setObjectName("GameScrollArea")
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.scroll.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        
        self.scroll_content = QWidget()
        self.scroll_layout = QVBoxLayout(self.scroll_content)
        self.scroll_layout.setAlignment(Qt.AlignTop)
        self.scroll_layout.setSpacing(20)
        
        # Section: Selected Games (Always visible if not empty)
        self.selected_container = QWidget()
        self.selected_layout = QVBoxLayout(self.selected_container)
        self.selected_layout.setContentsMargins(0, 0, 0, 0)
        self.selected_label = QLabel("Jogos Selecionados")
        self.selected_label.setObjectName("SectionLabel")
        self.selected_layout.addWidget(self.selected_label)
        
        self.selected_cards_area = QWidget()
        self.selected_grid = QHBoxLayout(self.selected_cards_area)
        self.selected_grid.setAlignment(Qt.AlignLeft)
        self.selected_grid.setSpacing(15)
        
        self.scroll_selected = QScrollArea()
        self.scroll_selected.setWidgetResizable(True)
        self.scroll_selected.setFixedHeight(350)
        self.scroll_selected.setWidget(self.selected_cards_area)
        self.scroll_selected.setObjectName("CardsScrollInner")
        self.scroll_selected.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.scroll_selected.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        
        self.selected_layout.addWidget(self.scroll_selected)
        self.scroll_layout.addWidget(self.selected_container)
        self.selected_container.hide()
        
        # Section: Suggestions / Search Results
        self.results_container = QWidget()
        self.results_layout = QVBoxLayout(self.results_container)
        self.results_layout.setContentsMargins(0, 0, 0, 0)
        self.results_label = QLabel("Sugestões para você")
        self.results_label.setObjectName("SectionLabel")
        self.results_layout.addWidget(self.results_label)
        
        # Using a Flow-like layout for cards (HBoxLayout in a list of rows or a grid)
        # For simplicity, we'll use several QHBoxLayouts or a wrap-around logic
        self.cards_area = QWidget()
        self.cards_layout = QHBoxLayout(self.cards_area)
        self.cards_layout.setAlignment(Qt.AlignLeft)
        self.cards_layout.setSpacing(15)
        self.scroll_cards = QScrollArea()
        self.scroll_cards.setWidgetResizable(True)
        self.scroll_cards.setFixedHeight(350)
        self.scroll_cards.setWidget(self.cards_area)
        self.scroll_cards.setObjectName("CardsScrollInner")
        self.scroll_cards.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.scroll_cards.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        
        self.results_layout.addWidget(self.scroll_cards)
        self.scroll_layout.addWidget(self.results_container)
        
        self.scroll.setWidget(self.scroll_content)
        
        # Wrapping scroll in a layout with margins to align with GlassPanel
        scroll_wrapper = QVBoxLayout()
        scroll_wrapper.setContentsMargins(16, 0, 16, 16)
        scroll_wrapper.addWidget(self.scroll)
        self.main_layout.addLayout(scroll_wrapper)
        
        # Carousel Timer
        self.carousel_timer = QTimer(self)
        self.carousel_timer.timeout.connect(self.auto_scroll_carousel)
        self.start_carousel()
        
        # Setup Drag Scrolling
        self.setup_drag_scrolling(self.scroll_selected)
        self.setup_drag_scrolling(self.scroll_cards)

    def setup_drag_scrolling(self, scroll_area):
        viewport = scroll_area.viewport()
        viewport.installEventFilter(self)
        scroll_area._dragging = False
        scroll_area._last_pos = QPoint()

    def eventFilter(self, obj, event):
        target_scroll = None
        if self.scroll_selected and obj == self.scroll_selected.viewport():
            target_scroll = self.scroll_selected
        elif self.scroll_cards and obj == self.scroll_cards.viewport():
            target_scroll = self.scroll_cards

        if target_scroll:
            if event.type() == QEvent.MouseButtonPress:
                if event.button() == Qt.LeftButton:
                    target_scroll._dragging = True
                    target_scroll._last_pos = event.globalPosition().toPoint()
                    if target_scroll == self.scroll_cards:
                        self.stop_carousel()
                    return False # Let cards receive the click too
            elif event.type() == QEvent.MouseMove:
                if target_scroll._dragging:
                    current_pos = event.globalPosition().toPoint()
                    delta = current_pos - target_scroll._last_pos
                    target_scroll._last_pos = current_pos
                    
                    # Horizontal scroll
                    h_bar = target_scroll.horizontalScrollBar()
                    h_bar.setValue(h_bar.value() - delta.x())
                    return True # Consume event to prevent card interaction during drag
            elif event.type() == QEvent.MouseButtonRelease:
                if target_scroll._dragging:
                    target_scroll._dragging = False
                    # Don't restart carousel here to avoid immediate jump
                    return False
        
        return super().eventFilter(obj, event)

    def start_carousel(self):
        self.carousel_timer.start(40) # ~25 FPS

    def stop_carousel(self):
        self.carousel_timer.stop()

    def reset_carousel(self):
        self.scroll_cards.horizontalScrollBar().setValue(0)

    def auto_scroll_carousel(self):
        if not self.scroll_cards.isVisible():
            return
            
        scrollbar = self.scroll_cards.horizontalScrollBar()
        if scrollbar.maximum() <= 0:
            return
            
        current = scrollbar.value()
        if current >= scrollbar.maximum():
            scrollbar.setValue(0)
        else:
            scrollbar.setValue(current + 1)

    def clear_results(self):
        while self.cards_layout.count():
            item = self.cards_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

    def add_result_card(self, game_data):
        card = GameCard(game_data)
        # Check if already selected
        if any(g['id'] == game_data['id'] for g in self.selected_games_data):
            card.toggle_selection()
            
        card.selected.connect(self.handle_card_selection)
        self.cards_layout.addWidget(card)

    def handle_card_selection(self, data, is_selected):
        if is_selected:
            if not any(g['id'] == data['id'] for g in self.selected_games_data):
                self.selected_games_data.append(data)
        else:
            self.selected_games_data = [g for g in self.selected_games_data if g['id'] != data['id']]
        
        self.update_selected_ui()
        self.selectionChanged.emit()

    def update_selected_ui(self):
        # Clear selected grid
        while self.selected_grid.count():
            item = self.selected_grid.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        if self.selected_games_data:
            self.selected_container.show()
            for game in self.selected_games_data:
                # Mini card or just a chip? Let's use a small card
                card = GameCard(game)
                card.toggle_selection() # Set to selected state
                card.selected.connect(self.handle_card_selection)
                self.selected_grid.addWidget(card)
        else:
            self.selected_container.hide()

    def update_autocomplete(self, names):
        from PySide6.QtCore import QStringListModel
        model = QStringListModel(names)
        self.completer.setModel(model)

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
        
        # Opacity effect for breathing animation
        self.opacity_effect = QGraphicsOpacityEffect(self.panel)
        self.panel.setGraphicsEffect(self.opacity_effect)
        
        self.anim = QPropertyAnimation(self.opacity_effect, b"opacity")
        self.anim.setDuration(1200)
        self.anim.setStartValue(0.7)
        self.anim.setEndValue(1.0)
        self.anim.setEasingCurve(QEasingCurve.InOutSine)
        self.anim.setLoopCount(-1)

        self.hide() # Hidden by default

    def showEvent(self, event):
        super().showEvent(event)
        if hasattr(self, 'anim'):
            self.anim.start()

    def hideEvent(self, event):
        super().hideEvent(event)
        if hasattr(self, 'anim'):
            self.anim.stop()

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
        self.btn_save.setFixedHeight(48)
        self.layout.addWidget(self.btn_save)
        
        self.btn_restart = QPushButton(" Fazer Outro")
        self.btn_restart.setIcon(QIcon(os.path.join(ASSETS_DIR, "restart.png")))
        self.btn_restart.setIconSize(QSize(18, 18))
        self.btn_restart.setObjectName("SecondaryButton") # Optional: style differently
        self.btn_restart.setFixedHeight(44)
        self.layout.addWidget(self.btn_restart)
        self.hide()
