@echo off
echo ========================================
echo   ASISTENTE ACADEMICO - SILVIA v2
echo ========================================
echo.

python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python no esta instalado
    pause
    exit /b 1
)

echo Iniciando aplicacion...
echo.
streamlit run app.py

pause
