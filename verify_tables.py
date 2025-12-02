import sqlite3
import os

db_path = 'db.sqlite3'

if not os.path.exists(db_path):
    print("❌ Database file does not exist!")
    exit(1)

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

print("\n" + "="*60)
print("CHECKING ALL REQUIRED TABLES")
print("="*60 + "\n")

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

cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name;")
existing_tables = [row[0] for row in cursor.fetchall()]

all_good = True
for table, description in required_tables.items():
    if table in existing_tables:
        cursor.execute(f"SELECT COUNT(*) FROM {table}")
        count = cursor.fetchone()[0]
        print(f"✓ {table:45} {count:5} records - {description}")
    else:
        print(f"✗ {table:45} MISSING - {description}")
        all_good = False

conn.close()

print("\n" + "="*60)
if all_good:
    print("✅ ALL TABLES EXIST - DATABASE IS READY!")
else:
    print("❌ SOME TABLES ARE MISSING - NEED TO RUN MIGRATIONS")
print("="*60 + "\n")
