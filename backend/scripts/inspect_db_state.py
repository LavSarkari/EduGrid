
import sqlite3
import os

db_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'edugrid.db')
print(f"Inspecting DB State at: {db_path}")

try:
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    
    print("\n--- Batches ---")
    try:
        c.execute("SELECT * FROM batches")
        columns = [description[0] for description in c.description]
        print(f"Columns: {columns}")
        rows = c.fetchall()
        for r in rows:
            print(r)
    except Exception as e:
        print(f"Error reading batches: {e}")

    print("\n--- Users ---")
    # 'users' table or 'accounts_user'? Based on prev list_tables it was 'users'.
    # Checking if 'users' table works
    try:
        c.execute("SELECT id, email, role FROM users LIMIT 5")
        rows = c.fetchall()
        for r in rows:
            print(f"ID: {r[0]}, Email: {r[1]}, Role: {r[2]}")
    except Exception as e:
        print(f"Error reading 'users': {e}")
        # Try 'accounts_user' just in case
        try:
            c.execute("SELECT id, email FROM accounts_user LIMIT 5")
            rows = c.fetchall()
            for r in rows:
                print(f"ID: {r[0]}, Email: {r[1]} (accounts_user)")
        except:
             pass

    conn.close()
except Exception as e:
    print(f"Error: {e}")
