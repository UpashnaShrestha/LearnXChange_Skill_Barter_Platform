import os
import shutil
from datetime import datetime

def backup_database():
    # Define paths
    db_path = os.path.join(os.path.dirname(__file__), 'db.sqlite3')
    backup_dir = os.path.join(os.path.dirname(__file__), 'database_backups')
    
    # Create backup directory if it doesn't exist
    os.makedirs(backup_dir, exist_ok=True)
    
    # Create timestamp
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    backup_file = os.path.join(backup_dir, f'db_backup_{timestamp}.sqlite3')
    
    try:
        # Copy the database file
        shutil.copy2(db_path, backup_file)
        print(f'✅ Database backed up successfully to: {backup_file}')
        return True
    except Exception as e:
        print(f'❌ Error creating backup: {str(e)}')
        return False

if __name__ == '__main__':
    backup_database()
