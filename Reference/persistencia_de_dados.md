# Persistência de Dados e Ambiente

## Estrutura do Ambiente
- **Venv (Virtual Environment)**: O projeto utilizará o módulo `venv` padrão do Python para isolamento local de dependências (como `PySide6`, `requests`, `google-generativeai`).

## Armazenamento Temporário (Sessão)
- Durante a execução, os dados do aluno (nome, idade, jogos selecionados na API da IGDB e respostas) serão mantidos em memória.
- Como o objetivo é gerar o documento em tempo real, não usaremos banco de dados pesado. Se necessário, usaremos um pequeno arquivo `.json` local para cache (ex: salvar as credenciais ou preferências de uso).

## Exportação (GDD em PDF)
- **Gerador de PDF**: Utilizaremos uma biblioteca de PDF em Python (como `pdfkit` convertendo templates HTML bonitos ou `ReportLab`) para aplicar o branding e a estética até mesmo dentro do documento gerado.
- **Destino do Arquivo**: O usuário abrirá uma janela de diálogo (`QFileDialog.getExistingDirectory` do PySide6) para selecionar a pasta de destino dentro do próprio projeto de jogos dele no PC.
- A saída terá o formato: `GDD_[Primeiro_Nome_do_Aluno]_[Nome_do_Jogo_Gerado]_[Level]_[yy].pdf`.
