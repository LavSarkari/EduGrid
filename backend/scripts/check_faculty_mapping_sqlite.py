
import sqlite3
import os

db_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'edugrid.db')
print(f"Checking Faculty Mappings (SQLite) at: {db_path}")

try:
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    
    electives = ['Deep Learning', 'Natural Language Processing', 'Computer Vision']
    
    # Get a fallback faculty ID
    c.execute("SELECT id, user_id FROM faculty LIMIT 1")
    fac = c.fetchone()
    if not fac:
        print("❌ Critical: No Faculty found in DB!")
        conn.close()
        exit(1)
    faculty_id = fac[0]
    print(f"Fallback Faculty ID: {faculty_id}")

    for name in electives:
        # Get Subject ID
        c.execute("SELECT id FROM subjects WHERE name=?", (name,))
        row = c.fetchone()
        if not row:
            print(f"❌ Subject {name} not found in DB")
            continue
        
        subject_id = row[0]
        
        # Check mapping
        c.execute("SELECT id FROM faculty_subjects WHERE subject_id=?", (subject_id,))
        mapping = c.fetchone()
        
        if mapping:
            print(f"✅ {name}: Has Faculty Assigned.")
        else:
            print(f"❌ {name}: NO FACULTY! Auto-assigning...")
            c.execute("INSERT INTO faculty_subjects (faculty_id, subject_id, created_at) VALUES (?, ?, datetime('now'))", (faculty_id, subject_id))
            print(f"   🛠️  Assigned to Faculty ID {faculty_id}")

    conn.commit()
    conn.close()
    print("✅ Mappings Checked/Fixed!")

except Exception as e:
    print(f"Error: {e}")
