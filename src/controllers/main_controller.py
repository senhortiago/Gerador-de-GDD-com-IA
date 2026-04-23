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
        
        # Connect Signals
        self._connect_signals()
        
    def _connect_signals(self):
        # Form validation
        self.window.form_panel.input_nome.textChanged.connect(self.validate_form)
        self.window.form_panel.input_idade.textChanged.connect(self.validate_form)
        self.window.form_panel.input_tempo.textChanged.connect(self.validate_form)
        self.window.game_selector.list_games.itemSelectionChanged.connect(self.validate_form)
        
        # Action Buttons
        self.window.form_panel.btn_generate.clicked.connect(self.handle_generate_click)
        self.window.game_selector.btn_search.clicked.connect(self.handle_igdb_search)
        self.window.game_selector.input_search.returnPressed.connect(self.handle_igdb_search)
        
        # Result panel buttons
        self.window.result_panel.btn_save.clicked.connect(self.handle_save_pdf)
        self.window.result_panel.btn_restart.clicked.connect(self.handle_restart)

    def validate_form(self):
        """Rule: Only enable 'Generate' if all required fields are filled."""
        nome = self.window.form_panel.input_nome.text().strip()
        idade = self.window.form_panel.input_idade.text().strip()
        tempo = self.window.form_panel.input_tempo.text().strip()
        jogos = self.window.game_selector.list_games.selectedItems()
        
        is_valid = bool(nome and idade and tempo and jogos)
        self.window.form_panel.btn_generate.setEnabled(is_valid)

    def handle_igdb_search(self):
        query = self.window.game_selector.input_search.text().strip()
        if not query:
            return
            
        self.window.game_selector.btn_search.setEnabled(False)
        self.igdb_worker = IGDBWorker(query)
        self.igdb_worker.finished.connect(self.on_igdb_success)
        self.igdb_worker.error.connect(self.on_igdb_error)
        self.igdb_worker.start()

    def on_igdb_success(self, results):
        self.window.game_selector.list_games.clear()
        for r in results:
            self.window.game_selector.list_games.addItem(r['name'])
        self.window.game_selector.btn_search.setEnabled(True)

    def on_igdb_error(self, err):
        QMessageBox.warning(self.window, "Erro", f"Falha ao buscar IGDB: {err}")
        self.window.game_selector.btn_search.setEnabled(True)

    def handle_generate_click(self):
        # Update session with current form values
        self.session.nome = self.window.form_panel.input_nome.text().strip()
        idade_str = self.window.form_panel.input_idade.text().strip()
        self.session.idade = int(idade_str) if idade_str.isdigit() else 0
        self.session.tempo = self.window.form_panel.input_tempo.text().strip()
        self.session.level = self.window.form_panel.combo_level.currentText()
        self.session.plataforma = self.window.form_panel.combo_plataforma.currentText()
        self.session.engine = self.window.form_panel.combo_engine.currentText()
        
        selected = self.window.game_selector.list_games.selectedItems()
        self.session.jogos_selecionados = [i.text() for i in selected]
        
        # Start generation
        self.window.show_loading(True)
        self.run_gemini()

    def run_gemini(self):
        self.gemini_worker = GeminiWorker(
            self.session.nome, 
            self.session.idade, 
            self.session.plataforma, 
            self.session.jogos_selecionados
        )
        self.gemini_worker.finished.connect(self.on_gemini_success)
        self.gemini_worker.error.connect(self.on_gemini_error)
        self.gemini_worker.start()

    def on_gemini_success(self, result):
        self.session.gdd_result = result
        self.window.show_loading(False)
        self.window.show_result()
        
        titulo = result.get('titulo', 'Jogo Sem Título')
        self.window.result_panel.resultado_text.setText(
            f"<b>GDD Gerado com Sucesso!</b><br><br>"
            f"Projeto: {titulo}<br>"
            f"O documento está pronto para ser salvo em PDF."
        )

    def on_gemini_error(self, err):
        self.window.show_loading(False)
        QMessageBox.critical(self.window, "Erro", f"Falha na IA: {err}")

    def handle_save_pdf(self):
        import unicodedata
        import re
        from datetime import datetime
        
        def remove_accents(input_str):
            nfkd_form = unicodedata.normalize('NFKD', input_str)
            return u"".join([c for c in nfkd_form if not unicodedata.combining(c)])

        aluno_nome = self.session.nome
        primeiro_nome = aluno_nome.split(" ")[0] if aluno_nome else "Autor"
        primeiro_nome = remove_accents(primeiro_nome)
        
        jogo_nome_raw = self.session.gdd_result.get("titulo", "Jogo").replace(" ", "") if self.session.gdd_result else "Jogo"
        jogo_nome = remove_accents(jogo_nome_raw)
        
        jogo_nome = re.sub(r'[^a-zA-Z0-9_-]', "", jogo_nome)
        primeiro_nome = re.sub(r'[^a-zA-Z0-9_-]', "", primeiro_nome)
        
        ano = datetime.now().strftime("%y")
        # Extract Level number from "Level X (Description)"
        level_match = re.search(r'Level (\d)', self.session.level)
        level_str = level_match.group(1) if level_match else "X"
        
        default_filename = f"GDD_{primeiro_nome}_{jogo_nome}_Level{level_str}_{ano}.pdf"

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
        self.window.show_selector()
        self.window.form_panel.input_nome.clear()
        self.window.form_panel.input_idade.clear()
        self.window.form_panel.input_tempo.clear()
        self.window.game_selector.list_games.clear()
        self.window.game_selector.input_search.clear()
        self.validate_form()
