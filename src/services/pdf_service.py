import os
import logging
from datetime import datetime
from xhtml2pdf import pisa

logger = logging.getLogger(__name__)

class PDFService:
    def __init__(self):
        self.template = """
        <html>
        <head>
            <meta charset="UTF-8">
            <style>
                @page {{ size: A4; margin: 2cm; }}
                body {{ font-family: Helvetica, Arial, sans-serif; color: #333; }}
                h1 {{ color: #E63946; text-align: center; }}
                h2 {{ color: #1A0B0C; border-bottom: 1px solid #E63946; padding-bottom: 5px; }}
                h3 {{ color: #E63946; margin-top: 15px; margin-bottom: 5px; }}
                p {{ line-height: 1.5; }}
                ul {{ margin-bottom: 15px; }}
            </style>
        </head>
        <body>
            <h1>{titulo} Game Design Document (GDD)</h1>
            
            <h2>Informações do Aluno</h2>
            <p><strong>Autor(es):</strong> {aluno_nome}</p>
            <p><strong>Idade:</strong> {idade} anos</p>
            <p><strong>Level do Aluno:</strong> {level}</p>
            
            <h2>Informação do Projeto</h2>
            <p><strong>Motor Gráfico (Engine):</strong> {engine}</p>
            <p><strong>Dimensão (2D/3D):</strong> {dimensao}</p>
            <p><strong>Nome do Jogo:</strong> {titulo}</p>
            <p><strong>Estilo Sugerido:</strong> {estilo_sugerido}</p>
            <p><strong>Plataforma(s):</strong> {justificativa_plataforma}</p>
            <p><strong>Jogos para referência:</strong> {jogos_ref}</p>
            
            <h2>História</h2>
            <p>{historia}</p>
            
            <h2>Mecânicas Principais</h2>
            <ul>
                {mecanicas_html}
            </ul>
            
            <h2>Condições</h2>
            <p><strong>Vitória:</strong> {vitoria}</p>
            <p><strong>Derrota:</strong> {derrota}</p>
            
            <h2>Cronograma Sugerido</h2>
            {cronograma_html}
        </body>
        </html>
        """

    def generate_pdf(self, session_data: dict, json_data: dict, output_dir: str = None, filepath: str = None) -> str:
        """
        Gera o GDD em formato PDF e salva no arquivo/diretório especificado.
        Retorna o caminho completo do arquivo gerado.
        """
        aluno_nome = session_data.get("nome", "Aluno")
        level = session_data.get("level", "LevelX")
        if not filepath:
            import unicodedata
            import re

            def remove_accents(input_str):
                nfkd_form = unicodedata.normalize('NFKD', input_str)
                return u"".join([c for c in nfkd_form if not unicodedata.combining(c)])

            primeiro_nome = aluno_nome.split(" ")[0] if aluno_nome else "Aluno"
            primeiro_nome = remove_accents(primeiro_nome)
            
            jogo_nome_raw = json_data.get("titulo", "Jogo").replace(" ", "")
            jogo_nome = remove_accents(jogo_nome_raw)
            
            # Limpar caracteres inválidos para arquivos no Windows
            jogo_nome = re.sub(r'[^a-zA-Z0-9_-]', "", jogo_nome)
            primeiro_nome = re.sub(r'[^a-zA-Z0-9_-]', "", primeiro_nome)
            
            ano = datetime.now().strftime("%y")
            
            filename = f"GDD_{primeiro_nome}_{jogo_nome}_{level}_{ano}.pdf"
            filepath = os.path.join(output_dir, filename)

        mecanicas = json_data.get("mecanicas", [])
        mecanicas_html = "".join([f"<li>{m}</li>" for m in mecanicas]) if mecanicas else "<li>Nenhuma mecânica especificada.</li>"

        cronograma_data = json_data.get("cronograma", [])
        if isinstance(cronograma_data, list):
            cronograma_html = ""
            for item in cronograma_data:
                if isinstance(item, dict):
                    semana = item.get("semana", "")
                    tarefas = item.get("tarefas", [])
                    if semana:
                        cronograma_html += f"<h3>{semana}</h3>\n"
                    if tarefas:
                        cronograma_html += "<ul>\n"
                        for t in tarefas:
                            cronograma_html += f"<li>{t}</li>\n"
                        cronograma_html += "</ul>\n"
                elif isinstance(item, str):
                    cronograma_html += f"<p>{item}</p>\n"
            if not cronograma_html:
                cronograma_html = "<p>Nenhum cronograma sugerido.</p>\n"
        else:
            cronograma_html = f"<p>{cronograma_data}</p>\n"

        html_content = self.template.format(
            titulo=json_data.get("titulo", "Sem Título"),
            aluno_nome=aluno_nome,
            idade=session_data.get("idade", "?"),
            level=level,
            engine=session_data.get("engine", ""),
            dimensao=session_data.get("dimensao", ""),
            estilo_sugerido=json_data.get("estilo_sugerido", ""),
            justificativa_plataforma=json_data.get("justificativa_plataforma", ""),
            jogos_ref=", ".join(session_data.get("jogos_selecionados", [])),
            historia=json_data.get("historia", ""),
            mecanicas_html=mecanicas_html,
            vitoria=json_data.get("vitoria", ""),
            derrota=json_data.get("derrota", ""),
            cronograma_html=cronograma_html
        )

        try:
            with open(filepath, "w+b") as result_file:
                pisa_status = pisa.CreatePDF(
                    html_content.encode('utf-8'), dest=result_file, encoding='utf-8'
                )
            
            if pisa_status.err:
                logger.error("Erro interno ao renderizar PDF.")
                raise Exception("Erro ao gerar PDF.")
                
            return filepath

        except PermissionError as e:
            logger.error(f"Erro de permissão ao tentar salvar o PDF no diretório: {output_dir}")
            raise Exception("Permissão negada para salvar no diretório selecionado.") from e
        except Exception as e:
            logger.error(f"Erro ao salvar PDF: {e}")
            raise
