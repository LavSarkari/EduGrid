import csv
import random
import os

def generate_faculty(filename, count=30):
    headers = ['Name', 'Email', 'Rank', 'ID', 'Primary Subject']
    ranks = ['Professor', 'Associate Professor', 'Assistant Professor', 'Lecturer']
    subjects = ['Computer Science', 'Mathematics', 'Physics', 'Electronics', 'Data Science']
    
    with open(filename, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        
        for i in range(count):
            first_name = f"Faculty{i+1}"
            last_name = "User"
            name = f"{first_name} {last_name}"
            email = f"faculty{i+1}@example.com"
            rank = random.choice(ranks)
            faculty_id = f"FAC{str(i+1).zfill(3)}"
            primary_subject = random.choice(subjects)
            
            writer.writerow([name, email, rank, faculty_id, primary_subject])
    print(f"Generated {filename}")

def generate_subjects(filename, count=30):
    headers = ['Name', 'Code', 'Credits', 'Type', 'Lectures Per Week', 'Is Lab', 'Lab Duration']
    types = ['Core', 'Elective']
    
    with open(filename, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        
        for i in range(count):
            name = f"Subject {i+1}"
            code = f"SUB{str(i+1).zfill(3)}"
            credits = random.choice([3, 4])
            subject_type = random.choice(types)
            lectures = random.choice([3, 4])
            is_lab = random.choice(['Yes', 'No'])
            lab_duration = 2 if is_lab == 'Yes' else 0
            
            writer.writerow([name, code, credits, subject_type, lectures, is_lab, lab_duration])
    print(f"Generated {filename}")

    print(f"Generated {filename}")

def generate_curriculum(filename):
    headers = ['Year', 'Semester', 'Subject Name', 'Credits']
    subjects_pool = ['Mathematics', 'Physics', 'Chemistry', 'Biology', 'Computer Science', 'Electronics', 'Data Structures', 'Algorithms', 'Operating Systems', 'Databases']
    
    with open(filename, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        
        for year in range(1, 5):
            for semester in range(1, 3):
                # Add 5 subjects per semester
                semester_subjects = random.sample(subjects_pool, 5)
                for subject in semester_subjects:
                    credits = random.choice([3, 4])
                    writer.writerow([year, semester, f"{subject} {year}-{semester}", credits])
                    
    print(f"Generated {filename}")

if __name__ == "__main__":
    generate_faculty('fake_faculty.csv')
    generate_subjects('fake_subjects.csv')
    generate_curriculum('fake_curriculum.csv')
