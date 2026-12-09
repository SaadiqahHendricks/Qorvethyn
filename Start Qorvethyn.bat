
@echo off
title QORVETHYN

cd /d "%~dp0"

call ".venv\Scripts\activate.bat"

if errorlevel 1 (
    echo Could not activate the virtual environment.
    pause
    exit /b 1
)

echo Starting Qorvethyn...
echo.

python app\web_app.py

pause
