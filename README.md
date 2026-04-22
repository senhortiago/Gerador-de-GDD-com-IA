# Gerador de GDD (Game Design Document) 🎮🤖

Um aplicativo desktop moderno e intuitivo desenvolvido para auxiliar estudantes e desenvolvedores de jogos na criação de **Game Design Documents (GDD)** de alta qualidade. Utilizando inteligência artificial (Google Gemini) e a base de dados da IGDB, o app gera diagnósticos e estruturas completas baseadas em referências reais.

---

## ✨ Características

- **Estética Glassmorphism**: Interface visual premium com efeito de vidro translúcido e tema *Dark Neon Red*.
- **Integração IGDB**: Busque referências reais de jogos para basear seu projeto.
- **Inteligência Artificial (Gemini)**: Geração automática de mecânicas, história, fluxo de jogo e diagnóstico técnico.
- **Exportação para PDF**: Salve seu GDD formatado e pronto para apresentação.
- **Arquitetura Modular**: Código organizado em camadas (Services, UI, Controllers) seguindo boas práticas de desenvolvimento.

---

## 🚀 Tecnologias Utilizadas

- **[Python 3.12+](https://www.python.org/)**
- **[PySide6](https://doc.qt.io/qtforpython-6/)**: Framework para a interface gráfica (Qt).
- **[Google Gemini API](https://ai.google.dev/)**: IA para geração de conteúdo.
- **[IGDB API](https://api-docs.igdb.com/)**: Referências de jogos (via Twitch Developer).
- **[xhtml2pdf](https://github.com/xhtml2pdf/xhtml2pdf)**: Geração de documentos PDF.
- **[Pytest](https://docs.pytest.org/)**: Suíte de testes unitários e E2E.

---

## 🛠️ Instalação e Configuração

### 1. Clonar o Repositório
```powershell
git clone <url-do-repositorio>
cd gerador_gdd/backend
```

### 2. Configurar Ambiente Virtual
```powershell
python -m venv venv
.\venv\Scripts\activate
```

### 3. Instalar Dependências
```powershell
pip install -r requirements.txt
```

### 4. Configurar Variáveis de Ambiente
Crie um arquivo `.env` na raiz da pasta `backend` (ou edite o existente) com suas chaves:

```env
TWITCH_CLIENT_ID=sua_client_id_aqui
TWITCH_ACCESS_TOKEN=seu_access_token_aqui
GEMINI_API_KEY=sua_chave_gemini_aqui
```

---

## 🎮 Como Rodar o Aplicativo

Para iniciar a aplicação, execute o comando:
```powershell
.\venv\Scripts\python main.py
```

---

## 🧪 Executando Testes

O projeto conta com uma cobertura completa de testes em todas as fases:

```powershell
# Executar todos os testes
.\venv\Scripts\python -m pytest

# Executar testes específicos (ex: Fase 6 E2E)
.\venv\Scripts\python -m pytest tests/test_fase6_e2e.py
```

---

## 📂 Estrutura do Projeto

```text
backend/
├── src/
│   ├── controllers/    # Lógica de fluxo e workers assíncronos
│   ├── services/       # Integrações com APIs (IGDB, Gemini) e PDF
│   └── ui/             # Definições de telas, estilos (QSS) e componentes
├── tests/              # Testes unitários e de integração por fase
├── main.py             # Ponto de entrada do aplicativo
├── requirements.txt    # Dependências do sistema
└── .env                # Configurações sensíveis (ignorado pelo git)
```

---

## 📄 Licença

Este projeto foi desenvolvido para fins educacionais.

---
*Desenvolvido com ❤️ e Inteligência Artificial.*
