from PySide6.QtCore import QThread, Signal
from src.services.igdb_service import IGDBService
from src.services.gemini_service import GeminiService

class IGDBWorker(QThread):
    finished = Signal(list)
    error = Signal(str)

    def __init__(self, query):
        super().__init__()
        self.query = query

    def run(self):
        try:
            service = IGDBService()
            results = service.search_games(self.query)
            self.finished.emit(results)
        except Exception as e:
            self.error.emit(str(e))

class IGDBPopularWorker(QThread):
    finished = Signal(list)
    error = Signal(str)

    def __init__(self, limit=10):
        super().__init__()
        self.limit = limit

    def run(self):
        try:
            service = IGDBService()
            results = service.get_popular_games(self.limit)
            self.finished.emit(results)
        except Exception as e:
            self.error.emit(str(e))

class GeminiWorker(QThread):
    finished = Signal(dict)
    error = Signal(str)

    def __init__(self, nome, idade, plataforma, jogos):
        super().__init__()
        self.nome = nome
        self.idade = idade
        self.plataforma = plataforma
        self.jogos = jogos

    def run(self):
        try:
            service = GeminiService()
            result = service.generate_gdd(self.nome, self.idade, self.plataforma, self.jogos)
            self.finished.emit(result)
        except Exception as e:
            self.error.emit(str(e))
