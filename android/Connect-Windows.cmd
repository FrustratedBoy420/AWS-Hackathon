@echo off
setlocal
cd /d "%~dp0.."
if not exist ".venv\Scripts\python.exe" (
    echo Run the Python 3.13 installer from the Miraaz directory first.
    echo py -3.13 deploy\install.py --check
    pause
    exit /b 1
)
if exist "%LOCALAPPDATA%\Android\Sdk\platform-tools\adb.exe" set "PATH=%LOCALAPPDATA%\Android\Sdk\platform-tools;%PATH%"
if exist "%~dp0platform-tools\adb.exe" set "PATH=%~dp0platform-tools;%PATH%"
".venv\Scripts\python.exe" scripts\connect_android.py
if errorlevel 1 pause
