# MICA Motor - Análise de Origem de Textos

<p align="center">
  <strong>Sistema Inteligente para Classificação de Origem de Textos: HUMANO | IA | HÍBRIDO</strong>
</p>

> 🎯 **Objetivo**: Identificar a origem de textos usando análise linguística forense e modelos de padrões lexicais, com suporte a Groq API para análise enriquecida.

## ⚡ Quick Start

```bash
# 1. Clonar e entrar no projeto
git clone <repo-url>
cd mica_motor

# 2. Criar ambiente virtual
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# ou
venv\Scripts\activate  # Windows

# 3. Instalar em modo desenvolvimento
pip install -e ".[dev]"

# 4. Executar aplicação web
python -m scripts.app
# Acesse: http://localhost:5000
```

## 📋 Requisitos

- **Python**: 3.8+
- **pip**: 22.0+
- **Git**: Para versionamento

## 🛠️ Instalação Completa

### 1️⃣ Setup Inicial

```bash
# Criar estrutura de diretórios
make venv          # Ambiente virtual
make install-dev   # Dependências (dev + prod)

# Ou instalar manualmente
python3 -m venv venv
source venv/bin/activate
pip install -e ".[dev]"
```

### 2️⃣ Configurar API (Opcional)

```bash
# Copiar template de variáveis de ambiente
cp .env.example .env

# Editar .env e adicionar sua chave Groq
# Obtenha gratuitamente em: https://console.groq.com/keys
GROQ_API_KEY=gsk_...
```

## 🚀 Usando o Projeto

### 🌐 Aplicação Web

```bash
# Opção 1: Via make
make web

# Opção 2: Via módulo Python
python -m scripts.app

# Opção 3: Via console script (após pip install -e .)
mica-web
```

Acesse: **http://localhost:5000**

### 📊 Análise em Lote

```bash
# Opção 1: Via make
make analyze

# Opção 2: Via módulo Python
python -m scripts.run_full_analysis

# Opção 3: Via console script
mica-analyze
```

### 🧪 Testes

```bash
# Executar todos os testes
make test

# Com cobertura
make test-cov

# Ver relatório HTML
open htmlcov/index.html
```

## 🔧 Desenvolvimento

### Código de Exemplo

```python
# Importar do pacote instalado
from mica_motor.pipeline.loader import DocumentLoader
from mica_motor.pipeline.preprocessor import TextPreprocessor
from mica_motor.pipeline.extractor import MetricsExtractor
from mica_motor.utils.logger import get_logger

log = get_logger("MyApp")

# Sua lógica aqui
doc = DocumentLoader().load("documento.pdf")
preprocessor = TextPreprocessor()
extractor = MetricsExtractor()
```

### Linting & Formatação

```bash
# Formatação automática
make format

# Verificação de código
make lint

# Tudo
make format lint
```

### Limpeza

```bash
# Remover cache, __pycache__, etc
make clean
```

## 📁 Estrutura do Projeto

```
mica_motor/
├── src/mica_motor/              # 📦 Código-fonte principal
│   ├── analysis/                # Análise estatística
│   ├── pipeline/                # Pipeline de processamento
│   └── utils/                   # Configuração e logging
│
├── scripts/                     # 🚀 Scripts executáveis
│   ├── app.py                   # Aplicação web Flask
│   ├── run_full_analysis.py     # Análise completa
│   └── initial_setup.py         # Setup customizado
│
├── tests/                       # 🧪 Suite de testes
├── docs/                        # 📚 Documentação
├── static/                      # 🎨 CSS, JS
├── templates/                   # 🎯 HTML
│
├── setup.py                     # 📦 Configuração pip
├── pyproject.toml               # 🔧 Config moderna
├── Makefile                     # 📋 Tasks
└── requirements*.txt            # 📚 Dependências
```

Para documentação completa, veja [docs/PROJECT_STRUCTURE.md](docs/PROJECT_STRUCTURE.md).

## 📚 Documentação

- [PROJECT_STRUCTURE.md](docs/PROJECT_STRUCTURE.md) - Estrutura e padrões
- [API.md](docs/API.md) - Documentação da API
- [QUICKSTART.md](docs/QUICKSTART.md) - Guia rápido
- [IMPROVEMENT_ROADMAP.md](docs/IMPROVEMENT_ROADMAP.md) - Roadmap de features

## 🐍 Python Best Practices

Este projeto segue as boas práticas do Python:

✅ **PEP 517/518**: Configuração moderna com `pyproject.toml`
✅ **PEP 420**: Namespace packages em `src/`
✅ **Packaging**: Instalação via `pip install -e .`
✅ **Type Hints**: Suporte a `mypy`
✅ **Testing**: `pytest` com cobertura
✅ **Formatting**: `black` + `isort`
✅ **Linting**: `flake8` + `mypy`

### Exemplo de Imports Corretos

```python
# ✅ CORRETO
from mica_motor.pipeline.loader import DocumentLoader
from mica_motor.utils.config import Config
from mica_motor.analysis.phase2_statistical_analysis import Phase2Analysis

# ❌ ANTIGO (não funciona mais)
from pipeline.loader import DocumentLoader
from utils.config import Config
```

## 🤝 Contribuindo

```bash
# 1. Criar branch
git checkout -b feature/sua-feature

# 2. Fazer mudanças
git add .
git commit -m "Descrição clara da mudança"

# 3. Executar testes e linting
make test lint

# 4. Push e criar PR
git push origin feature/sua-feature
```

## 📞 Suporte

Para problemas ou dúvidas:

1. Verifique [docs/QUICKSTART.md](docs/QUICKSTART.md)
2. Consulte [docs/PROJECT_STRUCTURE.md](docs/PROJECT_STRUCTURE.md)
3. Abra uma issue no GitHub

## 📄 Licença

MIT License - veja [LICENSE](LICENSE) para detalhes.

## 🙏 Agradecimentos

- **Groq API** - Análise de texto com IA
- **Python Community** - Excelentes ferramentas
- **MICA Team** - Pesquisa e desenvolvimento

---

**Status**: Alpha v0.2.0 | **Última atualização**: Abril 2026
