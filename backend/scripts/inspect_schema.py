
import sqlite3
import os

db_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'edugrid.db')
print(f"Inspecting DB at: {db_path}")

try:
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    c.execute("PRAGMA table_info(subjects)")
    columns = c.fetchall()
    print("Columns in 'subjects' table:")
    found_elective = False
    for col in columns:
        print(col)
        if col[1] == 'is_elective':
            found_elective = True
            
    if found_elective:
        print("\n✅ 'is_elective' column FOUND.")
    else:
        print("\n❌ 'is_elective' column NOT FOUND.")
    
    conn.close()
except Exception as e:
    print(f"Error: {e}")
