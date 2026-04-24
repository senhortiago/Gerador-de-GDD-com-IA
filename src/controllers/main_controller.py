from PySide6.QtWidgets import QMessageBox, QFileDialog
from src.controllers.workers import IGDBWorker, GeminiWorker, IGDBPopularWorker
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
        self.dimensao = ""
        self.tempo = ""
        self.trabalho_equipe = ""
        self.qtd_pessoas = "1"
        self.gdd_result = None

    def clear(self):
        self.__init__()

class MainController:
    def __init__(self, main_window: MainWindow):
        self.window = main_window
        self.session = Session()
        self.igdb_worker = None
        self.popular_worker = None
        self.gemini_worker = None
        self._running_workers = set()
        
        # Connect Signals
        self._connect_signals()
        
        # Initial Load: Popular Games
        self.load_popular_games()

    def _safe_start_worker(self, worker, success_callback, error_callback=None):
        """Starts a worker and ensures it's not GC'd until finished."""
        self._running_workers.add(worker)
        worker.finished.connect(success_callback)
        if error_callback:
            worker.error.connect(error_callback)
        
        # Cleanup when finished
        worker.finished.connect(lambda *args: self._cleanup_worker(worker))
        if error_callback:
            worker.error.connect(lambda *args: self._cleanup_worker(worker))
            
        worker.start()

    def _cleanup_worker(self, worker):
        """Removes worker from running set and schedules deletion."""
        if worker in self._running_workers:
            self._running_workers.remove(worker)
        worker.deleteLater()
        
    def _connect_signals(self):
        # Form validation
        self.window.form_panel.input_nome.textChanged.connect(self.validate_form)
        self.window.form_panel.input_idade.textChanged.connect(self.validate_form)
        self.window.form_panel.input_tempo.textChanged.connect(self.validate_form)
        self.window.form_panel.input_qtd.textChanged.connect(self.validate_form)
        self.window.form_panel.combo_trabalho.currentTextChanged.connect(self.validate_form)
        self.window.game_selector.selectionChanged.connect(self.validate_form)
        
        # Action Buttons
        self.window.form_panel.btn_generate.clicked.connect(self.handle_generate_click)
        self.window.game_selector.btn_search.clicked.connect(self.handle_igdb_search)
        self.window.game_selector.input_search.returnPressed.connect(self.handle_igdb_search)
        self.window.game_selector.input_search.textChanged.connect(self.handle_autocomplete_trigger)
        
        # Result panel buttons
        self.window.result_panel.btn_save.clicked.connect(self.handle_save_pdf)
        self.window.result_panel.btn_restart.clicked.connect(self.handle_restart)

    def validate_form(self):
        """Rule: Only enable 'Generate' if all required fields are filled."""
        nome = self.window.form_panel.input_nome.text().strip()
        idade = self.window.form_panel.input_idade.text().strip()
        tempo = self.window.form_panel.input_tempo.text().strip()
        trabalho = self.window.form_panel.combo_trabalho.currentText()
        qtd = self.window.form_panel.input_qtd.text().strip()
        jogos = self.window.game_selector.selected_games_data
        
        is_valid = bool(nome and idade and tempo and jogos)
        if trabalho == "Em Grupo" and not qtd:
            is_valid = False
            
        self.window.form_panel.btn_generate.setEnabled(is_valid)

    def load_popular_games(self):
        worker = IGDBPopularWorker(limit=10)
        self._safe_start_worker(worker, self.on_popular_success)

    def on_popular_success(self, results):
        self.window.game_selector.clear_results()
        self.window.game_selector.results_label.setText("Sugestões para você")
        names = []
        for r in results:
            self.window.game_selector.add_result_card(r)
            names.append(r['name'])
        self.window.game_selector.update_autocomplete(names)
        self.window.game_selector.start_carousel()

    def handle_igdb_search(self):
        query = self.window.game_selector.input_search.text().strip()
        if not query:
            self.load_popular_games()
            return
            
        self.window.game_selector.btn_search.setEnabled(False)
        worker = IGDBWorker(query)
        self._safe_start_worker(worker, self.on_igdb_success, self.on_igdb_error)

    def on_igdb_success(self, results):
        self.window.game_selector.clear_results()
        self.window.game_selector.results_label.setText(f"Resultados para: {self.window.game_selector.input_search.text()}")
        names = []
        for r in results:
            self.window.game_selector.add_result_card(r)
            names.append(r['name'])
        # Optionally update autocomplete with search results too
        self.window.game_selector.btn_search.setEnabled(True)
        self.window.game_selector.stop_carousel()
        self.window.game_selector.reset_carousel()

    def handle_autocomplete_trigger(self, text):
        # We could trigger a search for autocomplete here, but for now we'll use what we have
        pass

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
        self.session.dimensao = self.window.form_panel.combo_dimensao.currentText()
        self.session.trabalho_equipe = self.window.form_panel.combo_trabalho.currentText()
        
        if self.session.trabalho_equipe == "Em Grupo":
            self.session.qtd_pessoas = self.window.form_panel.input_qtd.text().strip()
        else:
            self.session.qtd_pessoas = "1"
        
        selected = self.window.game_selector.selected_games_data
        self.session.jogos_selecionados = [g['name'] for g in selected]
        
        # Start generation
        self.window.show_loading(True)
        self.run_gemini()

    def run_gemini(self):
        session_data = {
            "nome": self.session.nome,
            "idade": self.session.idade,
            "level": self.session.level,
            "plataforma": self.session.plataforma,
            "engine": self.session.engine,
            "dimensao": self.session.dimensao,
            "tempo": self.session.tempo,
            "trabalho_equipe": self.session.trabalho_equipe,
            "qtd_pessoas": self.session.qtd_pessoas,
            "jogos_selecionados": self.session.jogos_selecionados
        }
        worker = GeminiWorker(session_data)
        self._safe_start_worker(worker, self.on_gemini_success, self.on_gemini_error)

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
                session_data = {
                    "nome": self.session.nome,
                    "idade": self.session.idade,
                    "level": self.session.level,
                    "plataforma": self.session.plataforma,
                    "engine": self.session.engine,
                    "dimensao": self.session.dimensao,
                    "tempo": self.session.tempo,
                    "trabalho_equipe": self.session.trabalho_equipe,
                    "qtd_pessoas": self.session.qtd_pessoas,
                    "jogos_selecionados": self.session.jogos_selecionados
                }
                service.generate_pdf(session_data, self.session.gdd_result, filepath=filepath)
                QMessageBox.information(self.window, "Sucesso", "PDF salvo com sucesso!")
            except Exception as e:
                QMessageBox.critical(self.window, "Erro", str(e))

    def handle_restart(self):
        self.session.clear()
        self.window.show_selector()
        self.window.form_panel.input_nome.clear()
        self.window.form_panel.input_idade.clear()
        self.window.form_panel.input_tempo.clear()
        self.window.form_panel.input_qtd.clear()
        self.window.form_panel.combo_trabalho.setCurrentIndex(0)
        self.window.game_selector.selected_games_data = []
        self.window.game_selector.update_selected_ui()
        self.window.game_selector.clear_results()
        self.window.game_selector.input_search.clear()
        self.load_popular_games()
        self.validate_form()
