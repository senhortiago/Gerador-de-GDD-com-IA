import os
import sys
from pathlib import Path

def test_ambiente_imports():
    """Testa se as bibliotecas principais estão instaladas e podem ser importadas."""
    try:
        import PySide6
        import google.generativeai
        import dotenv
        import requests
        import pytest
        import pytestqt
        
        assert True
    except ImportError as e:
        pytest.fail(f"Falha ao importar dependência: {e}")

def test_arquitetura_pastas():
    """Testa se a estrutura de diretórios foi criada."""
    base_dir = Path(__file__).parent.parent
    
    assert (base_dir / 'src' / 'ui').exists(), "Pasta src/ui não encontrada"
    assert (base_dir / 'src' / 'services').exists(), "Pasta src/services não encontrada"
    assert (base_dir / 'src' / 'controllers').exists(), "Pasta src/controllers não encontrada"
    assert (base_dir / 'tests').exists(), "Pasta tests não encontrada"

def test_env_file_exists():
    """Testa se o arquivo .env existe."""
    base_dir = Path(__file__).parent.parent
    env_path = base_dir / '.env'
    
    assert env_path.exists(), "Arquivo .env não encontrado"
