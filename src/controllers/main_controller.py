from PySide6.QtWidgets import QMessageBox, QFileDialog
from src.controllers.workers import IGDBWorker, GeminiWorker
from src.services.pdf_service import PDFService
from src.ui.main_window import MainWindow

class Session:
    def __init__(self):
        self.nome = ""
        self.idade = 0
        self.jogos_selecionados = []
        self.level = ""
        self.plataforma = ""
        self.engine = ""
        self.tempo = ""
        self.gdd_result = None

    def clear(self):
        self.__init__()

class MainController:
    def __init__(self, main_window: MainWindow):
        self.window = main_window
        self.session = Session()
        self.igdb_worker = None
        self.gemini_worker = None
        
        # Intercepta navegação da MainWindow para vincular os eventos (Signals)
        self._original_navigate = self.window.navigate_to
        self.window.navigate_to = self.custom_navigate_to
        
        # Vamos para a tela 1 inicializando eventos
        self.window.navigate_to(1)

    def custom_navigate_to(self, index):
        self._original_navigate(index)
        screen = self.window.current_screen

        if index == 1:
            screen.btn_next.clicked.connect(self.handle_screen1_next)
        elif index == 2:
            screen.btn_search.clicked.connect(self.handle_igdb_search)
            screen.btn_next.clicked.connect(self.handle_screen2_next)
        elif index == 3:
            screen.btn_next.clicked.connect(self.handle_screen3_next)
        elif index == 4:
            # Ao entrar na tela de loading, iniciamos a worker thread da IA
            self.run_gemini()
        elif index == 5:
            self.setup_screen5()
            screen.btn_save.clicked.connect(self.handle_save_pdf)
            screen.btn_restart.clicked.connect(self.handle_restart)

    def handle_screen1_next(self):
        screen = self.window.current_screen
        self.session.nome = screen.input_nome.text()
        idade_str = screen.input_idade.text()
        self.session.idade = int(idade_str) if idade_str.isdigit() else 0
        self.window.navigate_to(2)

    def handle_igdb_search(self):
        screen = self.window.current_screen
        query = screen.input_search.text()
        if not query:
            return
            
        screen.btn_search.setEnabled(False)
        self.igdb_worker = IGDBWorker(query)
        self.igdb_worker.finished.connect(self.on_igdb_success)
        self.igdb_worker.error.connect(self.on_igdb_error)
        self.igdb_worker.start()

    def on_igdb_success(self, results):
        screen = self.window.current_screen
        if getattr(screen, "list_games", None):
            screen.list_games.clear()
            for r in results:
                screen.list_games.addItem(r['name'])
        if getattr(screen, "btn_search", None):
            screen.btn_search.setEnabled(True)

    def on_igdb_error(self, err):
        QMessageBox.warning(self.window, "Erro", f"Falha ao buscar IGDB: {err}")
        screen = self.window.current_screen
        if getattr(screen, "btn_search", None):
            screen.btn_search.setEnabled(True)

    def handle_screen2_next(self):
        screen = self.window.current_screen
        selected = screen.list_games.selectedItems()
        self.session.jogos_selecionados = [i.text() for i in selected] if selected else ["Nenhum selecionado"]
        self.window.navigate_to(3)

    def handle_screen3_next(self):
        screen = self.window.current_screen
        self.session.level = screen.combo_level.currentText()
        self.session.plataforma = screen.combo_plataforma.currentText()
        self.session.engine = screen.combo_engine.currentText()
        self.session.tempo = screen.input_tempo.text()
        self.window.navigate_to(4)

    def run_gemini(self):
        self.gemini_worker = GeminiWorker(self.session.nome, self.session.idade, self.session.plataforma, self.session.jogos_selecionados)
        self.gemini_worker.finished.connect(self.on_gemini_success)
        self.gemini_worker.error.connect(self.on_gemini_error)
        self.gemini_worker.start()

    def on_gemini_success(self, result):
        self.session.gdd_result = result
        self.window.navigate_to(5)

    def on_gemini_error(self, err):
        QMessageBox.critical(self.window, "Erro", f"Falha na IA: {err}")
        self.window.navigate_to(3) # Volta pra configuração

    def setup_screen5(self):
        screen = self.window.current_screen
        if self.session.gdd_result:
            titulo = self.session.gdd_result.get('titulo', 'Jogo Sem Título')
            screen.resultado_text.setText(f"GDD Gerado com Sucesso: {titulo}\n\nO documento está pronto para ser salvo.")

    def handle_save_pdf(self):
        import unicodedata
        import re
        from datetime import datetime
        
        def remove_accents(input_str):
            nfkd_form = unicodedata.normalize('NFKD', input_str)
            return u"".join([c for c in nfkd_form if not unicodedata.combining(c)])

        # Gerar o nome padrão sugerido para a janela de salvar
        aluno_nome = self.session.nome
        primeiro_nome = aluno_nome.split(" ")[0] if aluno_nome else "Aluno"
        primeiro_nome = remove_accents(primeiro_nome)
        
        jogo_nome_raw = self.session.gdd_result.get("titulo", "Jogo").replace(" ", "") if self.session.gdd_result else "Jogo"
        jogo_nome = remove_accents(jogo_nome_raw)
        
        jogo_nome = re.sub(r'[^a-zA-Z0-9_-]', "", jogo_nome)
        primeiro_nome = re.sub(r'[^a-zA-Z0-9_-]', "", primeiro_nome)
        
        ano = datetime.now().strftime("%y")
        default_filename = f"GDD_{primeiro_nome}_{jogo_nome}_{self.session.level}_{ano}.pdf"

        filepath, _ = QFileDialog.getSaveFileName(self.window, "Salvar GDD", default_filename, "Arquivos PDF (*.pdf)")
        if filepath:
            service = PDFService()
            try:
                service.generate_pdf(self.session.nome, self.session.gdd_result, self.session.level, filepath=filepath)
                QMessageBox.information(self.window, "Sucesso", "PDF salvo com sucesso!")
            except Exception as e:
                QMessageBox.critical(self.window, "Erro", str(e))

    def handle_restart(self):
        self.session.clear()
        self.window.navigate_to(1)
