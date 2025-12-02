import sqlite3
import os

db_path = 'db.sqlite3'

if not os.path.exists(db_path):
    print(f"Database not found at {db_path}")
    exit(1)

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

print("=== Current users_match table structure ===")
cursor.execute("PRAGMA table_info(users_match);")
columns = cursor.fetchall()
column_names = [col[1] for col in columns]

for col in columns:
    print(f"  {col[1]}: {col[2]}")

# Check if requester_id exists
if 'requester_id' in column_names:
    print("\n⚠️  Found 'requester_id' column - needs to be renamed to 'sender_id'")
    print("Creating backup and renaming...")
    
    # Backup existing data
    cursor.execute("SELECT * FROM users_match;")
    backup_data = cursor.fetchall()
    print(f"Backed up {len(backup_data)} rows")
    
    # Drop and recreate table with correct schema
    cursor.execute("DROP TABLE IF EXISTS users_match;")
    
    cursor.execute("""
        CREATE TABLE users_match (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sender_id INTEGER NOT NULL,
            receiver_id INTEGER NOT NULL,
            status VARCHAR(20) NOT NULL DEFAULT 'pending',
            message TEXT NOT NULL,
            created_at DATETIME NOT NULL,
            updated_at DATETIME NOT NULL,
            FOREIGN KEY (sender_id) REFERENCES auth_user(id) ON DELETE CASCADE,
            FOREIGN KEY (receiver_id) REFERENCES auth_user(id) ON DELETE CASCADE,
            UNIQUE (sender_id, receiver_id)
        );
    """)
    
    # Restore data
    for row in backup_data:
        cursor.execute("""
            INSERT INTO users_match (id, sender_id, receiver_id, status, message, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?);
        """, row)
    
    # Create indexes
    cursor.execute("CREATE INDEX idx_match_sender ON users_match(sender_id);")
    cursor.execute("CREATE INDEX idx_match_receiver ON users_match(receiver_id);")
    cursor.execute("CREATE INDEX idx_match_status ON users_match(status);")
    
    conn.commit()
    print("✅ Table recreated with 'sender_id' column")
    
elif 'sender_id' in column_names:
    print("\n✅ Table already has 'sender_id' column - no changes needed")
else:
    print("\n❌ Neither 'requester_id' nor 'sender_id' found!")

print("\n=== Final table structure ===")
cursor.execute("PRAGMA table_info(users_match);")
for col in cursor.fetchall():
    print(f"  {col[1]}: {col[2]}")

conn.close()
print("\n✅ Done!")
