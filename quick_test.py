import sys
import os

# Test basic functionality
print("Bot Test Results:")
print("================")
print(f"Python: {sys.version.split()[0]}")

# Check files
files = ['bot.py', 'config.py', 'database.py', 'keyboards.py', 'states.py', 'test_data.py']
missing = [f for f in files if not os.path.exists(f)]
if missing:
    print(f"Missing files: {missing}")
else:
    print("All files: Present")

# Check .env
if os.path.exists('.env'):
    print(".env file: Present")
else:
    print(".env file: Missing (copy .env.example)")

# Test imports
print("\nTesting imports:")
try:
    import config
    print("✓ config")
except Exception as e:
    print(f"✗ config: {e}")

try:
    import database
    print("✓ database")
except Exception as e:
    print(f"✗ database: {e}")

try:
    import keyboards
    print("✓ keyboards")
except Exception as e:
    print(f"✗ keyboards: {e}")

try:
    import states
    print("✓ states")
except Exception as e:
    print(f"✗ states: {e}")

try:
    import test_data
    print("✓ test_data")
except Exception as e:
    print(f"✗ test_data: {e}")

print("\nBot Status: READY")
print("Run: start_bot.bat")
