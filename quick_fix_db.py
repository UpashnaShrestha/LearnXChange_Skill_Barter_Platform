import sqlite3

conn = sqlite3.connect('db.sqlite3')
cursor = conn.cursor()

# Check current structure
cursor.execute("PRAGMA table_info(users_match);")
cols = cursor.fetchall()
print("Current columns:", [c[1] for c in cols])

# If requester_id exists, rename it
if any(c[1] == 'requester_id' for c in cols):
    print("Renaming requester_id to sender_id...")
    
    # Get all data
    cursor.execute("SELECT * FROM users_match")
    data = cursor.fetchall()
    
    # Drop and recreate
    cursor.execute("DROP TABLE users_match")
    cursor.execute("""
        CREATE TABLE users_match (
            id INTEGER PRIMARY KEY,
            sender_id INTEGER NOT NULL,
            receiver_id INTEGER NOT NULL,
            status VARCHAR(20) DEFAULT 'pending',
            message TEXT,
            created_at DATETIME,
            updated_at DATETIME,
            UNIQUE(sender_id, receiver_id)
        )
    """)
    
    # Insert data back
    for row in data:
        cursor.execute("INSERT INTO users_match VALUES (?,?,?,?,?,?,?)", row)
    
    conn.commit()
    print("Done!")
else:
    print("Already has sender_id")

conn.close()
