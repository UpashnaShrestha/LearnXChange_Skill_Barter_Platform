"""
Database management utilities for Skill Barter
Includes backup, restore, and optimization functions
"""
import os
import subprocess
from datetime import datetime
from pathlib import Path


class DatabaseManager:
    """Manage database operations"""
    
    def __init__(self, db_name='skill_barter_db', db_user='skill_barter_user'):
        self.db_name = db_name
        self.db_user = db_user
        self.backup_dir = Path('backups')
        self.backup_dir.mkdir(exist_ok=True)
    
    def backup_postgresql(self):
        """Create a backup of PostgreSQL database"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        backup_file = self.backup_dir / f'{self.db_name}_backup_{timestamp}.sql'
        
        try:
            cmd = f'pg_dump -U {self.db_user} -d {self.db_name} -f {backup_file}'
            subprocess.run(cmd, shell=True, check=True)
            print(f'✓ Database backup created: {backup_file}')
            
            # Compress the backup
            compressed_file = f'{backup_file}.gz'
            subprocess.run(f'gzip {backup_file}', shell=True, check=True)
            print(f'✓ Backup compressed: {compressed_file}')
            
            return compressed_file
        except subprocess.CalledProcessError as e:
            print(f'✗ Backup failed: {e}')
            return None
    
    def restore_postgresql(self, backup_file):
        """Restore PostgreSQL database from backup"""
        try:
            # Decompress if needed
            if backup_file.endswith('.gz'):
                subprocess.run(f'gunzip {backup_file}', shell=True, check=True)
                backup_file = backup_file[:-3]
            
            cmd = f'psql -U {self.db_user} -d {self.db_name} -f {backup_file}'
            subprocess.run(cmd, shell=True, check=True)
            print(f'✓ Database restored from: {backup_file}')
            return True
        except subprocess.CalledProcessError as e:
            print(f'✗ Restore failed: {e}')
            return False
    
    def backup_sqlite(self):
        """Create a backup of SQLite database"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        backup_file = self.backup_dir / f'db_backup_{timestamp}.sqlite3'
        
        try:
            import shutil
            shutil.copy2('db.sqlite3', backup_file)
            print(f'✓ SQLite backup created: {backup_file}')
            return backup_file
        except Exception as e:
            print(f'✗ Backup failed: {e}')
            return None
    
    def cleanup_old_backups(self, keep_last=10):
        """Remove old backup files, keeping only the most recent ones"""
        backups = sorted(self.backup_dir.glob('*backup*'), key=os.path.getmtime, reverse=True)
        
        for backup in backups[keep_last:]:
            try:
                backup.unlink()
                print(f'✓ Removed old backup: {backup.name}')
            except Exception as e:
                print(f'✗ Failed to remove {backup.name}: {e}')


if __name__ == '__main__':
    import sys
    
    manager = DatabaseManager()
    
    if len(sys.argv) < 2:
        print('Usage: python manage_db.py [backup|restore|cleanup]')
        sys.exit(1)
    
    command = sys.argv[1]
    
    if command == 'backup':
        # Try PostgreSQL first, fall back to SQLite
        try:
            manager.backup_postgresql()
        except:
            manager.backup_sqlite()
    
    elif command == 'restore' and len(sys.argv) > 2:
        backup_file = sys.argv[2]
        manager.restore_postgresql(backup_file)
    
    elif command == 'cleanup':
        manager.cleanup_old_backups()
    
    else:
        print('Invalid command or missing arguments')
