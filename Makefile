# ═════════════════════════════════════════════════════════════════════
# MICA Motor — Makefile
# Facilita tarefas comuns
# Uso: make <target>
# ═════════════════════════════════════════════════════════════════════

.PHONY: help install run run-batch health test clean setup

help:
	@echo "╔════════════════════════════════════════════════════════════╗"
	@echo "║  MICA Motor — Makefile Targets                           ║"
	@echo "╚════════════════════════════════════════════════════════════╝"
	@echo ""
	@echo "  make setup         → Instalar dependências + configurar .env"
	@echo "  make install       → pip install -r requirements.txt"
	@echo "  make run           → Iniciar web app (localhost:5000)"
	@echo "  make run-batch     → Executar análise de lote completa"
	@echo "  make health        → Verificar status da API"
	@echo "  make test          → Validar sintaxe Python"
	@echo "  make clean         → Limpar cache + temp files"
	@echo ""

setup:
	@echo "🔧 Configurando MICA Motor..."
	@if not exist .env copy .env.example .env
	@echo "✓ .env criado. PREENCHER GROQ_API_KEY em .env"
	@echo ""
	@$(MAKE) install

install:
	@echo "📦 Instalando dependências..."
	pip install -r requirements.txt
	@echo "✓ Dependências instaladas"

run:
	@echo "🌐 Iniciando web app..."
	python app.py

run-batch:
	@echo "📊 Executando análise de lote..."
	python run_full_analysis.py

health:
	@echo "🏥 Verificando saúde da API..."
	@if exist .venv\Scripts\python.exe (
		powershell -Command "Start-Sleep -Seconds 2; curl http://localhost:5000/api/health"
	) else (
		python -c "import requests; import time; time.sleep(2); print(requests.get('http://localhost:5000/api/health').json())"
	)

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
