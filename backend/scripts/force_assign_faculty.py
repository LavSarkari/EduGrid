
import sqlite3
import os

db_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'edugrid.db')
print(f"Forcing Faculty Assignments at: {db_path}")

try:
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    
    electives = ['Deep Learning', 'Natural Language Processing', 'Computer Vision']
    
    assigned_faculty_ids = set()

    for name in electives:
        print(f"\nProcessing {name}...")
        c.execute("SELECT id FROM subjects WHERE name=?", (name,))
        s_row = c.fetchone()
        if not s_row:
             print(f"  ❌ Subject {name} not found")
             continue
        sid = s_row[0]
        
        # Check current faculty
        c.execute("SELECT faculty_id FROM faculty_subjects WHERE subject_id=?", (sid,))
        rows = c.fetchall()
        
        current_fids = [r[0] for r in rows]
        
        if not current_fids:
            print("  ❌ No faculty assigned! Creating new one...")
            # Create New Faculty
            email = f"faculty_{sid}_auto@edugrid.com"
            try:
                c.execute("INSERT INTO users (email, password, role, is_active, date_joined, is_staff, is_superuser, username) VALUES (?, 'pass', 'TEACHER', 1, datetime('now'), 0, 0, ?)", (email, email))
                uid = c.lastrowid
                c.execute("INSERT INTO faculty (user_id, department_id, designation, created_at) VALUES (?, 1, 'Guest', datetime('now'))", (uid,))
                new_fid = c.lastrowid
                
                c.execute("INSERT INTO faculty_subjects (faculty_id, subject_id, created_at) VALUES (?, ?, datetime('now'))", (new_fid, sid))
                print(f"  ✅ Assigned to NEW Faculty {new_fid}")
                current_fids = [new_fid]
            except Exception as e:
                print(f"  ❌ Error creating faculty: {e}")
                continue

        # Check for shared faculty (Collision with previous subjects in this loop)
        # We want each subject in this list to have a UNIQUE faculty ID relative to OTHERS in this list.
        # We don't care if they share with Core subjects (yet), but distinct within basket is crucial.
        
        final_fid = current_fids[0] # Pick first one
        
        if final_fid in assigned_faculty_ids:
            print(f"  ⚠️  Faculty {final_fid} is already teaching another elective in this basket!")
            print("  -> Creating unique faculty...")
             # Create New Unique Faculty
            email = f"faculty_{sid}_unique_{final_fid}@edugrid.com"
            try:
                c.execute("INSERT INTO users (email, password, role, is_active, date_joined, is_staff, is_superuser, username) VALUES (?, 'pass', 'TEACHER', 1, datetime('now'), 0, 0, ?)", (email, email))
                uid = c.lastrowid
                c.execute("INSERT INTO faculty (user_id, department_id, designation, created_at) VALUES (?, 1, 'Guest', datetime('now'))", (uid,))
                new_fid = c.lastrowid
                
                # Reassign
                c.execute("DELETE FROM faculty_subjects WHERE subject_id=? AND faculty_id=?", (sid, final_fid))
                c.execute("INSERT INTO faculty_subjects (faculty_id, subject_id, created_at) VALUES (?, ?, datetime('now'))", (new_fid, sid))
                print(f"  ✅ Reassigned to UNIQUE Faculty {new_fid}")
                final_fid = new_fid
            except Exception as e:
                print(f"  ❌ Error creating unique faculty: {e}")

        assigned_faculty_ids.add(final_fid)
        print(f"  -> Final Faculty ID: {final_fid}")

    conn.commit()
    conn.close()
    print("\n✅ All electives force-assigned to unique faculty.")

except Exception as e:
    print(f"Error: {e}")
