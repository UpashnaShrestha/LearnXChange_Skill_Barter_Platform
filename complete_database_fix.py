"""
Complete Database Fix Script
Fixes all database issues automatically
"""
import sqlite3
import os
import sys

db_path = 'db.sqlite3'

print("="*70)
print("COMPLETE DATABASE FIX")
print("="*70)
print()

if not os.path.exists(db_path):
    print("❌ Database file does not exist!")
    print("   Creating new database...")
    print("   Run: python manage.py migrate")
    exit(1)

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

fixes_applied = 0

# Fix 1: Check and fix users_match table
print("FIX 1: Checking users_match table...")
cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='users_match';")
if cursor.fetchone():
    # Check columns
    cursor.execute("PRAGMA table_info(users_match);")
    columns = {col[1]: col for col in cursor.fetchall()}
    
    if 'requester_id' in columns:
        print("  ⚠️  Found old column 'requester_id'")
        print("  🔧 Clearing table to allow migration...")
        cursor.execute("DELETE FROM users_match;")
        cursor.execute("DELETE FROM sqlite_sequence WHERE name='users_match';")
        conn.commit()
        print("  ✓ Cleared users_match table")
        fixes_applied += 1
    else:
        print("  ✓ Column structure is correct")
    
    # Check for invalid foreign keys
    cursor.execute("""
        SELECT COUNT(*) FROM users_match 
        WHERE sender_id NOT IN (SELECT id FROM auth_user)
           OR receiver_id NOT IN (SELECT id FROM auth_user)
    """)
    invalid_count = cursor.fetchone()[0]
    
    if invalid_count > 0:
        print(f"  ⚠️  Found {invalid_count} rows with invalid foreign keys")
        print("  🔧 Removing invalid rows...")
        cursor.execute("""
            DELETE FROM users_match 
            WHERE sender_id NOT IN (SELECT id FROM auth_user)
               OR receiver_id NOT IN (SELECT id FROM auth_user)
        """)
        conn.commit()
        print(f"  ✓ Removed {invalid_count} invalid rows")
        fixes_applied += 1
    else:
        print("  ✓ No invalid foreign keys")
else:
    print("  ℹ️  Table doesn't exist yet (will be created by migration)")

print()

# Fix 2: Check users_userprofile for latitude/longitude
print("FIX 2: Checking users_userprofile columns...")
cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='users_userprofile';")
if cursor.fetchone():
    cursor.execute("PRAGMA table_info(users_userprofile);")
    columns = {col[1]: col for col in cursor.fetchall()}
    
    if 'latitude' not in columns or 'longitude' not in columns:
        print("  ⚠️  Missing latitude/longitude columns")
        print("  ℹ️  These will be added by migration")
    else:
        print("  ✓ Latitude and longitude columns exist")
else:
    print("  ℹ️  Table doesn't exist yet (will be created by migration)")

print()

# Fix 3: Clean up orphaned records
print("FIX 3: Cleaning orphaned records...")

# Check users_userprofile
cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='users_userprofile';")
if cursor.fetchone():
    cursor.execute("""
        SELECT COUNT(*) FROM users_userprofile 
        WHERE user_id NOT IN (SELECT id FROM auth_user)
    """)
    orphaned = cursor.fetchone()[0]
    
    if orphaned > 0:
        print(f"  ⚠️  Found {orphaned} orphaned user profiles")
        print("  🔧 Removing orphaned profiles...")
        cursor.execute("""
            DELETE FROM users_userprofile 
            WHERE user_id NOT IN (SELECT id FROM auth_user)
        """)
        conn.commit()
        print(f"  ✓ Removed {orphaned} orphaned profiles")
        fixes_applied += 1
    else:
        print("  ✓ No orphaned user profiles")

# Check users_follow
cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='users_follow';")
if cursor.fetchone():
    cursor.execute("""
        SELECT COUNT(*) FROM users_follow 
        WHERE follower_id NOT IN (SELECT id FROM auth_user)
           OR followed_id NOT IN (SELECT id FROM auth_user)
    """)
    orphaned = cursor.fetchone()[0]
    
    if orphaned > 0:
        print(f"  ⚠️  Found {orphaned} orphaned follow relationships")
        print("  🔧 Removing orphaned follows...")
        cursor.execute("""
            DELETE FROM users_follow 
            WHERE follower_id NOT IN (SELECT id FROM auth_user)
               OR followed_id NOT IN (SELECT id FROM auth_user)
        """)
        conn.commit()
        print(f"  ✓ Removed {orphaned} orphaned follows")
        fixes_applied += 1
    else:
        print("  ✓ No orphaned follow relationships")

# Check users_notification
cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='users_notification';")
if cursor.fetchone():
    cursor.execute("""
        SELECT COUNT(*) FROM users_notification 
        WHERE recipient_id NOT IN (SELECT id FROM auth_user)
    """)
    orphaned = cursor.fetchone()[0]
    
    if orphaned > 0:
        print(f"  ⚠️  Found {orphaned} orphaned notifications")
        print("  🔧 Removing orphaned notifications...")
        cursor.execute("""
            DELETE FROM users_notification 
            WHERE recipient_id NOT IN (SELECT id FROM auth_user)
        """)
        conn.commit()
        print(f"  ✓ Removed {orphaned} orphaned notifications")
        fixes_applied += 1
    else:
        print("  ✓ No orphaned notifications")

print()

# Fix 4: Vacuum database
print("FIX 4: Optimizing database...")
cursor.execute("VACUUM;")
print("  ✓ Database optimized")

conn.close()

print()
print("="*70)
print("SUMMARY")
print("="*70)
print()

if fixes_applied > 0:
    print(f"✅ Applied {fixes_applied} fixes to the database")
    print()
    print("NEXT STEPS:")
    print("1. Run migrations: python manage.py migrate")
    print("2. Start server: python manage.py runserver")
else:
    print("✅ No fixes needed! Database is clean.")
    print()
    print("NEXT STEPS:")
    print("1. Run migrations: python manage.py migrate")
    print("2. Start server: python manage.py runserver")

print()
