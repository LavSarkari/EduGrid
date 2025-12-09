
import sqlite3
import os

db_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'edugrid.db')
print(f"Listing Tables at: {db_path}")

try:
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    c.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = c.fetchall()
    for t in tables:
        print(t[0])
    conn.close()
except Exception as e:
    print(f"Error: {e}")
