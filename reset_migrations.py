import os
import shutil
from pathlib import Path

def reset_migrations():
    # Backup the database
    if os.path.exists('db.sqlite3'):
        shutil.copy2('db.sqlite3', 'db_backup_before_reset.sqlite3')
    
    # Remove the database
    if os.path.exists('db.sqlite3'):
        os.remove('db.sqlite3')
    
    # Remove all migration files except __init__.py
    migrations_dir = Path('users/migrations')
    for item in migrations_dir.glob('*'):
        if item.name != '__init__.py' and item.name != '__pycache__':
            if item.is_file():
                item.unlink()
            else:
                shutil.rmtree(item)
    
    # Create an empty __init__.py if it doesn't exist
    (migrations_dir / '__init__.py').touch(exist_ok=True)
    
    print("\nReset complete. Now run these commands:\n")
    print("python manage.py makemigrations")
    print("python manage.py migrate")
    print("python manage.py createsuperuser")
    print("\nThen restart your development server.")

if __name__ == '__main__':
    reset_migrations()
