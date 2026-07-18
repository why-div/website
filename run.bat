@echo off
REM Quick Start Script for Rare Books Marketplace

echo.
echo ========================================
echo  Rare Books Marketplace Setup
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Error: Python is not installed or not in PATH
    echo Please install Python from https://www.python.org
    pause
    exit /b 1
)

echo [1/3] Installing dependencies...
pip install -r requirements.txt

if %errorlevel% neq 0 (
    echo Error: Failed to install dependencies
    pause
    exit /b 1
)

echo [2/3] Dependencies installed successfully!
echo.
echo [3/3] Starting the application...
echo.
echo ========================================
echo  The app is running on http://localhost:5000
echo ========================================
echo.
echo Demo Login:
echo   Email: alice@example.com
echo   Password: password
echo.
echo Press Ctrl+C to stop the server
echo ========================================
echo.

python app.py
