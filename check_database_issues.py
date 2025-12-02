"""
Comprehensive Database Issue Checker and Fixer
"""
import sqlite3
import os

db_path = 'db.sqlite3'

print("="*70)
print("COMPREHENSIVE DATABASE ANALYSIS")
print("="*70)
print()

if not os.path.exists(db_path):
    print("❌ Database file does not exist!")
    print("   Run: python manage.py migrate")
    exit(1)

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Get all tables
cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name;")
all_tables = [row[0] for row in cursor.fetchall()]

print(f"✓ Found {len(all_tables)} tables in database\n")

# Required tables for Skill Barter
required_tables = {
    'auth_user': 'Django User table',
    'users_skill': 'Skills table',
    'users_userprofile': 'User profiles table',
    'users_userprofile_skills_to_learn': 'Skills to learn (M2M)',
    'users_userprofile_skills_to_teach': 'Skills to teach (M2M)',
    'users_follow': 'Follow relationships',
    'users_match': 'Match requests',
    'users_conversation': 'Conversations',
    'users_message': 'Messages',
    'users_notification': 'Notifications',
}

issues_found = []
fixes_applied = []

# Check 1: Missing Tables
print("CHECK 1: Required Tables")
print("-" * 70)
missing_tables = []
for table, description in required_tables.items():
    if table in all_tables:
        cursor.execute(f"SELECT COUNT(*) FROM {table}")
        count = cursor.fetchone()[0]
        print(f"  ✓ {table:45} {count:5} records")
    else:
        print(f"  ✗ {table:45} MISSING")
        missing_tables.append(table)
        issues_found.append(f"Missing table: {table}")

if missing_tables:
    print(f"\n⚠️  {len(missing_tables)} tables are missing!")
    issues_found.append("Run: python manage.py migrate")
print()

# Check 2: users_userprofile columns
print("CHECK 2: UserProfile Table Structure")
print("-" * 70)
if 'users_userprofile' in all_tables:
    cursor.execute("PRAGMA table_info(users_userprofile);")
    columns = {col[1]: col[2] for col in cursor.fetchall()}
    
    required_columns = {
        'id': 'INTEGER',
        'user_id': 'INTEGER',
        'bio': 'TEXT',
        'location': 'VARCHAR',
        'latitude': 'DECIMAL',
        'longitude': 'DECIMAL',
        'profile_picture': 'VARCHAR',
        'created_at': 'DATETIME',
        'updated_at': 'DATETIME',
    }
    
    for col_name, col_type in required_columns.items():
        if col_name in columns:
            print(f"  ✓ {col_name:20} ({columns[col_name]})")
        else:
            print(f"  ✗ {col_name:20} MISSING")
            issues_found.append(f"Missing column: users_userprofile.{col_name}")
    
    if 'latitude' not in columns or 'longitude' not in columns:
        print("\n⚠️  Location columns missing! Run migrations.")
        issues_found.append("Run: python manage.py migrate")
print()

# Check 3: users_match table structure
print("CHECK 3: Match Table Structure")
print("-" * 70)
if 'users_match' in all_tables:
    cursor.execute("PRAGMA table_info(users_match);")
    columns = {col[1]: col[2] for col in cursor.fetchall()}
    
    print("  Current columns:")
    for col_name, col_type in columns.items():
        print(f"    - {col_name:20} ({col_type})")
    
    # Check for old column name
    if 'requester_id' in columns:
        print("\n  ✗ OLD COLUMN NAME: 'requester_id' should be 'sender_id'")
        issues_found.append("Match table has old column name 'requester_id'")
        
        # Check if there's data
        cursor.execute("SELECT COUNT(*) FROM users_match")
        count = cursor.fetchone()[0]
        if count > 0:
            print(f"  ⚠️  Table has {count} rows with old schema")
            issues_found.append(f"Match table has {count} rows that need migration")
    
    if 'sender_id' in columns:
        print("  ✓ Correct column name: 'sender_id'")
    
    if 'receiver_id' in columns:
        print("  ✓ Correct column name: 'receiver_id'")
print()

# Check 4: Foreign Key Integrity
print("CHECK 4: Foreign Key Integrity")
print("-" * 70)
if 'users_match' in all_tables:
    # Check for invalid foreign keys
    cursor.execute("""
        SELECT id, sender_id, receiver_id 
        FROM users_match 
        WHERE sender_id NOT IN (SELECT id FROM auth_user)
           OR receiver_id NOT IN (SELECT id FROM auth_user)
    """)
    invalid_fks = cursor.fetchall()
    
    if invalid_fks:
        print(f"  ✗ Found {len(invalid_fks)} rows with invalid foreign keys:")
        for row in invalid_fks:
            print(f"    - Match ID {row[0]}: sender={row[1]}, receiver={row[2]}")
        issues_found.append(f"{len(invalid_fks)} rows with invalid foreign keys in users_match")
        
        # Offer to fix
        print("\n  🔧 Cleaning invalid rows...")
        cursor.execute("""
            DELETE FROM users_match 
            WHERE sender_id NOT IN (SELECT id FROM auth_user)
               OR receiver_id NOT IN (SELECT id FROM auth_user)
        """)
        conn.commit()
        print(f"  ✓ Removed {len(invalid_fks)} invalid rows")
        fixes_applied.append(f"Removed {len(invalid_fks)} invalid foreign key rows from users_match")
    else:
        print("  ✓ All foreign keys are valid")
print()

# Check 5: Migration Status
print("CHECK 5: Migration Files")
print("-" * 70)
migration_dir = 'users/migrations'
if os.path.exists(migration_dir):
    migrations = [f for f in os.listdir(migration_dir) if f.endswith('.py') and f != '__init__.py']
    migrations.sort()
    print(f"  Found {len(migrations)} migration files:")
    for mig in migrations:
        print(f"    - {mig}")
else:
    print("  ✗ Migration directory not found")
    issues_found.append("Migration directory missing")
print()

# Summary
print("="*70)
print("SUMMARY")
print("="*70)
print()

if issues_found:
    print(f"⚠️  Found {len(issues_found)} issues:")
    for i, issue in enumerate(issues_found, 1):
        print(f"  {i}. {issue}")
    print()
else:
    print("✅ No issues found! Database is healthy.")
    print()

if fixes_applied:
    print(f"🔧 Applied {len(fixes_applied)} fixes:")
    for i, fix in enumerate(fixes_applied, 1):
        print(f"  {i}. {fix}")
    print()

# Recommendations
print("="*70)
print("RECOMMENDED ACTIONS")
print("="*70)
print()

if missing_tables or 'latitude' not in columns or 'longitude' not in columns:
    print("1. Run migrations:")
    print("   python manage.py migrate")
    print()

if 'requester_id' in columns if 'users_match' in all_tables else False:
    print("2. Clear users_match table and run migrations:")
    print("   python fix_database.py")
    print("   python manage.py migrate")
    print()

if not issues_found and not fixes_applied:
    print("✅ Database is ready! You can start the server:")
    print("   python manage.py runserver")
    print()

conn.close()
