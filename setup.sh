#!/bin/bash

echo "🚀 Configurando Scraper CAFMadrid..."

# Verificar si Python3 está instalado
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 no está instalado. Por favor instálalo primero."
    exit 1
fi

# Verificar si pip está instalado
if ! command -v pip3 &> /dev/null; then
    echo "❌ pip3 no está instalado. Por favor instálalo primero."
    exit 1
fi

echo "✅ Python3 y pip3 encontrados"

# Crear entorno virtual
echo "📦 Creando entorno virtual..."
python3 -m venv venv

# Activar entorno virtual
echo "🔧 Activando entorno virtual..."
source venv/bin/activate

# Actualizar pip
echo "⬆️ Actualizando pip..."
pip install --upgrade pip

# Instalar dependencias
echo "📚 Instalando dependencias..."
pip install -r requirements.txt

echo "✅ ¡Instalación completada!"
echo ""
echo "Para usar el scraper:"
echo "1. Activa el entorno virtual: source venv/bin/activate"
echo "2. Ejecuta: python scraper_cafmadrid.py"
echo ""
echo "O ejecuta directamente: ./venv/bin/python scraper_cafmadrid.py"
