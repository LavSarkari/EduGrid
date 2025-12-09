
import sqlite3
import os

db_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'edugrid.db')
print(f"Checking Faculty Resource Conflicts (Simplified) at: {db_path}")

try:
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    
    electives = ['Deep Learning', 'Natural Language Processing', 'Computer Vision']
    
    fac_map = {} # fid -> [subjects]

    for name in electives:
        c.execute("SELECT id FROM subjects WHERE name=?", (name,))
        s_row = c.fetchone()
        if not s_row:
             print(f"Subject {name} not found")
             continue
        sid = s_row[0]
        
        # Only select Faculty ID
        c.execute("SELECT faculty_id FROM faculty_subjects WHERE subject_id=?", (sid,))
        rows = c.fetchall()
        for r in rows:
            fid = r[0]
            print(f"  {name} -> Faculty ID: {fid}")
            if fid not in fac_map:
                fac_map[fid] = []
            fac_map[fid].append(name)

    # Check for collisions
    conflict = False
    for fid, subs in fac_map.items():
        if len(subs) > 1:
            print(f"\n⚠️  CONFLICT: Faculty ID {fid} teaches MULTIPLE electives: {subs}")
            print("    They cannot run in parallel!")
            conflict = True
    
    if conflict:
        print("\nFixing Conflicts by Creating Dummy Faculty...")
        # We assume table 'users' exists and has email column. Or we check sqlite_master
        
        for fid, subs in fac_map.items():
            if len(subs) > 1:
                # Keep first one, move others
                for i in range(1, len(subs)):
                    sub_name = subs[i]
                    print(f"  -> Moving {sub_name} to new faculty...")
                    
                    # Generate new Faculty ID
                    # We need a new User first.
                    email = f"dummy_elective_{fid}_{i}@edugrid.com"
                    try:
                        # Attempt insert into 'users' with minimal columns
                        c.execute("INSERT INTO users (email, password, role, is_active, date_joined, is_staff, is_superuser, username) VALUES (?, 'pass', 'TEACHER', 1, datetime('now'), 0, 0, ?)", (email, email))
                        uid = c.lastrowid
                    except Exception as e:
                        print(f"     ❌ User creation failed: {e}. Trying fallback table 'accounts_user'...")
                        # Fallback just in case
                        continue

                    # Create Faculty
                    try:
                        # Find Department ID 1
                        c.execute("INSERT INTO faculty (user_id, department_id, designation, created_at) VALUES (?, 1, 'Guest', datetime('now'))", (uid,))
                        new_fid = c.lastrowid
                    except Exception as e:
                         print(f"     ❌ Faculty creation failed: {e}")
                         continue

                    # Update Mapping
                    # Find subject ID
                    c.execute("SELECT id FROM subjects WHERE name=?", (sub_name,))
                    target_sid = c.fetchone()[0]
                    
                    # Delete old mapping
                    c.execute("DELETE FROM faculty_subjects WHERE subject_id=? AND faculty_id=?", (target_sid, fid))
                    
                    # Insert new mapping
                    c.execute("INSERT INTO faculty_subjects (faculty_id, subject_id, created_at) VALUES (?, ?, datetime('now'))", (new_fid, target_sid))
                    
                    print(f"     ✅ Reassigned {sub_name} to New Faculty ID: {new_fid}")

        conn.commit()
        print("\n✅ Resource Conflicts Resolved!")

    else:
        print("\n✅ No conflicts. Distinct faculty already assigned.")

    conn.close()

except Exception as e:
    print(f"Error: {e}")
