#!/usr/bin/env python3
"""
Deployment script for Next Clan Bot
Runs the bot with proper error handling and auto-restart
"""
import asyncio
import logging
import sys
import os
from datetime import datetime
from pathlib import Path

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent))

from bot import main, logger

async def run_bot_with_restart():
    """Run bot with automatic restart on errors"""
    restart_count = 0
    max_restarts = 10
    
    while restart_count < max_restarts:
        try:
            logger.info(f"Starting Next Clan Bot (attempt {restart_count + 1})")
            await main()
        except KeyboardInterrupt:
            logger.info("Bot stopped by user")
            break
        except Exception as e:
            restart_count += 1
            logger.error(f"Bot crashed with error: {e}")
            logger.error(f"Restart attempt {restart_count}/{max_restarts}")
            
            if restart_count >= max_restarts:
                logger.error("Maximum restart attempts reached. Stopping.")
                break
                
            # Wait before restart
            await asyncio.sleep(5)
    
    logger.info("Bot deployment ended")

if __name__ == "__main__":
    # Ensure data directory exists
    os.makedirs("data", exist_ok=True)
    
    # Run bot
    try:
        asyncio.run(run_bot_with_restart())
    except KeyboardInterrupt:
        print("\nBot stopped by user")
    except Exception as e:
        print(f"Fatal error: {e}")
        sys.exit(1)
