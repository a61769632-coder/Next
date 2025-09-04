import sys
import os
import traceback

# Добавляем текущую папку в путь
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def debug_imports():
    """Отладка импортов"""
    print("=== DEBUGGING BOT IMPORTS ===")
    print(f"Python version: {sys.version}")
    print(f"Current directory: {os.getcwd()}")
    print(f"Python path: {sys.path[:3]}...")
    print()
    
    try:
        print("1. Testing basic imports...")
        import asyncio
        import logging
        print("✅ asyncio, logging imported")
        
        print("2. Testing aiogram...")
        from aiogram import Bot, Dispatcher
        from aiogram.fsm.storage.memory import MemoryStorage
        print("✅ aiogram imported")
        
        print("3. Testing config...")
        from config import BOT_TOKEN, ADMIN_IDS, CASTES
        print(f"✅ config imported - Token: {BOT_TOKEN[:10]}...")
        print(f"✅ Admin IDs: {ADMIN_IDS}")
        
        print("4. Testing database...")
        from database import Database
        db = Database()
        print("✅ database imported and initialized")
        
        print("5. Testing other modules...")
        from keyboards import get_main_keyboard
        from states import RegistrationStates
        from test_data import TEST_QUESTIONS
        print("✅ keyboards, states, test_data imported")
        
        print("6. Testing bot initialization...")
        bot = Bot(token=BOT_TOKEN)
        dp = Dispatcher(storage=MemoryStorage())
        print("✅ Bot and Dispatcher created")
        
        print("\n=== ALL IMPORTS SUCCESSFUL ===")
        return True
        
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        print("\nFull traceback:")
        traceback.print_exc()
        return False

async def test_bot_connection():
    """Тест подключения к Telegram"""
    try:
        from config import BOT_TOKEN
        from aiogram import Bot
        
        print("\n=== TESTING BOT CONNECTION ===")
        bot = Bot(token=BOT_TOKEN)
        
        me = await bot.get_me()
        print(f"✅ Bot connected successfully!")
        print(f"Bot username: @{me.username}")
        print(f"Bot name: {me.first_name}")
        
        await bot.session.close()
        return True
        
    except Exception as e:
        print(f"❌ Connection failed: {e}")
        traceback.print_exc()
        return False

def main():
    """Основная функция отладки"""
    print("Starting bot debugging...\n")
    
    # Тест импортов
    if not debug_imports():
        print("\n❌ Import test failed!")
        return False
    
    # Тест подключения
    import asyncio
    if not asyncio.run(test_bot_connection()):
        print("\n❌ Connection test failed!")
        return False
    
    print("\n✅ ALL TESTS PASSED! Bot should work correctly.")
    
    # Попытка запуска бота
    try:
        print("\n=== STARTING BOT ===")
        exec(open('bot.py').read())
    except Exception as e:
        print(f"\n❌ Bot startup failed: {e}")
        traceback.print_exc()
        return False

if __name__ == "__main__":
    main()
