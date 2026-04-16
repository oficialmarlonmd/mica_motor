# Estrutura do Projeto MICA Motor

Este documento descreve a organização do projeto seguindo as boas práticas do Python.

## 📁 Estrutura de Diretórios

```
mica_motor/
│
├── src/mica_motor/                   # ⭐ Código-fonte principal (pacote)
│   ├── __init__.py                   # Package initialization
│   ├── analysis/                     # Análise estatística e padrões
│   │   ├── __init__.py
│   │   ├── phase2_statistical_analysis.py
│   │   └── lexical_pattern_model.py
│   ├── pipeline/                     # Pipeline de processamento
│   │   ├── __init__.py
│   │   ├── loader.py                 # Carregamento de documentos
│   │   ├── preprocessor.py           # Pré-processamento
│   │   ├── extractor.py              # Extração de métricas
│   │   ├── statistics.py             # Cálculos estatísticos
│   │   ├── sliding.py                # Janelas deslizantes
│   │   └── exporter.py               # Exportação de resultados
│   └── utils/                        # Utilitários
│       ├── __init__.py
│       ├── config.py                 # Configurações
│       └── logger.py                 # Sistema de logging
│
├── scripts/                          # 🚀 Scripts executáveis
│   ├── __init__.py
│   ├── app.py                        # Aplicação web Flask
│   ├── run_full_analysis.py          # Script de análise completa
│   ├── view_analysis_results.py      # Visualizador de resultados
│   └── initial_setup.py              # Setup inicial customizado
│
├── tests/                            # 🧪 Testes
│   ├── __init__.py
│   └── test_pdf_pipeline.py
│
├── docs/                             # 📚 Documentação
│   ├── README.md
│   ├── API.md
│   ├── QUICKSTART.md
│   ├── WEBAPP_README.md
│   └── IMPROVEMENT_ROADMAP.md
│
├── terraform/                        # ☁️ Infraestrutura como Código
│   ├── main.tf
│   ├── variables.tf
│   ├── outputs.tf
│   └── terraform.tfvars
│
├── static/                           # 🎨 Arquivos estáticos web
│   ├── style.css
│   └── script.js
│
├── templates/                        # 🎯 Templates HTML
│   └── index.html
│
├── uploads/                          # 📤 Diretório de uploads (gitignored)
├── results/                          # 📊 Resultados de análise (gitignored)
├── output_analysis/                  # 📈 Análises geradas
│   ├── lexical_pattern_analysis.csv
│   ├── statistical_results.json
│   └── metrics_all_corpora.csv
│
├── arxiv_quantum_computing_pdfs/     # 📄 Corpora de dados
│   ├── arxiv_pdfs_2019-2023/
│   ├── arxiv_pdfs_2024-2026/
│   └── corpus_c_50_docs/
│
├── venv/                             # 🐍 Virtual environment (gitignored)
├── __pycache__/                      # Cache Python (gitignored)
│
├── .env                              # 🔐 Variáveis de ambiente (gitignored)
├── .env.example                      # Template de .env
├── .gitignore                        # Git ignore rules
├── .pre-commit-config.yaml           # Pre-commit hooks
│
├── setup.py                          # 📦 Setup para pip install
├── pyproject.toml                    # 🔧 Configuração moderna (PEP 517/518)
├── requirements.txt                  # Dependências de produção
├── requirements-dev.txt              # Dependências de desenvolvimento
├── Makefile                          # Tasks úteis
├── run.sh                            # Script de inicialização (Linux/Mac)
├── run.bat                           # Script de inicialização (Windows)
│
└── README.md                         # Este arquivo

```

## 🎯 Convenções

### Pacote Principal
- O código-fonte está em `src/mica_motor/`
- Permite instalação via `pip install -e .`
- Namespace único e claro: `mica_motor`

### Scripts Executáveis
- Localizados em `scripts/`
- Podem ser executados como módulos: `python -m scripts.app`
- Ou via console scripts após instalação: `mica-web`, `mica-analyze`

### Testes
- Localizados em `tests/`
- Executáveis com `pytest`
- Importam do pacote instalado, não do código-fonte local

### Dados
- `arxiv_quantum_computing_pdfs/`: Corpora
- `uploads/`: Uploads de usuários (não rastreado)
- `results/`: Resultados de análise (não rastreado)
- `output_analysis/`: Análises geradas

## 🚀 Como Usar

### Instalação para Desenvolvimento
```bash
# Clonar repositório
git clone <repository-url>
cd mica_motor

# Criar ambiente virtual
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# ou
venv\Scripts\activate  # Windows

# Instalar em modo desenvolvimento com extras
pip install -e ".[dev]"

# Executar aplicação web
python -m scripts.app
# ou
mica-web

# Executar análise completa
python -m scripts.run_full_analysis
# ou
mica-analyze
```

### Testes
```bash
pytest tests/
pytest tests/ --cov=src/mica_motor
```

### Linting e Formatação
```bash
# Formatação
black src/ scripts/ tests/

# Import sorting
isort src/ scripts/ tests/

# Linting
flake8 src/ scripts/ tests/

# Type checking
mypy src/
```

## 📚 Imports

### ✅ Correto (novo sistema)
```python
# No arquivo scripts/app.py
from mica_motor.pipeline.loader import DocumentLoader
from mica_motor.utils.logger import get_logger
from mica_motor.analysis.phase2_statistical_analysis import Phase2Analysis
```

### ❌ Antigo (não funciona mais)
```python
# Estes imports não funcionam mais
from pipeline.loader import DocumentLoader
from utils.logger import get_logger
from analysis.phase2_statistical_analysis import Phase2Analysis
```

## 🔄 Migrando Código Existente

Se você tem código que importava do antigo sistema:

```python
# Antigo
from pipeline.loader import DocumentLoader
from utils.config import Config
sys.path.insert(0, str(Path(__file__).parent))

# Novo
from mica_motor.pipeline.loader import DocumentLoader
from mica_motor.utils.config import Config
# sys.path.insert já é tratado se instalar com pip install -e .
```

## 📦 Dependências

### Produção (`requirements.txt`)
- Flask, pandas, numpy, scikit-learn
- PyPDF2, groq, python-dotenv

### Desenvolvimento (`requirements-dev.txt`)
- pytest, black, flake8, isort, mypy

Instale ambas com: `pip install -r requirements-dev.txt`

## 🛠️ Makefile

```bash
make install      # Instalar dependências
make dev          # Instalar com extras dev
make web          # Executar app web
make test         # Rodar testes
make lint         # Lint + format check
make format       # Format código
```

## 🔐 Variáveis de Ambiente

Copie `.env.example` para `.env` e configure:
```env
GROQ_API_KEY=gsk_...
FLASK_ENV=development
LOG_LEVEL=INFO
```

## 📖 Referências

- [PEP 517 - Build Backend](https://www.python.org/dev/peps/pep-0517/)
- [PEP 518 - pyproject.toml](https://www.python.org/dev/peps/pep-0518/)
- [Setuptools Documentation](https://setuptools.readthedocs.io/)
