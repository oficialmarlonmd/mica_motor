#!/bin/bash
# Iniciar MICA Classificador no Linux/macOS

echo ""
echo "╔════════════════════════════════════════════════════════════╗"
echo "║  MICA Classificador - Iniciando Servidor                  ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""

# Verificar se venv existe
if [ ! -d "venv" ]; then
    echo "[!] Ambiente virtual não encontrado. Executando setup..."
    python3 setup.py
    if [ $? -ne 0 ]; then
        echo "[X] Setup falhou"
        exit 1
    fi
fi

# Ativar venv
source venv/bin/activate

# Verificar se .env existe
if [ ! -f ".env" ]; then
    echo "[!] Arquivo .env não encontrado. Execute setup.py primeiro."
    python3 setup.py
    exit 1
fi

# Iniciar aplicação
echo "[OK] Iniciando MICA Classificador..."
echo ""
echo "[URL] Abra seu navegador em: http://localhost:5000"
echo "[EXIT] Pressione Ctrl+C para parar o servidor"
echo ""

python3 app.py
