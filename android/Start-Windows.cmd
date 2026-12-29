@echo off
setlocal
cd /d "%~dp0.."
if not exist ".venv\Scripts\python.exe" (
    echo Run the Python 3.13 installer from the Miraaz directory first.
    echo py -3.13 deploy\install.py --check
    pause
    exit /b 1
)
".venv\Scripts\python.exe" -m scripts.launch --mode full
if errorlevel 1 pause
