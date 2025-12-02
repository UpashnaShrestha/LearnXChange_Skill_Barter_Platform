@echo off
echo ========================================
echo   LearnXChange Admin Dashboard
echo ========================================
echo.
echo Starting Django development server...
echo.
echo Admin Dashboard will be available at:
echo http://127.0.0.1:8000/dashboard/
echo.
echo Login Credentials:
echo Username: UpashnaAdmin
echo Password: djangoproject
echo.
echo ========================================
echo.

python manage.py runserver

pause
