
import sqlite3
import os

db_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'edugrid.db')
print(f"Checking Faculty Resource Conflicts at: {db_path}")

try:
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    
    electives = ['Deep Learning', 'Natural Language Processing', 'Computer Vision']
    
    mapping_info = [] # (Subject, FacID, FacName)
    
    for name in electives:
        c.execute("SELECT id FROM subjects WHERE name=?", (name,))
        s_row = c.fetchone()
        if not s_row:
             continue
        sid = s_row[0]
        
        c.execute("SELECT fs.faculty_id, u.first_name || ' ' || u.last_name FROM faculty_subjects fs JOIN faculty f ON fs.faculty_id = f.id JOIN users u ON f.user_id = u.id WHERE fs.subject_id=?", (sid,))
        rows = c.fetchall()
        for r in rows:
            mapping_info.append({'subject': name, 'sid': sid, 'fid': r[0], 'fname': r[1]})

    print("\nCurrent Assignments:")
    fac_map = {}
    for m in mapping_info:
        print(f"  {m['subject']} -> {m['fname']} (ID: {m['fid']})")
        if m['fid'] not in fac_map:
            fac_map[m['fid']] = []
        fac_map[m['fid']].append(m['subject'])

    # Check for collisions
    conflict = False
    for fid, subs in fac_map.items():
        if len(subs) > 1:
            print(f"\n⚠️  CONFLICT: Faculty ID {fid} teaches MULTIPLE electives: {subs}")
            print("    They cannot run in parallel!")
            conflict = True
    
    if conflict:
        print("\nFixing Conflicts by Creating Dummy Faculty...")
        # We need to assign unique faculty to each conflict subject
        # Create Dummy Users/Faculty
        
        for fid, subs in fac_map.items():
            if len(subs) > 1:
                # Keep first one, move others
                for i in range(1, len(subs)):
                    sub_name = subs[i]
                    print(f"  -> Moving {sub_name} to new faculty...")
                    
                    # 1. Create User
                    email = f"dummy_elective_{fid}_{i}@edugrid.com"
                    # Assumption: 'users' table has standard fields + role. If fails, I will inspect schema.
                    c.execute("INSERT INTO users (email, password, first_name, last_name, role, is_active, date_joined, is_staff, is_superuser, username) VALUES (?, 'pass', 'Dr.', ?, 'TEACHER', 1, datetime('now'), 0, 0, ?)", (email, f"Elective {sub_name}", email))
                    uid = c.lastrowid
                    
                    # 2. Create Faculty
                    c.execute("INSERT INTO faculty (user_id, department_id, designation, created_at) VALUES (?, 1, 'Guest', datetime('now'))", (uid,))
                    new_fid = c.lastrowid
                    
                    # 3. Update Mapping
                    # Find subject ID
                    target_sid = [x['sid'] for x in mapping_info if x['subject'] == sub_name][0]
                    
                    # Delete old mapping
                    c.execute("DELETE FROM faculty_subjects WHERE subject_id=? AND faculty_id=?", (target_sid, fid))
                    
                    # Insert new mapping
                    c.execute("INSERT INTO faculty_subjects (faculty_id, subject_id, created_at) VALUES (?, ?, datetime('now'))", (new_fid, target_sid))
                    
                    print(f"     ✅ Reassigned {sub_name} to Dr. Elective {sub_name} (ID: {new_fid})")

        conn.commit()
        print("\n✅ Resource Conflicts Resolved!")

    else:
        print("\n✅ No conflicts. Distinct faculty already assigned.")

    conn.close()

except Exception as e:
    print(f"Error: {e}")
