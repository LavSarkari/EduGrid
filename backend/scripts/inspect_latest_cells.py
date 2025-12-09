
import sqlite3
import os
import json

db_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'edugrid.db')

def inspect_latest():
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    
    # Get latest timetable
    c.execute("SELECT id, title, batch_id, created_at FROM timetables ORDER BY created_at DESC LIMIT 1")
    tt = c.fetchone()
    if not tt:
        print("No timetables found.")
        return
        
    tt_id = tt[0]
    print(f"Latest Timetable: {tt[1]} (ID: {tt[0]}, Batch: {tt[2]})")
    
    # Get cells for this timetable
    # Group by day, period to find duplicates (stacks)
    query = """
    SELECT day, period, COUNT(*) as cnt, GROUP_CONCAT(subject_id)
    FROM timetable_cells
    WHERE timetable_id = ?
    GROUP BY day, period
    HAVING cnt > 1
    """
    c.execute(query, (tt_id,))
    rows = c.fetchall()
    
    print("\n--- Stacked Cells (Parallel) ---")
    if not rows:
        print("No stacked cells found! (Backend Issue: Generator didn't schedule parallelly)")
    else:
        for r in rows:
            print(f"Day {r[0]} Period {r[1]}: {r[2]} subjects (IDs: {r[3]})")
            
            # Init details
            c.execute(f"SELECT subject_id, room_id, faculty_id FROM timetable_cells WHERE timetable_id=? AND day=? AND period=?", (tt_id, r[0], r[1]))
            details = c.fetchall()
            for d in details:
                 # Get names
                 c.execute("SELECT name FROM subjects WHERE id=?", (d[0],))
                 s_name = c.fetchone()[0]
                 print(f"  - {s_name} (Fac: {d[2]}, Room: {d[1]})")

    conn.close()

if __name__ == '__main__':
    inspect_latest()
