"""
Script to create all missing database tables directly using SQL
"""
import sqlite3
import os

db_path = 'db.sqlite3'

if not os.path.exists(db_path):
    print("Creating new database...")

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

print("\n" + "="*60)
print("CREATING ALL REQUIRED TABLES")
print("="*60 + "\n")

# Create users_userprofile table
cursor.execute('''
CREATE TABLE IF NOT EXISTS users_userprofile (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    bio TEXT NOT NULL,
    location VARCHAR(100) NOT NULL,
    profile_picture VARCHAR(200) NOT NULL,
    created_at DATETIME NOT NULL,
    updated_at DATETIME NOT NULL,
    user_id INTEGER NOT NULL UNIQUE REFERENCES auth_user(id) ON DELETE CASCADE
)
''')
print("✓ Created users_userprofile table")

# Create users_skill table
cursor.execute('''
CREATE TABLE IF NOT EXISTS users_skill (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(100) NOT NULL UNIQUE,
    category VARCHAR(50) NOT NULL,
    description TEXT NOT NULL
)
''')
print("✓ Created users_skill table")

# Create users_userprofile_skills_to_learn table
cursor.execute('''
CREATE TABLE IF NOT EXISTS users_userprofile_skills_to_learn (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    userprofile_id INTEGER NOT NULL REFERENCES users_userprofile(id) ON DELETE CASCADE,
    skill_id INTEGER NOT NULL REFERENCES users_skill(id) ON DELETE CASCADE,
    UNIQUE(userprofile_id, skill_id)
)
''')
print("✓ Created users_userprofile_skills_to_learn table")

# Create users_userprofile_skills_to_teach table
cursor.execute('''
CREATE TABLE IF NOT EXISTS users_userprofile_skills_to_teach (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    userprofile_id INTEGER NOT NULL REFERENCES users_userprofile(id) ON DELETE CASCADE,
    skill_id INTEGER NOT NULL REFERENCES users_skill(id) ON DELETE CASCADE,
    UNIQUE(userprofile_id, skill_id)
)
''')
print("✓ Created users_userprofile_skills_to_teach table")

# Create users_follow table
cursor.execute('''
CREATE TABLE IF NOT EXISTS users_follow (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at DATETIME NOT NULL,
    follower_id INTEGER NOT NULL REFERENCES auth_user(id) ON DELETE CASCADE,
    followed_id INTEGER NOT NULL REFERENCES auth_user(id) ON DELETE CASCADE,
    UNIQUE(follower_id, followed_id)
)
''')
print("✓ Created users_follow table")

# Create users_match table
cursor.execute('''
CREATE TABLE IF NOT EXISTS users_match (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    status VARCHAR(20) NOT NULL,
    message TEXT NOT NULL,
    created_at DATETIME NOT NULL,
    updated_at DATETIME NOT NULL,
    requester_id INTEGER NOT NULL REFERENCES auth_user(id) ON DELETE CASCADE,
    receiver_id INTEGER NOT NULL REFERENCES auth_user(id) ON DELETE CASCADE,
    UNIQUE(requester_id, receiver_id)
)
''')
print("✓ Created users_match table")

# Create users_conversation table
cursor.execute('''
CREATE TABLE IF NOT EXISTS users_conversation (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at DATETIME NOT NULL,
    updated_at DATETIME NOT NULL,
    participant1_id INTEGER NOT NULL REFERENCES auth_user(id) ON DELETE CASCADE,
    participant2_id INTEGER NOT NULL REFERENCES auth_user(id) ON DELETE CASCADE,
    UNIQUE(participant1_id, participant2_id)
)
''')
print("✓ Created users_conversation table")

# Create users_message table
cursor.execute('''
CREATE TABLE IF NOT EXISTS users_message (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    content TEXT NOT NULL,
    message_type VARCHAR(10) NOT NULL,
    attachment VARCHAR(100),
    is_read INTEGER NOT NULL,
    created_at DATETIME NOT NULL,
    conversation_id INTEGER NOT NULL REFERENCES users_conversation(id) ON DELETE CASCADE,
    sender_id INTEGER NOT NULL REFERENCES auth_user(id) ON DELETE CASCADE
)
''')
print("✓ Created users_message table")

# Create users_notification table
cursor.execute('''
CREATE TABLE IF NOT EXISTS users_notification (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    notification_type VARCHAR(20) NOT NULL,
    title VARCHAR(200) NOT NULL,
    message TEXT NOT NULL,
    link VARCHAR(200) NOT NULL,
    is_read INTEGER NOT NULL,
    created_at DATETIME NOT NULL,
    recipient_id INTEGER NOT NULL REFERENCES auth_user(id) ON DELETE CASCADE,
    sender_id INTEGER REFERENCES auth_user(id) ON DELETE CASCADE
)
''')
print("✓ Created users_notification table")

# Create index for notifications
cursor.execute('''
CREATE INDEX IF NOT EXISTS users_notif_recipie_1b64c4_idx 
ON users_notification(recipient_id, is_read, created_at)
''')
print("✓ Created notification index")

conn.commit()
conn.close()

print("\n" + "="*60)
print("✅ ALL TABLES CREATED SUCCESSFULLY!")
print("="*60 + "\n")
