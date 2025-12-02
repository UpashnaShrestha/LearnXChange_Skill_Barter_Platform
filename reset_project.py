import os
import shutil
import sys

def reset_project():
    # Backup the database if it exists
    if os.path.exists('db.sqlite3'):
        shutil.copy2('db.sqlite3', 'db_backup_before_reset.sqlite3')
    
    # Remove the database
    if os.path.exists('db.sqlite3'):
        os.remove('db.sqlite3')
    
    # Remove all migration files
    for root, dirs, files in os.walk('.'):
        if 'migrations' in dirs:
            migrations_dir = os.path.join(root, 'migrations')
            for item in os.listdir(migrations_dir):
                item_path = os.path.join(migrations_dir, item)
                if item != '__init__.py' and item != '__pycache__':
                    if os.path.isfile(item_path):
                        os.remove(item_path)
                    else:
                        shutil.rmtree(item_path)
            
            # Create empty __init__.py if it doesn't exist
            init_file = os.path.join(migrations_dir, '__init__.py')
            if not os.path.exists(init_file):
                open(init_file, 'a').close()
    
    print("\n✅ Project reset complete. Now run these commands:\n")
    print("python manage.py makemigrations")
    print("python manage.py migrate")
    print("python manage.py createsuperuser")
    print("\nThen restore your data if needed:")
    print("copy db_backup_20251130_173825.sqlite3 db.sqlite3")
    print("python manage.py migrate")

if __name__ == '__main__':
    print("⚠️  This will reset your database and migrations. Make sure you have a backup!")
    confirm = input("Are you sure you want to continue? (y/n): ")
    if confirm.lower() == 'y':
        reset_project()
    else:
        print("Operation cancelled.")
        sys.exit(0)
