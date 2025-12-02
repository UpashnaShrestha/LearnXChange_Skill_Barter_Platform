import os
import shutil
import sys
from pathlib import Path

def reset_project():
    print("⚠️  This will reset your database and migrations. Make sure you have a backup!")
    
    # Backup the database if it exists
    if os.path.exists('db.sqlite3'):
        backup_file = f'db_backup_before_reset_{os.path.basename(os.getcwd())}.sqlite3'
        shutil.copy2('db.sqlite3', backup_file)
        print(f"✅ Database backed up to {backup_file}")
    
    # Remove the database
    if os.path.exists('db.sqlite3'):
        os.remove('db.sqlite3')
        print("✅ Removed database file")
    
    # Find and remove all migration files except __init__.py
    for root, dirs, files in os.walk('.'):
        if 'migrations' in dirs:
            migrations_dir = os.path.join(root, 'migrations')
            print(f"\nProcessing migrations in: {migrations_dir}")
            
            # Remove all .py files except __init__.py
            for item in os.listdir(migrations_dir):
                if item != '__init__.py' and item.endswith('.py'):
                    file_path = os.path.join(migrations_dir, item)
                    try:
                        os.remove(file_path)
                        print(f"  Removed: {item}")
                    except Exception as e:
                        print(f"  Error removing {item}: {e}")
            
            # Ensure __init__.py exists
            init_file = os.path.join(migrations_dir, '__init__.py')
            if not os.path.exists(init_file):
                with open(init_file, 'w') as f:
                    f.write("")
                print("  Created: __init__.py")
    
    print("\n✅ Reset complete. Now run these commands:")
    print("\n1. Create new migrations:")
    print("   python manage.py makemigrations")
    print("\n2. Apply migrations:")
    print("   python manage.py migrate")
    print("\n3. Create a superuser (if needed):")
    print("   python manage.py createsuperuser")
    print("\n4. If you need to restore your data from backup:")
    print(f"   copy {backup_file} db.sqlite3")
    print("   python manage.py migrate")

if __name__ == '__main__':
    confirm = input("Are you sure you want to continue? This will delete your database and migrations! (y/n): ")
    if confirm.lower() == 'y':
        reset_project()
    else:
        print("Operation cancelled.")
        sys.exit(0)
