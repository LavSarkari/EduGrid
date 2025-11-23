"""
Constants for the accounts app.
Centralizes hardcoded values for better maintainability.
"""

# User Roles
ROLE_UNIVERSITY_ADMIN = 'university_admin'
ROLE_HOD = 'hod'
ROLE_TEACHER = 'teacher'

ROLE_CHOICES = [
    (ROLE_UNIVERSITY_ADMIN, 'University Admin'),
    (ROLE_HOD, 'Head of Department'),
    (ROLE_TEACHER, 'Teacher'),
]

# Faculty Ranks
RANK_PROFESSOR = 'Professor'
RANK_ASSOCIATE_PROFESSOR = 'Associate Professor'
RANK_ASSISTANT_PROFESSOR = 'Assistant Professor'
RANK_LECTURER = 'Lecturer'

RANK_CHOICES = [
    (RANK_PROFESSOR, 'Professor'),
    (RANK_ASSOCIATE_PROFESSOR, 'Associate Professor'),
    (RANK_ASSISTANT_PROFESSOR, 'Assistant Professor'),
    (RANK_LECTURER, 'Lecturer'),
]

# Password Requirements
PASSWORD_MIN_LENGTH = 8
PASSWORD_HELP_TEXT = (
    "Your password must contain at least 8 characters, "
    "including one uppercase letter, one number, and one special character."
)
