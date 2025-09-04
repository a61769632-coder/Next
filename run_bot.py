import subprocess
import sys
import os

def run_bot():
    """Запуск бота с правильным путем к Python"""
    python_paths = [
        r"C:\Users\Адмін\AppData\Local\Programs\Python\Python311\python.exe",
        r"C:\Users\Адмін\AppData\Local\Programs\Python\Python313\python.exe",
        "python",
        "py"
    ]
    
    for python_path in python_paths:
        try:
            print(f"Trying {python_path}...")
            result = subprocess.run([python_path, "--version"], 
                                  capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                print(f"✅ Found Python: {python_path}")
                print(f"Version: {result.stdout.strip()}")
                
                # Запускаем бот
                print("🚀 Starting bot...")
                subprocess.run([python_path, "bot.py"], cwd=os.getcwd())
                return
                
        except Exception as e:
            print(f"❌ Failed with {python_path}: {e}")
            continue
    
    print("❌ Python not found!")

if __name__ == "__main__":
    run_bot()
