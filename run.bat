@echo off
chcp 65001 >nul

echo [1/3] Searching for Python 3.12...

REM Check python3.12
python3.12 --version 2>nul
if %errorlevel% equ 0 (
    set PYBIN=python3.12
    goto :check_venv
)

REM Check py launcher
py -3.12 --version 2>nul
if %errorlevel% equ 0 (
    set PYBIN=py -3.12
    goto :check_venv
)

echo ERROR: Python 3.12 not found.
echo Download from: https://www.python.org/downloads/
pause
exit /b 1

:check_venv
echo [2/3] Setting up venv...

REM Remove corrupted venv
if exist "venv\Scripts\python.exe" (
    venv\Scripts\python -c "import sys" 2>nul
    if errorlevel 1 (
        echo Removing corrupted venv...
        rmdir /s /q venv
    )
)

REM Create venv
if not exist venv (
    echo Creating new venv...
    %PYBIN% -m venv venv
)

echo [3/3] Installing dependencies...
call venv\Scripts\pip install -r requirements.txt

echo.
echo Starting Voice Translator...
echo Press 'q' or X button to exit.
echo.

venv\Scripts\python -m voice_translator

pause