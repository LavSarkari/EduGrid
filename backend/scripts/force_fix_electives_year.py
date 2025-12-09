
import sqlite3
import os

db_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'edugrid.db')
print(f"Force Fixing Electives to SEMESTER 7 at: {db_path}")

try:
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    
    # 501, 502, 503 are usually M.Tech or higher year electives, so Sem 7 (Year 4) makes sense.
    electives = [
        ('CSN-501', 1, 'Deep Learning'),
        ('CSN-502', 1, 'Natural Language Processing'),
        ('CSN-503', 1, 'Computer Vision'),
    ]

    for code, basket, name in electives:
        # Update semester to 7 and year to 4 so they appear in Year 4 timetable
        query = "UPDATE subjects SET is_elective=1, basket_id=?, code=?, semester=7, year=4 WHERE name=?"
        c.execute(query, (basket, code, name))
        if c.rowcount > 0:
            print(f"✅ Moved {name} to Sem 7 / Year 4 & marked Elective")
        else:
             print(f"⚠️ Could not find subject: {name}")

    conn.commit()
    conn.close()
    print("✅ Database successfully patched to Year 4!")

except Exception as e:
    print(f"Error: {e}")
