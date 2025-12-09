
import sqlite3
import os

db_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'edugrid.db')
print(f"Checking Rooms at: {db_path}")

try:
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    
    c.execute("SELECT count(*) FROM rooms")
    count = c.fetchone()[0]
    print(f"Total Rooms: {count}")
    
    c.execute("SELECT code, capacity FROM rooms")
    rooms = c.fetchall()
    for r in rooms:
        print(f"  - {r[0]} (Cap: {r[1]})")

    conn.close()
except Exception as e:
    print(f"Error: {e}")
