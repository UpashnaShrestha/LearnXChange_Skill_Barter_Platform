import sqlite3

# Connect to the database
conn = sqlite3.connect('db.sqlite3')
cursor = conn.cursor()

# Check the structure of users_match table
print("=== users_match table structure ===")
cursor.execute("PRAGMA table_info(users_match);")
columns = cursor.fetchall()
for col in columns:
    print(f"Column: {col[1]}, Type: {col[2]}")

print("\n=== Sample data from users_match ===")
cursor.execute("SELECT * FROM users_match LIMIT 5;")
rows = cursor.fetchall()
for row in rows:
    print(row)

conn.close()
