# Script de PowerShell para ejecutar Docling sin problemas de symlinks
# Configura la variable de entorno y ejecuta el script

Write-Host "🚀 Configurando entorno para Docling..." -ForegroundColor Cyan

# Configurar variable de entorno para evitar problemas con symlinks en Windows
$env:HF_HUB_DISABLE_SYMLINKS = "1"

Write-Host "✅ Variable de entorno configurada" -ForegroundColor Green
Write-Host "📄 Ejecutando extracción de PDF..." -ForegroundColor Cyan

# Ejecutar el script de Python con uv
uv run python test_docling.py

Write-Host "`n✨ Proceso finalizado!" -ForegroundColor Green

