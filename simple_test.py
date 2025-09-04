import sys
import os

# Force output to console
sys.stdout.flush()

print("=== TELEGRAM BOT CLAN NEXT - TEST RESULTS ===")
print("=" * 50)

# Test 1: Python version
print(f"Python version: {sys.version.split()[0]}")

# Test 2: Check files
print("\nFile Check:")
files = ['bot.py', 'config.py', 'database.py', 'keyboards.py', 'states.py', 'test_data.py']
all_files_ok = True
for file in files:
    if os.path.exists(file):
        print(f"  ✓ {file}: OK")
    else:
        print(f"  ✗ {file}: MISSING")
        all_files_ok = False

# Test 3: Environment file
print("\nEnvironment Check:")
if os.path.exists('.env'):
    print("  ✓ .env file: OK")
else:
    print("  ! .env file: MISSING - copy .env.example to .env")

# Test 4: Import tests
print("\nImport Tests:")
import_results = []

try:
    from config import BOT_TOKEN, ADMIN_IDS, CASTES
    print("  ✓ Config module: OK")
    import_results.append(True)
except Exception as e:
    print(f"  ✗ Config module: ERROR - {e}")
    import_results.append(False)

try:
    from database import Database
    print("  ✓ Database module: OK")
    import_results.append(True)
except Exception as e:
    print(f"  ✗ Database module: ERROR - {e}")
    import_results.append(False)

try:
    from keyboards import get_main_menu
    print("  ✓ Keyboards module: OK")
    import_results.append(True)
except Exception as e:
    print(f"  ✗ Keyboards module: ERROR - {e}")
    import_results.append(False)

try:
    from states import RegistrationStates
    print("  ✓ States module: OK")
    import_results.append(True)
except Exception as e:
    print(f"  ✗ States module: ERROR - {e}")
    import_results.append(False)

try:
    from test_data import TEST_QUESTIONS
    print("  ✓ Test data module: OK")
    import_results.append(True)
except Exception as e:
    print(f"  ✗ Test data module: ERROR - {e}")
    import_results.append(False)

# Final status
print("\n" + "=" * 50)
if all_files_ok and all(import_results):
    print("🎉 BOT STATUS: READY TO RUN!")
    print("All components are working correctly.")
    print("Use 'start_bot.bat' to launch the bot.")
else:
    print("⚠️  BOT STATUS: NEEDS ATTENTION")
    print("Some components have issues. Check the errors above.")

print("=" * 50)
