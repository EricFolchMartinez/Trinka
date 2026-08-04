# Arranca el backend en modo desarrollo: aplica las migraciones pendientes y levanta
# uvicorn con los valores por defecto de desarrollo (SQLite local, CORS abierto a
# localhost).
#
# Usa el puerto 8010 a propósito: Docker Desktop suele tener publicado el 8000 en IPv6,
# y el navegador —que en Windows resuelve `localhost` a IPv6 primero— acabaría hablando
# con Docker en vez de con este backend.
#
#   .\dev.ps1

$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot

# Prefiere el intérprete del venv del proyecto si existe; si no, el `python` del PATH.
$venvPython = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
$python = if (Test-Path $venvPython) { $venvPython } else { 'python' }

# Habilita los endpoints /dev (crear escenarios de prueba con 4 jugadores ya listos).
# Está desactivado por defecto en el código: solo se enciende aquí, en local.
$env:ENABLE_DEV_TOOLS = 'true'

Write-Host 'Aplicando migraciones...' -ForegroundColor Cyan
& $python -m alembic upgrade head

Write-Host 'Levantando API en http://127.0.0.1:8010 ...' -ForegroundColor Cyan
& $python -m uvicorn app.main:app --reload --port 8010
