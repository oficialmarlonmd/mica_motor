"""
setup.py - Configuration for Python packaging

For development installation:
    pip install -e .

For development with extras:
    pip install -e ".[dev]"
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read long description from README
this_directory = Path(__file__).parent
long_description = (this_directory / "docs" / "README.md").read_text(encoding="utf-8")

setup(
    name="mica-motor",
    version="0.2.0",
    description="MICA Motor - Texto Origin Analysis (HUMANO/IA/HÍBRIDO Classification)",
    long_description=long_description,
    long_description_content_type="text/markdown",
    author="MICA Research Team",
    license="MIT",
    package_dir={"": "src"},
    packages=find_packages(where="src"),
    python_requires=">=3.8",
    install_requires=[
        "Flask>=2.0.0",
        "python-dotenv>=0.19.0",
        "pandas>=1.3.0",
        "numpy>=1.21.0",
        "scikit-learn>=0.24.0",
        "PyPDF2>=2.0.0",
        "groq>=0.4.0",
        "requests>=2.25.0",
    ],
    extras_require={
        "dev": [
            "pytest>=6.0",
            "pytest-cov>=2.0",
            "black>=21.0",
            "flake8>=3.9",
            "isort>=5.0",
            "mypy>=0.900",
        ],
    },
    entry_points={
        "console_scripts": [
            "mica-web=scripts.app:main",
            "mica-analyze=scripts.run_full_analysis:main",
        ],
    },
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
    project_urls={
        "Documentation": "https://github.com/mica-project/mica-motor/docs",
        "Source": "https://github.com/mica-project/mica-motor",
        "Issues": "https://github.com/mica-project/mica-motor/issues",
    },
)
#!/usr/bin/env python3
"""
setup.py — Script de configuração inicial do MICA Classificador
Instala dependências e valida configuração
"""

import os
import sys
import subprocess
from pathlib import Path

def print_header(text):
    print("\n" + "=" * 60)
    print(f"  {text}")
    print("=" * 60)

def print_success(text):
    print(f"✓ {text}")

def print_error(text):
    print(f"✗ {text}")

def print_info(text):
    print(f"ℹ {text}")

def run_command(cmd, description):
    print(f"\n➜ {description}...")
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        if result.returncode != 0:
            print_error(f"Falha ao executar: {cmd}")
            print(result.stderr)
            return False
        print_success(description)
        return True
    except Exception as e:
        print_error(f"Erro: {e}")
        return False

def setup_env():
    """Configurar arquivo .env"""
    print_header("CONFIGURAÇÃO DE CHAVE API")
    
    env_file = Path('.env')
    example_file = Path('.env.example')
    
    if env_file.exists():
        print_info("Arquivo .env já existe")
        return
    
    if not example_file.exists():
        print_error("Arquivo .env.example não encontrado")
        return
    
    print("\n1. Obtenha sua chave API GRATUITA em: https://console.groq.com/keys")
    api_key = input("\n2. Cole sua chave GROQ_API_KEY: ").strip()
    
    if not api_key.startswith('gsk_'):
        print_error("Chave inválida! Deve começar com 'gsk_'")
        return False
    
    # Copiar .env.example e substituir
    with open(example_file, 'r') as f:
        content = f.read()
    
    content = content.replace('gsk_...', api_key)
    
    with open(env_file, 'w') as f:
        f.write(content)
    
    print_success("Arquivo .env criado com sucesso")
    return True

def check_python():
    """Verificar versão do Python"""
    print_header("VERIFICAÇÃO DO PYTHON")
    
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 9):
        print_error(f"Python 3.9+ requerido. Você tem: {version.major}.{version.minor}")
        return False
    
    print_success(f"Python {version.major}.{version.minor}.{version.micro}")
    return True

def create_venv():
    """Criar ambiente virtual"""
    print_header("AMBIENTE VIRTUAL")
    
    if Path('venv').exists():
        print_info("Ambiente virtual já existe")
        return True
    
    print("\nCriando ambiente virtual...")
    if not run_command(f'{sys.executable} -m venv venv', 'Ambiente virtual criado'):
        return False
    
    return True

def install_dependencies():
    """Instalar dependências"""
    print_header("INSTALAÇÃO DE DEPENDÊNCIAS")
    
    if Path('requirements.txt').exists():
        if not run_command(f'{sys.executable} -m pip install -r requirements.txt', 
                          'Dependências instaladas'):
            return False
    else:
        print_error("Arquivo requirements.txt não encontrado")
        return False
    
    return True

def verify_imports():
    """Verificar se módulos essenciais podem ser importados"""
    print_header("VERIFICAÇÃO DE MÓDULOS")
    
    modules = [
        ('flask', 'Flask'),
        ('anthropic', 'Anthropic'),
        ('pandas', 'Pandas'),
        ('numpy', 'NumPy'),
        ('pypdf', 'PyPDF'),
    ]
    
    for module_name, display_name in modules:
        try:
            __import__(module_name)
            print_success(f"{display_name} está disponível")
        except ImportError:
            print_error(f"{display_name} não está instalado")
            return False
    
    return True

def create_folders():
    """Criar pastas necessárias"""
    print_header("CRIAÇÃO DE PASTAS")
    
    folders = [
        'uploads',
        'results',
        'templates',
        'static'
    ]
    
    for folder in folders:
        Path(folder).mkdir(parents=True, exist_ok=True)
        print_success(f"Pasta '{folder}' verificada/criada")
    
    return True

def test_import_pipeline():
    """Testar se o pipeline existente pode ser importado"""
    print_header("VALIDAÇÃO DO PIPELINE")
    
    try:
        from pipeline.loader import DocumentLoader
        from pipeline.preprocessor import Preprocessor
        from pipeline.extractor import MetricsExtractor
        from utils.config import Config
        
        print_success("Pipeline existente carregado com sucesso")
        return True
    except ImportError as e:
        print_error(f"Erro ao carregar pipeline: {e}")
        print_info("Verifique se os arquivos em pipeline/ e utils/ existem")
        return False

def main():
    print("\n")
    print("╔" + "═" * 58 + "╗")
    print("║" + " " * 58 + "║")
    print("║" + "MICA CLASSIFICADOR — Setup Inicial".center(58) + "║")
    print("║" + " " * 58 + "║")
    print("╚" + "═" * 58 + "╝")
    
    steps = [
        ("Verificação de Python", check_python),
        ("Ambiente Virtual", create_venv),
        ("Instalação de Dependências", install_dependencies),
        ("Verificação de Módulos", verify_imports),
        ("Criação de Pastas", create_folders),
        ("Validação do Pipeline", test_import_pipeline),
        ("Configuração de API", setup_env),
    ]
    
    completed = 0
    for step_name, step_func in steps:
        try:
            if step_func():
                completed += 1
            else:
                print_error(f"Falha em: {step_name}")
        except Exception as e:
            print_error(f"Erro inesperado em {step_name}: {e}")
    
    # Resumo final
    print_header("RESUMO DO SETUP")
    print(f"\n✓ {completed}/{len(steps)} etapas completadas\n")
    
    if completed == len(steps):
        print_success("Setup completo! 🎉")
        print("\n➜ Para iniciar o servidor, execute:")
        print("   python app.py")
        print("\n➜ Acesse http://localhost:5000 no seu navegador")
        return 0
    else:
        print_error("Algumas etapas falharam. Corrija os erros acima.")
        return 1

if __name__ == '__main__':
    sys.exit(main())
