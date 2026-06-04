#!/bin/bash
echo "========================================"
echo "  ASISTENTE ACADÉMICO - SILVIA v2"
echo "========================================"
echo ""

if ! command -v python3 &> /dev/null; then
    echo "❌ ERROR: Python 3 no está instalado"
    exit 1
fi

echo "Iniciando aplicación..."
streamlit run app.py
