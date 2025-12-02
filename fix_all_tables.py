"""
Script to fix all database table structures to match Django models
"""
import sqlite3

conn = sqlite3.connect('db.sqlite3')
cursor = conn.cursor()

print("\n" + "="*60)
print("FIXING ALL DATABASE TABLES")
print("="*60 + "\n")

# Drop all users_ tables to recreate them correctly
tables_to_drop = [
    'users_userprofile_skills_to_learn',
    'users_userprofile_skills_to_teach',
    'users_message',
    'users_notification',
    'users_conversation',
    'users_match',
    'users_follow',
    'users_userprofile',
    'users_skill'
]

for table in tables_to_drop:
    cursor.execute(f"DROP TABLE IF EXISTS {table}")
    print(f"✓ Dropped {table}")

print("\nRecreating tables with correct structure...\n")

# Create users_skill table
cursor.execute('''
CREATE TABLE users_skill (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(100) NOT NULL UNIQUE,
    category VARCHAR(50) NOT NULL,
    description TEXT NOT NULL
)
''')
print("✓ Created users_skill")

# Create users_userprofile table
cursor.execute('''
CREATE TABLE users_userprofile (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    bio TEXT NOT NULL,
    location VARCHAR(100) NOT NULL,
    profile_picture VARCHAR(200) NOT NULL,
    created_at DATETIME NOT NULL,
    updated_at DATETIME NOT NULL,
    user_id INTEGER NOT NULL UNIQUE REFERENCES auth_user(id) ON DELETE CASCADE
)
''')
print("✓ Created users_userprofile")

# Create users_userprofile_skills_to_learn table
cursor.execute('''
CREATE TABLE users_userprofile_skills_to_learn (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    userprofile_id INTEGER NOT NULL REFERENCES users_userprofile(id) ON DELETE CASCADE,
    skill_id INTEGER NOT NULL REFERENCES users_skill(id) ON DELETE CASCADE,
    UNIQUE(userprofile_id, skill_id)
)
''')
print("✓ Created users_userprofile_skills_to_learn")

# Create users_userprofile_skills_to_teach table
cursor.execute('''
CREATE TABLE users_userprofile_skills_to_teach (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    userprofile_id INTEGER NOT NULL REFERENCES users_userprofile(id) ON DELETE CASCADE,
    skill_id INTEGER NOT NULL REFERENCES users_skill(id) ON DELETE CASCADE,
    UNIQUE(userprofile_id, skill_id)
)
''')
print("✓ Created users_userprofile_skills_to_teach")

# Create users_follow table
cursor.execute('''
CREATE TABLE users_follow (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at DATETIME NOT NULL,
    follower_id INTEGER NOT NULL REFERENCES auth_user(id) ON DELETE CASCADE,
    followed_id INTEGER NOT NULL REFERENCES auth_user(id) ON DELETE CASCADE,
    UNIQUE(follower_id, followed_id)
)
''')
print("✓ Created users_follow")

# Create users_match table
cursor.execute('''
CREATE TABLE users_match (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    status VARCHAR(20) NOT NULL,
    message TEXT NOT NULL,
    created_at DATETIME NOT NULL,
    updated_at DATETIME NOT NULL,
    sender_id INTEGER NOT NULL REFERENCES auth_user(id) ON DELETE CASCADE,
    receiver_id INTEGER NOT NULL REFERENCES auth_user(id) ON DELETE CASCADE,
    UNIQUE(sender_id, receiver_id)
)
''')
print("✓ Created users_match")

# Create users_conversation table
cursor.execute('''
CREATE TABLE users_conversation (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at DATETIME NOT NULL,
    updated_at DATETIME NOT NULL,
    participant1_id INTEGER NOT NULL REFERENCES auth_user(id) ON DELETE CASCADE,
    participant2_id INTEGER NOT NULL REFERENCES auth_user(id) ON DELETE CASCADE,
    UNIQUE(participant1_id, participant2_id)
)
''')
print("✓ Created users_conversation")

# Create users_message table
cursor.execute('''
CREATE TABLE users_message (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    content TEXT NOT NULL,
    message_type VARCHAR(10) NOT NULL DEFAULT 'text',
    attachment VARCHAR(100),
    is_read INTEGER NOT NULL DEFAULT 0,
    created_at DATETIME NOT NULL,
    conversation_id INTEGER NOT NULL REFERENCES users_conversation(id) ON DELETE CASCADE,
    sender_id INTEGER NOT NULL REFERENCES auth_user(id) ON DELETE CASCADE
)
''')
print("✓ Created users_message")

# Create users_notification table
cursor.execute('''
CREATE TABLE users_notification (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    notification_type VARCHAR(20) NOT NULL DEFAULT 'system',
    title VARCHAR(200) NOT NULL,
    message TEXT NOT NULL,
    link VARCHAR(200) NOT NULL,
    is_read INTEGER NOT NULL DEFAULT 0,
    created_at DATETIME NOT NULL,
    recipient_id INTEGER NOT NULL REFERENCES auth_user(id) ON DELETE CASCADE,
    sender_id INTEGER REFERENCES auth_user(id) ON DELETE CASCADE
)
''')
print("✓ Created users_notification")

# Create index for notifications
cursor.execute('''
CREATE INDEX users_notif_recipie_1b64c4_idx 
ON users_notification(recipient_id, is_read, created_at)
''')
print("✓ Created notification index")

conn.commit()
conn.close()

print("\n" + "="*60)
print("✅ ALL TABLES FIXED AND RECREATED!")
print("="*60)
print("\nNext step: Run 'python manage.py populate_skills' to add skills\n")
