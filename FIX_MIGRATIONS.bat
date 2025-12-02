@echo off
echo ========================================
echo   Fixing Migration Conflicts
echo ========================================
echo.
echo Step 1: Removing duplicate migration files...
cd users\migrations
if exist 0005_skillrequest.py del /F 0005_skillrequest.py
if exist 0006_skillrequest.py del /F 0006_skillrequest.py
if exist 0007_merge_0005_skillrequest_0006_skillrequest.py del /F 0007_merge_0005_skillrequest_0006_skillrequest.py
cd ..\..
echo Done!
echo.
echo Step 2: Applying migrations...
python manage.py migrate
echo.
echo ========================================
echo   Migration Fix Complete!
echo ========================================
pause
