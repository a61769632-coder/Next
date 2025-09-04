#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
import os
import subprocess

# Настройка кодировки для Windows
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

def run_test():
    """Запуск тестирования бота"""
    print("🤖 ПРОВЕРКА СТАТУСА TELEGRAM БОТА КЛАНА NEXT")
    print("=" * 60)
    
    # Проверяем Python
    print("\n1️⃣ Проверка Python...")
    try:
        result = subprocess.run([sys.executable, '--version'], 
                              capture_output=True, text=True, encoding='utf-8')
        print(f"✅ {result.stdout.strip()}")
    except Exception as e:
        print(f"❌ Ошибка Python: {e}")
        return False
    
    # Проверяем зависимости
    print("\n2️⃣ Проверка зависимостей...")
    dependencies = ['aiogram', 'aiofiles', 'python-dotenv']
    
    for dep in dependencies:
        try:
            result = subprocess.run([sys.executable, '-c', f'import {dep}; print("{dep} OK")'],
                                  capture_output=True, text=True, encoding='utf-8')
            if result.returncode == 0:
                print(f"✅ {dep}")
            else:
                print(f"❌ {dep} не установлен")
        except:
            print(f"❌ {dep} не установлен")
    
    # Проверяем файлы проекта
    print("\n3️⃣ Проверка файлов проекта...")
    required_files = [
        'bot.py', 'config.py', 'database.py', 'keyboards.py', 
        'states.py', 'test_data.py', '.env.example'
    ]
    
    for file in required_files:
        if os.path.exists(file):
            print(f"✅ {file}")
        else:
            print(f"❌ {file} отсутствует")
    
    # Проверяем синтаксис
    print("\n4️⃣ Проверка синтаксиса...")
    python_files = ['bot.py', 'config.py', 'database.py', 'keyboards.py', 'states.py', 'test_data.py']
    
    for file in python_files:
        if os.path.exists(file):
            try:
                result = subprocess.run([sys.executable, '-m', 'py_compile', file],
                                      capture_output=True, text=True, encoding='utf-8')
                if result.returncode == 0:
                    print(f"✅ {file} - синтаксис корректен")
                else:
                    print(f"❌ {file} - ошибка синтаксиса: {result.stderr}")
            except Exception as e:
                print(f"❌ {file} - ошибка проверки: {e}")
    
    # Проверяем конфигурацию
    print("\n5️⃣ Проверка конфигурации...")
    if os.path.exists('.env'):
        print("✅ Файл .env найден")
    else:
        print("⚠️  Файл .env не найден - скопируйте .env.example в .env")
    
    # Проверяем импорты
    print("\n6️⃣ Проверка импортов...")
    try:
        result = subprocess.run([sys.executable, '-c', 
                               'from config import *; from database import *; from keyboards import *; print("Импорты OK")'],
                              capture_output=True, text=True, encoding='utf-8')
        if result.returncode == 0:
            print("✅ Все импорты работают")
        else:
            print(f"❌ Ошибка импортов: {result.stderr}")
    except Exception as e:
        print(f"❌ Ошибка проверки импортов: {e}")
    
    print("\n" + "=" * 60)
    print("🎯 СТАТУС ПРОВЕРКИ ЗАВЕРШЕН")
    print("\nЕсли все пункты отмечены ✅, бот готов к запуску!")
    print("Для запуска используйте: start_bot.bat")
    
    return True

if __name__ == "__main__":
    run_test()
