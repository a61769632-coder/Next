@echo off
setlocal EnableExtensions EnableDelayedExpansion

:: Clear Telegram bot JSON database files in the data/ folder
:: Location is relative to this script: .\data\

set "DATA_DIR=%~dp0data"
set "RECREATE=1"  

if not exist "%DATA_DIR%" (
  echo [INFO] Data directory not found: "%DATA_DIR%"
  echo [INFO] Creating directory...
  mkdir "%DATA_DIR%" >nul 2>&1
)

cls

echo ==============================================
echo   NEXT Clan Bot - Clear JSON Database Utility
echo ==============================================

echo Target directory:
for %%I in ("%DATA_DIR%") do echo   %%~fI

echo.
echo The following files will be deleted if they exist:
echo   users.json
echo   pending_verification.json
echo   tests.json
echo.
echo WARNING: This action cannot be undone.
echo.
set /p CONFIRM=Type YES to confirm deletion and press Enter: 
if /I not "%CONFIRM%"=="YES" (
  echo.
  echo [CANCELLED] No files were deleted.
  goto :eof
)

echo.
echo [WORK] Deleting files...
for %%F in (users.json pending_verification.json tests.json) do (
  if exist "%DATA_DIR%\%%F" (
    del /f /q "%DATA_DIR%\%%F" 2>nul
    if exist "%DATA_DIR%\%%F" (
      echo   [FAIL] %%F could not be deleted.
    ) else (
      echo   [OK]   Deleted %%F
    )
  ) else (
    echo   [SKIP] %%F not found
  )
)

echo.
if "%RECREATE%"=="1" (
  echo [WORK] Recreating empty JSON files...
  >"%DATA_DIR%\users.json" echo {}
  >"%DATA_DIR%\pending_verification.json" echo {}
  >"%DATA_DIR%\tests.json" echo {}
  echo   [OK]   Empty JSON files created
)

echo.
echo [DONE] Operation completed.
echo.
endlocal
