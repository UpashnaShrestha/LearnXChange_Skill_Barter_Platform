import sqlite3

# Connect to the database
conn = sqlite3.connect('db.sqlite3')
cursor = conn.cursor()

print("=== Checking current table structure ===")
cursor.execute("PRAGMA table_info(users_match);")
columns = cursor.fetchall()
for col in columns:
    print(f"Column: {col[1]}, Type: {col[2]}")

# Check if we need to rename the column
column_names = [col[1] for col in columns]

if 'requester_id' in column_names and 'sender_id' not in column_names:
    print("\n=== Renaming requester_id to sender_id ===")
    
    # SQLite doesn't support ALTER TABLE RENAME COLUMN directly in older versions
    # We need to recreate the table
    
    # Get the current table schema
    cursor.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name='users_match';")
    create_statement = cursor.fetchone()[0]
    print(f"Current schema:\n{create_statement}\n")
    
    # Create new table with correct column name
    cursor.execute("""
        CREATE TABLE users_match_new (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sender_id INTEGER NOT NULL REFERENCES auth_user(id),
            receiver_id INTEGER NOT NULL REFERENCES auth_user(id),
            status VARCHAR(20) NOT NULL DEFAULT 'pending',
            message TEXT,
            created_at DATETIME NOT NULL,
            updated_at DATETIME NOT NULL,
            UNIQUE(sender_id, receiver_id)
        );
    """)
    
    # Copy data from old table to new table
    cursor.execute("""
        INSERT INTO users_match_new (id, sender_id, receiver_id, status, message, created_at, updated_at)
        SELECT id, requester_id, receiver_id, status, message, created_at, updated_at
        FROM users_match;
    """)
    
    # Drop old table
    cursor.execute("DROP TABLE users_match;")
    
    # Rename new table to original name
    cursor.execute("ALTER TABLE users_match_new RENAME TO users_match;")
    
    # Recreate indexes
    cursor.execute("CREATE INDEX users_match_sender_id_idx ON users_match(sender_id);")
    cursor.execute("CREATE INDEX users_match_receiver_id_idx ON users_match(receiver_id);")
    cursor.execute("CREATE INDEX users_match_status_idx ON users_match(status);")
    
    conn.commit()
    print("✅ Column renamed successfully!")
    
    print("\n=== New table structure ===")
    cursor.execute("PRAGMA table_info(users_match);")
    columns = cursor.fetchall()
    for col in columns:
        print(f"Column: {col[1]}, Type: {col[2]}")
else:
    print("\n✅ Column already named correctly (sender_id exists)")

conn.close()
