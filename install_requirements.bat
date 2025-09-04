@echo off
title Установка зависимостей - Clan Next Bot
echo ========================================
echo    УСТАНОВКА ЗАВИСИМОСТЕЙ
echo ========================================
echo.

cd /d "%~dp0"

echo Проверка Python...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ОШИБКА: Python не найден!
    echo.
    echo Пожалуйста, установите Python:
    echo 1. Скачайте с https://python.org/downloads/
    echo 2. При установке ОБЯЗАТЕЛЬНО отметьте "Add Python to PATH"
    echo 3. Перезапустите компьютер после установки
    echo.
    pause
    exit /b 1
)

echo Python найден! Проверка pip...
pip --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Попытка использовать python -m pip...
    python -m pip --version >nul 2>&1
    if %errorlevel% neq 0 (
        echo ОШИБКА: pip не найден!
        echo Переустановите Python с официального сайта
        pause
        exit /b 1
    )
    echo Установка зависимостей...
    python -m pip install aiogram==3.7.0
    python -m pip install python-dotenv==1.0.0
    python -m pip install aiofiles==23.2.1
    python -m pip install pyodbc==4.0.39
    python -m pip install pypyodbc==1.3.6
) else (
    echo pip найден! Установка библиотек...
    pip install -r requirements.txt
)

echo.
echo Установка завершена!
echo.
pause
