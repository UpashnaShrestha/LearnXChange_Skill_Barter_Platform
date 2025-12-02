"""
Script to check and fix the users_skill table structure
"""
import sqlite3

conn = sqlite3.connect('db.sqlite3')
cursor = conn.cursor()

print("\n" + "="*60)
print("CHECKING users_skill TABLE STRUCTURE")
print("="*60 + "\n")

# Check current structure
cursor.execute("PRAGMA table_info(users_skill)")
columns = cursor.fetchall()

print("Current columns:")
for col in columns:
    print(f"  {col[1]:20} {col[2]:15}")

# Check if category column exists
has_category = any(col[1] == 'category' for col in columns)

if not has_category:
    print("\n❌ 'category' column is MISSING!")
    print("Fixing table structure...")
    
    # Drop and recreate table with correct structure
    cursor.execute("DROP TABLE IF EXISTS users_skill")
    
    cursor.execute('''
    CREATE TABLE users_skill (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name VARCHAR(100) NOT NULL UNIQUE,
        category VARCHAR(50) NOT NULL,
        description TEXT NOT NULL
    )
    ''')
    
    print("✓ Table recreated with 'category' column")
else:
    print("\n✓ 'category' column exists")

conn.commit()
conn.close()

print("\n" + "="*60)
print("✅ users_skill TABLE STRUCTURE FIXED!")
print("="*60 + "\n")
