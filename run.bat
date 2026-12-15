@echo off
setlocal
REM Cycloidal Reducer Calculator - double-click launcher
REM Verifica Python 3.9+ y Tkinter antes de abrir la ventana.

python --version >nul 2>&1
if errorlevel 1 (
  echo [EN] Python was not found. Install Python 3.9+ from https://www.python.org/downloads/
  echo [ES] No se encontro Python. Instala Python 3.9+ desde https://www.python.org/downloads/
  pause
  exit /b 1
)

python -c "import sys; raise SystemExit(0 if sys.version_info >= (3, 9) else 1)" >nul 2>&1
if errorlevel 1 (
  echo [EN] Python 3.9 or newer is required.
  echo [ES] Se necesita Python 3.9 o mas nuevo.
  pause
  exit /b 1
)

python -c "import tkinter" >nul 2>&1
if errorlevel 1 (
  echo [EN] Tkinter is missing. Reinstall Python with the "tcl/tk and IDLE" component selected.
  echo [ES] Falta Tkinter. Reinstala Python con el componente "tcl/tk and IDLE" marcado.
  pause
  exit /b 1
)

python "%~dp0desktop.py"
if errorlevel 1 pause
