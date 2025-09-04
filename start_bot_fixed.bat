@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Telegram Bot - Clan Next

echo Starting Telegram Bot for Clan Next...
echo.

set PYTHON_PATH=C:\Users\Адмін\AppData\Local\Programs\Python\Python311\python.exe

echo Checking Python...
"%PYTHON_PATH%" --version
if %errorlevel% neq 0 (
    echo ERROR: Python not found at %PYTHON_PATH%
    echo Trying alternative paths...
    set PYTHON_PATH=python
    python --version
    if %errorlevel% neq 0 (
        echo ERROR: Python not found!
        pause
        exit /b 1
    )
)

echo Checking dependencies...
"%PYTHON_PATH%" -c "import aiogram; print('aiogram OK')"
if %errorlevel% neq 0 (
    echo ERROR: aiogram not installed!
    echo Installing dependencies...
    "%PYTHON_PATH%" -m pip install -r requirements.txt
    if %errorlevel% neq 0 (
        echo Failed to install dependencies!
        pause
        exit /b 1
    )
)

echo Testing bot connection...
"%PYTHON_PATH%" -c "
import asyncio
from config import BOT_TOKEN
from aiogram import Bot

async def test():
    try:
        bot = Bot(token=BOT_TOKEN)
        me = await bot.get_me()
        print(f'✅ Bot connected: @{me.username}')
        await bot.session.close()
        return True
    except Exception as e:
        print(f'❌ Connection failed: {e}')
        return False

result = asyncio.run(test())
exit(0 if result else 1)
"

if %errorlevel% neq 0 (
    echo Bot connection test failed!
    pause
    exit /b 1
)

echo.
echo 🚀 Starting bot...
echo Press Ctrl+C to stop
echo.

"%PYTHON_PATH%" bot.py

echo.
echo Bot stopped!
pause
