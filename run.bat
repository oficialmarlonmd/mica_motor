@echo off
REM Iniciar MICA Classificador no Windows

echo.
echo ╔════════════════════════════════════════════════════════════╗
echo ║  MICA Classificador - Iniciando Servidor                  ║
echo ╚════════════════════════════════════════════════════════════╝
echo.

REM Verificar se venv existe
if not exist "venv\" (
    echo [!] Ambiente virtual não encontrado. Executando setup...
    python setup.py
    if errorlevel 1 (
        echo [X] Setup falhou
        pause
        exit /b 1
    )
)

REM Ativar venv
call venv\Scripts\activate.bat

REM Verificar se .env existe
if not exist ".env" (
    echo [!] Arquivo .env não encontrado. Execute setup.py primeiro.
    python setup.py
    pause
    exit /b 1
)

REM Iniciar aplicação
echo [OK] Iniciando MICA Classificador...
echo.
echo [URL] Abra seu navegador em: http://localhost:5000
echo [EXIT] Pressione Ctrl+C para parar o servidor
echo.

python app.py

pause
