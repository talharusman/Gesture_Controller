@echo off
echo ============================================
echo  Gesture Controller - Quick Start
echo ============================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python from https://www.python.org/
    pause
    exit /b 1
)

echo [1/3] Checking Python installation...
python --version

echo.
echo [2/3] Installing required packages...
pip install -r requirements.txt

echo.
echo [3/3] Running system test...
python test_system.py

echo.
echo ============================================
echo  Setup complete!
echo ============================================
echo.
echo To start the gesture controller, run:
echo   python main.py
echo.
pause
