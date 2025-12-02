import sqlite3

conn = sqlite3.connect('db.sqlite3')
cursor = conn.cursor()

print("\n" + "="*60)
print("DATABASE TABLES")
print("="*60)

cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name;")
tables = cursor.fetchall()

expected_tables = [
    'auth_user',
    'users_skill',
    'users_userprofile',
    'users_userprofile_skills_to_learn',
    'users_userprofile_skills_to_teach',
    'users_follow',
    'users_match',
    'users_conversation',
    'users_message',
    'users_notification',
]

print("\nExpected Tables:")
for table in expected_tables:
    found = any(t[0] == table for t in tables)
    status = "✓" if found else "✗"
    print(f"{status} {table}")

print("\n" + "="*60)
print("ALL TABLES IN DATABASE")
print("="*60)
for table in tables:
    cursor.execute(f"SELECT COUNT(*) FROM {table[0]}")
    count = cursor.fetchone()[0]
    print(f"  {table[0]:40} - {count} records")

print("\n" + "="*60)
print("SKILL TABLE DETAILS")
print("="*60)
cursor.execute("PRAGMA table_info(users_skill)")
columns = cursor.fetchall()
for col in columns:
    print(f"  {col[1]:20} {col[2]:15} {'NOT NULL' if col[3] else ''}")

conn.close()

print("\n✅ Database verification complete!\n")
