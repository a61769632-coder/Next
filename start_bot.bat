@echo off
cd /d "%~dp0"
title Telegram Bot - Clan Next

echo Starting Telegram Bot for Clan Next...
echo.

python --version
if %errorlevel% neq 0 (
    echo ERROR: Python not found!
    echo Please install Python first.
    pause
    exit /b 1
)

echo Checking dependencies...
python -c "import aiogram" >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Libraries not installed!
    echo Please run install_requirements.bat first
    echo.
    pause
    exit /b 1
)

echo Starting bot...
echo.
python bot.py

echo.
echo Bot stopped!
pause
