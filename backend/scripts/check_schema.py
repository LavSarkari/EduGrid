
import sqlite3
import os

db_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'edugrid.db')
print(f"Checking Schema at: {db_path}")

try:
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    
    print("\n--- subjects Columns ---")
    c.execute("PRAGMA table_info(subjects)")
    rows = c.fetchall()
    for r in rows:
        print(r)
        
    conn.close()
except Exception as e:
    print(f"Error: {e}")
