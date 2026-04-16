# ═════════════════════════════════════════════════════════════════════
# MICA Motor — Makefile
# Facilita tarefas comuns seguindo boas práticas Python
# Uso: make <target>
# ═════════════════════════════════════════════════════════════════════

.PHONY: help install install-dev dev web analyze test lint format clean venv

PYTHON := python3
PIP := pip3
PROJECT := mica_motor
SRC := src
SCRIPTS := scripts
TESTS := tests

help:
	@echo "╔════════════════════════════════════════════════════════════╗"
	@echo "║  MICA Motor — Makefile Targets                           ║"
	@echo "╚════════════════════════════════════════════════════════════╝"
	@echo ""
	@echo "Environment Setup:"
	@echo "  make venv           → Criar ambiente virtual"
	@echo "  make install        → Instalar dependências (produção)"
	@echo "  make install-dev    → Instalar com extras dev"
	@echo ""
	@echo "Running:"
	@echo "  make dev            → Instalar em modo desenvolvimento (-e)"
	@echo "  make web            → Executar aplicação web (localhost:5000)"
	@echo "  make analyze        → Executar análise completa"
	@echo ""
	@echo "Development:"
	@echo "  make test           → Executar testes com pytest"
	@echo "  make lint           → Verificar código (flake8)"
	@echo "  make format         → Formatar código (black, isort)"
	@echo ""
	@echo "Maintenance:"
	@echo "  make clean          → Limpar cache e arquivos temporários"
	@echo "  make help           → Mostrar este help"
	@echo ""

venv:
	@echo "🐍 Criando ambiente virtual..."
	$(PYTHON) -m venv venv
	@echo "✓ Ambiente virtual criado"
	@echo "Ative com: source venv/bin/activate (Linux/Mac) ou venv\\Scripts\\activate (Windows)"

install:
	@echo "📦 Instalando dependências de produção..."
	$(PIP) install -r requirements.txt
	@echo "✓ Dependências instaladas"

install-dev:
	@echo "📦 Instalando dependências (dev)..."
	$(PIP) install -r requirements-dev.txt
	@echo "✓ Dependências de desenvolvimento instaladas"

dev: install-dev
	@echo "⚙️  Instalando $(PROJECT) em modo desenvolvimento..."
	$(PIP) install -e .
	@echo "✓ Pacote instalado em modo desenvolvimento"

web:
	@echo "🌐 Iniciando aplicação web..."
	@echo "Acesse: http://localhost:5000"
	python -m scripts.app

analyze:
	@echo "📊 Executando análise completa..."
	python -m scripts.run_full_analysis

test:
	@echo "🧪 Executando testes..."
	pytest $(TESTS)/ -v --tb=short

test-cov:
	@echo "📊 Testes com cobertura..."
	pytest $(TESTS)/ --cov=$(SRC)/$(PROJECT) --cov-report=html --cov-report=term-missing

lint:
	@echo "🔍 Verificando código (flake8)..."
	flake8 $(SRC)/ $(SCRIPTS)/ $(TESTS)/
	@echo "✓ Nenhum problema encontrado"

format:
	@echo "✨ Formatando código..."
	black $(SRC)/ $(SCRIPTS)/ $(TESTS)/
	isort $(SRC)/ $(SCRIPTS)/ $(TESTS)/
	@echo "✓ Código formatado"

clean:
	@echo "🧹 Limpando arquivos temporários..."
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name .pytest_cache -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name .mypy_cache -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name *.egg-info -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	rm -rf build/ dist/ .coverage htmlcov/ 2>/dev/null || true
	@echo "✓ Limpeza concluída"


test:
	@echo "✓ Validando sintaxe Python..."
	python -m py_compile app.py
	python -m py_compile run_full_analysis.py
	python -m py_compile utils/config.py
	python -m py_compile utils/logger.py
	@for /r pipeline %%f in (*.py) do @python -m py_compile "%%f"
	@for /r analysis %%f in (*.py) do @python -m py_compile "%%f"
	@echo "✓ Sem erros de sintaxe"

clean:
	@echo "🧹 Limpando arquivos temporários..."
	@if exist __pycache__ rmdir /s /q __pycache__
	@if exist .pytest_cache rmdir /s /q .pytest_cache
	@if exist .coverage del .coverage
	@echo "✓ Limpo"

.DEFAULT_GOAL := help
