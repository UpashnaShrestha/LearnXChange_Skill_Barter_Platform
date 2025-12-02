"""
Fix database integrity issues
"""
import sqlite3
import os

db_path = 'db.sqlite3'

if not os.path.exists(db_path):
    print("❌ Database file does not exist!")
    exit(1)

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

print("="*60)
print("FIXING DATABASE INTEGRITY ISSUES")
print("="*60)
print()

# Check if users_match table exists
cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='users_match';")
if cursor.fetchone():
    print("✓ Found users_match table")
    
    # Check current columns
    cursor.execute("PRAGMA table_info(users_match);")
    columns = cursor.fetchall()
    print("\nCurrent columns:")
    for col in columns:
        print(f"  - {col[1]} ({col[2]})")
    
    # Delete all rows from users_match table to avoid foreign key issues
    print("\n⚠️  Clearing users_match table to fix foreign key issues...")
    cursor.execute("DELETE FROM users_match;")
    conn.commit()
    print("✓ Cleared users_match table")
    
    # Reset the auto-increment counter
    cursor.execute("DELETE FROM sqlite_sequence WHERE name='users_match';")
    conn.commit()
    print("✓ Reset auto-increment counter")
else:
    print("⚠️  users_match table does not exist yet")

conn.close()

print()
print("="*60)
print("✅ DATABASE FIXED!")
print("="*60)
print()
print("Now run: python manage.py migrate")
