# Cycloidal Reducer Calculator - terminal launcher.
# Checks Python 3.9+ and Tkinter before opening the window.

$py = Get-Command python -ErrorAction SilentlyContinue
if (-not $py) {
    Write-Host "[EN] Python was not found. Install Python 3.9+ from https://www.python.org/downloads/"
    Write-Host "[ES] No se encontro Python. Instala Python 3.9+ desde https://www.python.org/downloads/"
    exit 1
}

python -c "import sys; raise SystemExit(0 if sys.version_info >= (3, 9) else 1)"
if ($LASTEXITCODE -ne 0) {
    Write-Host "[EN] Python 3.9 or newer is required."
    Write-Host "[ES] Se necesita Python 3.9 o mas nuevo."
    exit 1
}

python -c "import tkinter"
if ($LASTEXITCODE -ne 0) {
    Write-Host "[EN] Tkinter is missing. Reinstall Python with the 'tcl/tk and IDLE' component selected."
    Write-Host "[ES] Falta Tkinter. Reinstala Python con el componente 'tcl/tk and IDLE' marcado."
    exit 1
}

python "$PSScriptRoot\desktop.py"
