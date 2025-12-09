
import sqlite3
import os

db_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'edugrid.db')
print(f"Checking DB at: {db_path}")

try:
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    
    subjects_to_check = ['Deep Learning', 'Natural Language Processing', 'Computer Vision']
    placeholders = ','.join(['?'] * len(subjects_to_check))
    
    query = f"SELECT name, is_elective, basket_id FROM subjects WHERE name IN ({placeholders})"
    c.execute(query, subjects_to_check)
    
    rows = c.fetchall()
    
    if not rows:
        print("❌ No IITR electives found in DB. Please Import Data.")
    else:
        print(f"{'Name':<35} {'Is Elective':<12} {'Basket'}")
        print("-" * 60)
        all_elective = True
        for name, is_elective, basket_id in rows:
            status = "YES" if is_elective else "NO"
            print(f"{name:<35} {status:<12} {basket_id}")
            if not is_elective:
                all_elective = False
        
        print("-" * 60)
        if all_elective and len(rows) == 3:
             print("✅ Data is Correct! Parallel Scheduling should work.")
        else:
             print("❌ Data is INCORRECT. Subjects exist but are NOT marked as Elective.")
             print("   -> Please go to Admin -> Import Data and upload 'subjects.csv' again.")

    conn.close()
except Exception as e:
    print(f"Error: {e}")
