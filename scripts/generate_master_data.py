import csv
import os
import re

output_dir = r"c:\Users\LavSarkari\Desktop\edugrid\import_data"
os.makedirs(output_dir, exist_ok=True)

def generate_email(name):
    clean_name = re.sub(r'^(Dr\.|Mr\.|Ms\.|Prof\.)\s*', '', name, flags=re.IGNORECASE)
    clean_name = clean_name.replace('.', '').strip().lower()
    email_prefix = clean_name.replace(' ', '.')
    return f"{email_prefix}@smslucknow.ac.in"

# --- 1. Faculty Data ---
faculty_list = [
    ("Dr. Deepak Asrani", "Associate Professor"),
    ("Ms. Divya Mishra", "Assistant Professor"),
    ("Mr. Sunit Kumar Mishra", "Assistant Professor"),
    ("Mr. Shashank Gaur", "Assistant Professor"),
    ("Dr. Niyati Gaur", "Associate Professor"),
    ("Mr. Rahul Chaturvedi", "Assistant Professor"),
    ("Ms. Anamika Kumari", "Assistant Professor"),
    ("Mr. Yogendra Verma", "Assistant Professor"),
    ("Ms. Mamta Sharma", "Assistant Professor"),
    ("Mr. Harshit Tiwari", "Assistant Professor"),
    ("Mr. Suneel Dubey", "Assistant Professor"),
    ("Dr. Shobhna Singh", "Associate Professor"),
    ("Ms. Renu", "Assistant Professor"),
    ("Mr. Arvind Kumar", "Assistant Professor"),
    ("Mr. Rahul Awasthi", "Assistant Professor"),
    ("Dr. Arunesh Srivastava", "Associate Professor"),
    ("Mr. Rahul Yadav", "Assistant Professor"),
    ("Ms. Ayushi Patel", "Assistant Professor"),
    ("Mr. Umesh Pratap Singh", "Assistant Professor"),
    ("Mr. Kuldeep Kr. Katiyar", "Assistant Professor"),
    ("Mr. Abhishek Srivastava", "Assistant Professor"),
    ("Ms. Amrita Narayan", "Assistant Professor"),
    ("Mr. Suyash Gupta", "Assistant Professor"),
    ("Mr. Kamlesh Singh", "Assistant Professor"),
    ("Mr. Deepak Dixit", "Assistant Professor"),
]

faculty_rows = [['name', 'email', 'faculty_id', 'rank']]
for idx, (name, rank) in enumerate(faculty_list, 1):
    email = generate_email(name)
    fid = f"FAC{idx:03d}"
    faculty_rows.append([name, email, fid, rank])

with open(os.path.join(output_dir, 'faculty.csv'), 'w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerows(faculty_rows)


# --- 2. Batches Data ---
batches_rows = [['code', 'program', 'year', 'section', 'student_count']]
batches_config = [
    (2, ['A', 'B', 'C']),
    (3, ['A', 'B', 'C']),
    (4, ['A', 'B'])
]

for year, sections in batches_config:
    for sec in sections:
        code = f"CSE-{year}{sec}"
        batches_rows.append([code, 'B.Tech', str(year), sec, '60'])

with open(os.path.join(output_dir, 'batches.csv'), 'w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerows(batches_rows)


# --- 3. Subjects Data (With Semester & Year) ---
# Added 'semester' and 'year' columns
subjects_data = [
    # --- 2nd Year (Sem 3) ---
    ("Data Structures", "KCS-301", 4, 4, False, 0, 3, 2),
    ("Data Structures Lab", "KCS-351", 1, 2, True, 2, 3, 2),
    ("Computer Organization & Architecture", "KCS-302", 4, 4, False, 0, 3, 2),
    ("COA Lab", "KCS-352", 1, 2, True, 2, 3, 2),
    ("Discrete Structures & Theory of Logic", "KCS-303", 4, 4, False, 0, 3, 2),
    ("Digital Electronics", "KCS-304", 3, 3, False, 0, 3, 2),
    ("Python Programming", "KCS-305", 3, 3, False, 0, 3, 2),
    ("Technical Communication", "KAS-301", 2, 2, False, 0, 3, 2),
    ("Soft Skills (2nd Year)", "SS-201", 0, 2, False, 0, 3, 2),
    ("Aptitude (2nd Year)", "APT-201", 0, 2, False, 0, 3, 2),
    ("Internship / Mini Project", "KCS-353", 1, 2, True, 2, 3, 2),

    # --- 3rd Year (Sem 5) ---
    ("Database Management Systems", "KCS-501", 4, 4, False, 0, 5, 3),
    ("DBMS Lab", "KCS-551", 1, 2, True, 2, 5, 3),
    ("Web Technology", "KCS-502", 3, 3, False, 0, 5, 3),
    ("Web Technology Lab", "KCS-552", 1, 2, True, 2, 5, 3),
    ("Design & Analysis of Algorithms", "KCS-503", 4, 4, False, 0, 5, 3),
    ("DAA Lab", "KCS-553", 1, 2, True, 2, 5, 3),
    ("Data Analytics", "KCS-051", 3, 3, False, 0, 5, 3),
    ("Machine Learning Techniques", "KCS-055", 3, 3, False, 0, 5, 3),
    ("Application of Soft Computing", "KCS-056", 3, 3, False, 0, 5, 3),
    ("Generative AI", "KCS-057", 3, 3, False, 0, 5, 3),
    ("IoT Architecture & Protocols", "KCS-058", 3, 3, False, 0, 5, 3),
    ("Artificial Intelligence", "KCS-504", 3, 3, False, 0, 5, 3),
    ("AI Lab", "KCS-554", 1, 2, True, 2, 5, 3),
    ("Constitution of India", "KNC-501", 0, 2, False, 0, 5, 3),
    ("Soft Skills (3rd Year)", "SS-301", 0, 2, False, 0, 5, 3),
    ("Aptitude (3rd Year)", "APT-301", 0, 2, False, 0, 5, 3),
    ("Technical Class", "TECH-301", 0, 2, False, 0, 5, 3),
    ("Project-I", "KCS-555", 2, 4, True, 2, 5, 3),

    # --- 4th Year (Sem 7) ---
    ("Deep Learning", "KCS-071", 3, 3, False, 0, 7, 4),
    ("Deep Learning Lab", "KCS-751", 1, 2, True, 2, 7, 4),
    ("Cryptography & Network Security", "KCS-072", 3, 3, False, 0, 7, 4),
    ("CNS Lab", "KCS-752", 1, 2, True, 2, 7, 4),
    ("Cloud Computing", "KCS-073", 3, 3, False, 0, 7, 4),
    ("Project Management", "KHU-701", 3, 3, False, 0, 7, 4),
    ("Startup & Entrepreneurship", "KHU-702", 3, 3, False, 0, 7, 4),
    ("Project-1 (Final Year)", "KCS-753", 4, 8, True, 2, 7, 4),
    ("Soft Skills (4th Year)", "SS-401", 0, 2, False, 0, 7, 4),
    ("Aptitude (4th Year)", "APT-401", 0, 2, False, 0, 7, 4),
]

subjects_rows = [['name', 'code', 'credits', 'lectures_per_week', 'is_lab', 'lab_duration', 'semester', 'year']]
for s in subjects_data:
    subjects_rows.append(list(s))

with open(os.path.join(output_dir, 'subjects.csv'), 'w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerows(subjects_rows)


# --- 4. Faculty-Subject Mapping Data ---
# Mapping based on user request
mapping_data = [
    # Faculty Name (Partial), Subject Name (Partial)
    ("Deepak Asrani", "Database Management Systems"),
    ("Deepak Asrani", "DBMS Lab"),
    ("Divya Mishra", "Web Technology"),
    ("Divya Mishra", "Web Technology Lab"),
    ("Divya Mishra", "DWDM"), # Note: Subject name needs to match exactly in DB
    ("Sunit Kumar Mishra", "Design & Analysis of Algorithms"),
    ("Shashank Gaur", "DAA Lab"),
    ("Shashank Gaur", "Data Analytics"),
    ("Shashank Gaur", "Generative AI"),
    ("Niyati Gaur", "Machine Learning Techniques"),
    ("Niyati Gaur", "Application of Soft Computing"),
    ("Rahul Chaturvedi", "IoT Architecture & Protocols"),
    ("Anamika Kumari", "Artificial Intelligence"),
    ("Anamika Kumari", "AI Lab"),
    ("Yogendra Verma", "Technical Class"),
    ("Mamta Sharma", "Soft Skills"), # Matches multiple (2nd, 3rd, 4th) - will need smart matching or explicit rows
    ("Harshit Tiwari", "Aptitude"),
    ("Suneel Dubey", "Constitution of India"),
    ("Shobhna Singh", "Constitution of India"),
    ("Renu", "Deep Learning"),
    ("Renu", "Deep Learning Lab"),
    ("Arvind Kumar", "Cryptography & Network Security"),
    ("Arvind Kumar", "CNS Lab"),
    ("Rahul Awasthi", "Project Management"),
    ("Arunesh Srivastava", "Startup & Entrepreneurship"),
    ("Rahul Yadav", "Data Structures"),
    ("Rahul Yadav", "Data Structures Lab"),
    ("Ayushi Patel", "Computer Organization & Architecture"),
    ("Ayushi Patel", "COA Lab"),
    ("Umesh Pratap Singh", "Discrete Structures & Theory of Logic"),
    ("Kuldeep Kr. Katiyar", "Python Programming"),
    ("Kuldeep Kr. Katiyar", "Internship / Mini Project"),
    ("Abhishek Srivastava", "Digital Electronics"),
    ("Amrita Narayan", "Technical Communication"),
    ("Suyash Gupta", "Soft Skills (2nd Year)"),
    ("Kamlesh Singh", "Cloud Computing"),
    ("Deepak Dixit", "Aptitude (4th Year)"),
]

mapping_rows = [['faculty_email', 'subject_name', 'is_primary']]

# Helper to find full email and full subject name
def find_email(partial_name):
    for name, _ in faculty_list:
        if partial_name.lower() in name.lower():
            return generate_email(name)
    return ""

def find_subject(partial_name):
    for s in subjects_data:
        if partial_name.lower() in s[0].lower():
            return s[0]
    return partial_name # Return as is if not found (might fail import but good for template)

for fac_name, sub_name in mapping_data:
    email = find_email(fac_name)
    full_sub = find_subject(sub_name)
    if email:
        mapping_rows.append([email, full_sub, 'False'])

# Handle "Soft Skills" and "Aptitude" generic mapping
# Mamta Sharma -> Soft Skills (2nd, 3rd, 4th)
mamta_email = find_email("Mamta Sharma")
mapping_rows.append([mamta_email, "Soft Skills (2nd Year)", 'False'])
mapping_rows.append([mamta_email, "Soft Skills (3rd Year)", 'False'])
mapping_rows.append([mamta_email, "Soft Skills (4th Year)", 'False'])

# Harshit Tiwari -> Aptitude (2nd, 3rd)
harshit_email = find_email("Harshit Tiwari")
mapping_rows.append([harshit_email, "Aptitude (2nd Year)", 'False'])
mapping_rows.append([harshit_email, "Aptitude (3rd Year)", 'False'])

with open(os.path.join(output_dir, 'faculty_subjects.csv'), 'w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerows(mapping_rows)


# --- 5. Rooms Data ---
rooms_rows = [['code', 'capacity', 'room_type', 'is_shared']]
rooms_list = [
    ("Y-202", 60, "Lecture"),
    ("Y-310", 60, "Lecture"),
    ("S-202", 60, "Lecture"),
    ("Y-203", 60, "Lecture"),
    ("Y-204", 60, "Lecture"),
    ("Y-205", 60, "Lecture"),
    ("S-203", 60, "Lecture"),
    ("S-204", 60, "Lecture"),
    ("S-205", 60, "Lecture"),
    ("A-101", 60, "Lecture"),
    ("A-102", 60, "Lecture"),
    ("A-103", 60, "Lecture"),
    ("LAB-1", 30, "Lab"),
    ("LAB-2", 30, "Lab"),
    ("LAB-3", 30, "Lab"),
]
for r in rooms_list:
    rooms_rows.append([r[0], r[1], r[2], 'False'])

with open(os.path.join(output_dir, 'rooms.csv'), 'w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerows(rooms_rows)

print(f"Generated CSVs in {output_dir}")
