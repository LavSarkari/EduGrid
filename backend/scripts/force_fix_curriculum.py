
import sqlite3
import os

db_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'edugrid.db')
print(f"Checking Curriculum at: {db_path}")

try:
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    
    # Get IDs of our subjects
    subjects = {
        'Deep Learning': None,
        'Natural Language Processing': None,
        'Computer Vision': None
    }
    
    for name in subjects.keys():
        c.execute("SELECT id FROM subjects WHERE name=?", (name,))
        row = c.fetchone()
        if row:
            subjects[name] = row[0]
            print(f"Found {name} ID: {row[0]}")
        else:
            print(f"❌ Subject {name} not found in DB")

    # Check Curriculum entries
    print("\nCurrent Curriculum Entries:")
    for name, sid in subjects.items():
        if sid:
            c.execute("SELECT id, semester, year FROM curriculum WHERE subject_id=?", (sid,))
            rows = c.fetchall()
            if not rows:
                print(f"  {name}: No curriculum entry!")
            else:
                for row in rows:
                    print(f"  {name}: ID={row[0]}, Sem={row[1]}, Year={row[2]}")

    # FORCE UPDATE to Sem 7 / Year 4
    print("\nForce Updating to Sem 7 / Year 4...")
    for name, sid in subjects.items():
        if sid:
            c.execute("UPDATE curriculum SET semester=7, year=4 WHERE subject_id=?", (sid,))
            if c.rowcount > 0:
                print(f"✅ Updated {name} curriculum to Sem 7 / Year 4")
            else:
                # Insert if missing (Assuming Course ID 1 - B.Tech CSE)
                print(f"⚠️ Inserting new curriculum for {name}")
                # We need course_id. Assuming 1.
                c.execute("INSERT INTO curriculum (subject_id, semester, year, course_id, credits, is_core, created_at, updated_at) VALUES (?, 7, 4, 1, 3, 0, datetime('now'), datetime('now'))", (sid,))
                print(f"✅ Inserted {name}")

    conn.commit()
    conn.close()
    print("\n✅ Curriculum Fixed!")

except Exception as e:
    print(f"Error: {e}")
