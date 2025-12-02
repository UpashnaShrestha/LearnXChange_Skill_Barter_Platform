@echo off
echo ========================================
echo  Complete Database Fix
echo ========================================
echo.

echo Step 1: Fixing database integrity...
python fix_database.py
echo.

echo Step 2: Running migrations...
python manage.py migrate
echo.

echo Step 3: Verifying database...
python verify_tables.py
echo.

echo ========================================
echo  Fix Complete!
echo ========================================
echo.
echo You can now run: python manage.py runserver
echo.
pause
