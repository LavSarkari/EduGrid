
import sqlite3
import os

db_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'edugrid.db')

def fix_curriculum():
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    
    print("Fixing Curriculum for Course ID 1 (Y4-B)...")
    course_id = 1
    year = 4
    sem = 7
    basket_id = 1
    
    targets = [
        "Deep Learning", 
        "Natural Language Processing", 
        "Computer Vision"
    ]
    
    for t in targets:
        # 1. Get Subject ID
        c.execute("SELECT id, name FROM subjects WHERE name LIKE ?", (f"%{t}%",))
        sub = c.fetchone()
        
        if not sub:
            print(f"❌ Subject '{t}' not found in subjects table!")
            continue
            
        sid = sub[0]
        name = sub[1]
        print(f"Processing '{name}' (ID: {sid})...")
        
        # 2. Update Subject to be elective
        c.execute("UPDATE subjects SET is_elective=1, basket_id=? WHERE id=?", (basket_id, sid))
        
        # 3. Check/Insert Curriculum
        c.execute("SELECT id FROM curriculum WHERE course_id=? AND subject_id=?", (course_id, sid))
        curr = c.fetchone()
        
        if curr:
            print(f"  Updating existing curriculum entry (ID: {curr[0]})...")
            # Force year/sem/elective
            c.execute("""
            UPDATE curriculum 
            SET year=?, semester=?, is_core=0
            WHERE id=?
            """, (year, sem, curr[0]))
        else:
            print(f"  Inserting NEW curriculum entry...")
            c.execute("""
            INSERT INTO curriculum (course_id, subject_id, year, semester, is_core, credits, created_at, updated_at)
            VALUES (?, ?, ?, ?, 0, 3, datetime('now'), datetime('now'))
            """, (course_id, sid, year, sem))
            
    conn.commit()
    conn.close()
    print("✅ Curriculum Fixed.")

if __name__ == '__main__':
    fix_curriculum()
