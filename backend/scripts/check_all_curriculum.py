
import sqlite3
import os

db_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'edugrid.db')

def check():
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    
    print("Checking Curriculum for Course ID 1 (matches Batch Y4-B)...")
    
    query = """
    SELECT s.name, c.year, c.semester, s.is_elective, s.basket_id
    FROM curriculum c
    JOIN subjects s ON c.subject_id = s.id
    WHERE c.course_id = 1
    ORDER BY c.year, c.semester
    """
    c.execute(query)
    rows = c.fetchall()
    
    found_electives = []
    print(f"{'Subject':<30} | {'Year':<5} | {'Sem':<5} | {'Elective':<8} | {'Basket'}")
    print("-" * 70)
    for r in rows:
        print(f"{r[0]:<30} | {r[1]:<5} | {r[2]:<5} | {r[3]:<8} | {r[4]}")
        if r[3] or "Deep" in r[0] or "Vision" in r[0] or "Processing" in r[0]:
            found_electives.append(r[0])
            
    print("\n--- Summary ---")
    targets = ["Deep Learning", "Natural Language Processing", "Computer Vision"]
    for t in targets:
        match = any(t.lower() in f.lower() for f in found_electives)
        print(f"{t}: {'FOUND' if match else 'MISSING'}")

    conn.close()

if __name__ == '__main__':
    check()
