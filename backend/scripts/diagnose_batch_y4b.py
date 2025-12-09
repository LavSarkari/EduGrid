
import sqlite3
import os

db_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'edugrid.db')

def diagnose():
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    
    # 1. Find Batch Y4-B
    # Selecting batch based on timetable or name
    c.execute("SELECT id, code, course_id, year FROM batches WHERE code LIKE '%Y4-B%' OR code LIKE '%Option%'")
    batch = c.fetchone()
    
    if not batch:
        # Fallback to latest timetable's batch
        c.execute("SELECT batch_id FROM timetables ORDER BY created_at DESC LIMIT 1")
        bid = c.fetchone()[0]
        c.execute("SELECT id, code, course_id, year FROM batches WHERE id=?", (bid,))
        batch = c.fetchone()
        
    print(f"Diagnosing Batch: {batch[1]} (ID: {batch[0]}, Course: {batch[2]})")
    bid = batch[0]
    cid = batch[2]
    year = batch[3]
    sem = 7 # Hardcode sem 7 as we lack column
    
    # 2. Check Curriculum for this Batch
    print("\n--- Curriculum (Electives) ---")
    query = """
    SELECT s.name, c.is_core, s.is_elective, s.basket_id
    FROM curriculum c
    JOIN subjects s ON c.subject_id = s.id
    WHERE c.course_id = ? AND c.year = ? AND c.semester = ?
    """
    c.execute(query, (cid, year, sem))
    rows = c.fetchall()
    electives = []
    for r in rows:
        status = "Core" if r[1] else "Elective"
        print(f"Subject: {r[0]} | Type: {status} | IsElectiveFlag: {r[2]} | Basket: {r[3]}")
        if not r[1]: # is_core=0
            electives.append(r[0])
            
    # 3. Check Faculty for Electives
    print("\n--- Faculty Mapping for Electives ---")
    for subj_name in electives:
        c.execute("SELECT id FROM subjects WHERE name=?", (subj_name,))
        sid = c.fetchone()[0]
        
        c.execute("""
        SELECT f.id, u.email 
        FROM faculty_subjects fs
        JOIN faculty f ON fs.faculty_id = f.id
        JOIN users u ON f.user_id = u.id
        WHERE fs.subject_id = ?
        """, (sid,))
        facs = c.fetchall()
        print(f"{subj_name}: {len(facs)} faculty assigned")
        for f in facs:
             print(f"  - ID {f[0]}: {f[1]}")

    conn.close()

if __name__ == '__main__':
    diagnose()
