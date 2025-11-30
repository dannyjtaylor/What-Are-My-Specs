@echo off
REM Quick launcher for System Specs Tool
REM This will install dependencies and run the script

echo System Specs Tool
echo =================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed!
    echo Please install Python from https://www.python.org/
    pause
    exit /b 1
)

echo Installing/updating dependencies...
python -m pip install --upgrade pip -q
python -m pip install -r requirements.txt -q

echo.
echo Running System Specs Tool...
echo.

python main.py

pause

