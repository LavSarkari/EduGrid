
import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'edugrid.db')

def inspect_subjects():
    print(f"Inspecting DB at: {DB_PATH}")
    if not os.path.exists(DB_PATH):
        print("Database file not found!")
        return

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    try:
        cursor.execute("PRAGMA table_info(subjects)")
        columns = cursor.fetchall()
        print("\nColumns in 'subjects' table:")
        found_is_elective = False
        for col in columns:
            cid, name, type, notnull, dflt_value, pk = col
            print(f"- {name} ({type})")
            if name == 'is_elective':
                found_is_elective = True
        
        if found_is_elective:
            print("\n✅ 'is_elective' column FOUND.")
        else:
            print("\n❌ 'is_elective' column MISSING!")
            
    except Exception as e:
        print(f"Error: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    inspect_subjects()
