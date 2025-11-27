
### Admin
- **Email:** `admin@smslucknow.ac.in`
- **Password:** `admin123`
- **URL:** http://localhost:3000/university-admin

### HODs
All HODs use the same password: `HodPassword123!`

| Department | Email |
|------------|-------|
| CSE | hod.cse@smslucknow.ac.in |
| ECE | hod.ece@smslucknow.ac.in |
| ME | hod.me@smslucknow.ac.in |

**URL:** http://localhost:3000/hod

### Teachers
All teachers use the same password: `TeacherPassword123!`

**Sample Teacher Emails:**
- rajesh.kumar@smslucknow.ac.in
- priya.sharma@smslucknow.ac.in
- alok.verma@smslucknow.ac.in
- sandeep.sharma@smslucknow.ac.in
- And 56 more...

**URL:** http://localhost:3000/teacher

## Data Summary

| Entity | Count | Details |
|--------|-------|---------|
| Universities | 1 | SMS Institute of Technology |
| Departments | 3 | CSE, ECE, ME |
| Courses | 1 | B.Tech (4 years) |
| Batches | 12 | 2 years × 2 sections × 3 departments |
| Subjects | 33 | Theory + Lab subjects |
| Faculty | 60 | 20 per department |
| Rooms | 30 | 15 lecture halls + 15 labs |
| Curriculum Entries | 33 | Subject-course mappings |
| User Accounts | 64 | 1 admin + 3 HODs + 60 teachers |

## Subject Details

### Common Subjects (All Departments - Semester 1)
- KAS101: Engineering Mathematics-I (4 credits)
- KAS102: Engineering Physics (3 credits)
- KAS103: Engineering Chemistry (3 credits)
- KAS104: Chemistry Lab (1 credit, 2-hour lab)
- KAS105: Physics Lab (1 credit, 2-hour lab)
- KES101: Basics of Electrical Engineering (3 credits)
- KES102: Electrical Engineering Lab (1 credit, 2-hour lab)

### CSE-Specific Subjects
- KCS201: Programming for Problem Solving
- KCS301: Data Structures
- KCS302: Computer Organization
- KCS303: Discrete Mathematics
- KCS304: Database Management Systems
- And more...

### ECE-Specific Subjects
- KEC301: Electronic Devices
- KEC302: Signals and Systems
- KEC303: Network Analysis
- KEC304: Digital Electronics
- KEC305: Electronics Lab

### ME-Specific Subjects
- KME301: Strength of Materials
- KME302: Thermodynamics
- KME303: Manufacturing Processes
- KME304: Engineering Mechanics
- KME305: Workshop Practice

## Testing the Data

After running the seeder:

1. **Start the servers:**
   ```bash
   # Backend
   cd backend
   python manage.py runserver

   # Frontend (in another terminal)
   cd ..
   npm run dev
   ```

2. **Login as HOD:**
   - Go to http://localhost:3000/hod
   - Use any HOD credentials
   - Navigate to Timetable Generation

3. **Create a Timetable:**
   - Select a batch (e.g., CSE-1A)
   - Select semester (1, 2, or 3)
   - Generate timetable using Priority Queue algorithm
   - View and verify the generated schedule

4. **Verify Data:**
   - Check that all teachers are listed
   - Verify subjects are correctly assigned
   - Ensure rooms are available
   - Confirm no scheduling conflicts

## Notes

- All passwords are intentionally simple for demo purposes
- The `plain_text_password` field in Faculty model stores passwords for easy reference
- Data is realistic and follows AKTU (Dr. A.P.J. Abdul Kalam Technical University) curriculum structure
- Subject codes follow standard naming conventions
- Each teacher is assigned 2-3 subjects based on their department
- Rooms are distributed appropriately (lecture halls shared, labs department-specific)

## Troubleshooting

### Issue: Foreign Key Errors
**Solution:** The script clears data in the correct order. If you encounter foreign key errors, ensure no other processes are holding database locks.

### Issue: Duplicate Entry Errors
**Solution:** The script clears all existing data before creating new entries. If you get duplicate errors, manually delete the database and run migrations again:
```bash
rm edugrid.db
python manage.py migrate
python scripts/DEMO_DATA_SMS.py
```

### Issue: Import Errors
**Solution:** Ensure you're running the script from the backend directory and Django is properly set up:
```bash
cd backend
python scripts/DEMO_DATA_SMS.py
```

## Future Enhancements

Potential additions to the seeder:
- Student data
- Timetable templates
- Faculty availability preferences
- Room booking constraints
- Holiday calendar
- Exam schedules
- Elective group configurations
