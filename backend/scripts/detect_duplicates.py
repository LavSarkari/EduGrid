
import sqlite3
import os

db_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'edugrid.db')
print(f"Checking for Duplicate Subjects at: {db_path}")

try:
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    
    c.execute("SELECT name, COUNT(*) c FROM subjects GROUP BY name HAVING c > 1")
    dupes = c.fetchall()
    
    if not dupes:
        print("✅ No duplicate subject names found.")
    else:
        print(f"⚠️  Found {len(dupes)} duplicates!")
        for name, count in dupes:
            print(f"   - {name}: {count} copies")
            c.execute("SELECT id, is_elective, basket_id FROM subjects WHERE name=?", (name,))
            ids = c.fetchall()
            for row in ids:
                print(f"     ID: {row[0]} | Elective: {row[1]} | Basket: {row[2]}")
                
            # Check which one is in Curriculum
            print("     [Curriculum Usage]:")
            for row in ids:
                sid = row[0]
                c.execute("SELECT COUNT(*) FROM curriculum WHERE subject_id=?", (sid,))
                curr_count = c.fetchone()[0]
                print(f"       ID {sid} -> {curr_count} entries")

            # Check which one has Faculty
            print("     [Faculty Usage]:")
            for row in ids:
                sid = row[0]
                c.execute("SELECT COUNT(*) FROM faculty_subjects WHERE subject_id=?", (sid,))
                fac_count = c.fetchone()[0]
                print(f"       ID {sid} -> {fac_count} faculty assigned")

    conn.close()

except Exception as e:
    print(f"Error: {e}")
