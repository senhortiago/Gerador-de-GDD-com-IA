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
                p {{ line-height: 1.5; }}
                ul {{ margin-bottom: 15px; }}
            </style>
        </head>
        <body>
            <h1>Game Design Document (GDD)</h1>
            <h2>Informações do Projeto</h2>
            <p><strong>Autor:</strong> {aluno_nome}</p>
            <p><strong>Título do Jogo:</strong> {titulo}</p>
            <p><strong>Estilo Sugerido:</strong> {estilo_sugerido}</p>
            <p><strong>Plataforma:</strong> {justificativa_plataforma}</p>
            
            <h2>História</h2>
            <p>{historia}</p>
            
            <h2>Mecânicas Principais</h2>
            <ul>
                {mecanicas_html}
            </ul>
            
            <h2>Condições</h2>
            <p><strong>Vitória:</strong> {vitoria}</p>
            <p><strong>Derrota:</strong> {derrota}</p>
        </body>
        </html>
        """

    def generate_pdf(self, aluno_nome: str, json_data: dict, level: str, output_dir: str = None, filepath: str = None) -> str:
        """
        Gera o GDD em formato PDF e salva no arquivo/diretório especificado.
        Retorna o caminho completo do arquivo gerado.
        """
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

        html_content = self.template.format(
            aluno_nome=aluno_nome,
            titulo=json_data.get("titulo", ""),
            estilo_sugerido=json_data.get("estilo_sugerido", ""),
            justificativa_plataforma=json_data.get("justificativa_plataforma", ""),
            historia=json_data.get("historia", ""),
            mecanicas_html=mecanicas_html,
            vitoria=json_data.get("vitoria", ""),
            derrota=json_data.get("derrota", "")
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
