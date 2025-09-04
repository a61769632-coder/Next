import asyncio
import sys
import traceback

async def test_bot():
    try:
        print("Testing bot imports...")
        
        # Test basic imports
        from config import BOT_TOKEN, ADMIN_IDS
        print(f"✅ Config loaded. Token: {BOT_TOKEN[:10]}...")
        
        from aiogram import Bot, Dispatcher
        print("✅ Aiogram imported")
        
        from database import Database
        print("✅ Database imported")
        
        # Test bot initialization
        bot = Bot(token=BOT_TOKEN)
        dp = Dispatcher()
        
        print("✅ Bot and Dispatcher created")
        
        # Test database
        db = Database()
        print("✅ Database initialized")
        
        # Test bot connection
        me = await bot.get_me()
        print(f"✅ Bot connected: @{me.username}")
        
        await bot.session.close()
        print("✅ All tests passed!")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_bot())
