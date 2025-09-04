@echo off
setlocal EnableExtensions EnableDelayedExpansion

:: Start Next Clan Bot for 24/7 online operation
:: This script runs the bot with auto-restart on errors

echo ==============================================
echo   NEXT Clan Bot - Online Deployment
echo ==============================================

:: Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found. Please install Python 3.10+
    pause
    exit /b 1
)

:: Check if required files exist
if not exist "bot.py" (
    echo [ERROR] bot.py not found
    pause
    exit /b 1
)

if not exist ".env" (
    echo [ERROR] .env file not found
    pause
    exit /b 1
)

:: Create data directory if it doesn't exist
if not exist "data" mkdir data

echo [INFO] Starting Next Clan Bot for online operation...
echo [INFO] Bot will auto-restart on errors
echo [INFO] Press Ctrl+C to stop the bot
echo.

:: Run the deployment script with auto-restart
python deploy_bot.py

echo.
echo [INFO] Bot stopped
pause
