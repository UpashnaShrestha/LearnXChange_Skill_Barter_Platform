@echo off
echo ========================================
echo  Skill Barter - Database Migration
echo ========================================
echo.

echo Step 1: Creating migrations...
python manage.py makemigrations
echo.

echo Step 2: Applying migrations...
python manage.py migrate
echo.

echo Step 3: Checking migration status...
python manage.py showmigrations users
echo.

echo ========================================
echo  Migration Complete!
echo ========================================
echo.
echo You can now run: python manage.py runserver
echo.
pause
