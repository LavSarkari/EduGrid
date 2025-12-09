
import sqlite3
import os

db_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'edugrid.db')
print(f"Force Fixing Electives (Direct SQLite) at: {db_path}")

try:
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    
    electives = [
        ('CSN-501', 1, 'Deep Learning'),
        ('CSN-502', 1, 'Natural Language Processing'),
        ('CSN-503', 1, 'Computer Vision'),
    ]
    
    # Check if basket_id column exists (sanity check)
    c.execute("PRAGMA table_info(subjects)")
    columns = [r[1] for r in c.fetchall()]
    if 'is_elective' not in columns or 'basket_id' not in columns:
        print(f"❌ Critical: Columns missing in SQLite! Schema: {columns}")
        conn.close()
        exit(1)

    print("✅ Schema columns confirmed.")

    for code, basket, name in electives:
        # Update using name
        query = "UPDATE subjects SET is_elective=1, basket_id=?, code=? WHERE name=?"
        c.execute(query, (basket, code, name))
        if c.rowcount > 0:
            print(f"✅ Updated {name}")
        else:
             print(f"⚠️ Could not find subject: {name}")

    conn.commit()
    conn.close()
    print("✅ Database successfully patched!")

except Exception as e:
    print(f"Error: {e}")
