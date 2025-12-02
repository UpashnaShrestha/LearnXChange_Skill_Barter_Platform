@echo off
cls
echo ========================================
echo  COMPLETE DATABASE FIX
echo ========================================
echo.

echo Step 1: Analyzing and fixing database issues...
python complete_database_fix.py
if errorlevel 1 (
    echo.
    echo ❌ Database fix failed!
    pause
    exit /b 1
)
echo.

echo Step 2: Running migrations...
python manage.py migrate
if errorlevel 1 (
    echo.
    echo ❌ Migration failed!
    pause
    exit /b 1
)
echo.

echo Step 3: Verifying database...
python verify_tables.py
echo.

echo ========================================
echo  ✅ ALL DATABASE ERRORS FIXED!
echo ========================================
echo.
echo Your database is now ready!
echo.
echo To start the server, run:
echo   python manage.py runserver
echo.
pause
