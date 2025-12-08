from django.db import transaction
from django.core.exceptions import ValidationError
from .models import Student, StudentElective
from subjects.models import Subject

def process_student_elective_selection(student_id, subject_id, basket_id):
    """
    Unified logic for processing student elective selection.
    Used by both API and CSV Import.
    
    Args:
        student_id (str): Student's unique ID/roll number
        subject_id (int/str): ID or Name of the subject (handles both lookup if needed, but preferably ID)
        basket_id (int): Basket ID to assign to
        
    Returns:
        StudentElective: The created or updated record
        
    Raises:
        ValidationError: If constraints are violated
    """
    
    # 1. Fetch Student
    try:
        student = Student.objects.get(student_id=student_id)
    except Student.DoesNotExist:
        raise ValidationError(f"Student with ID {student_id} not found.")

    # 2. Fetch Subject
    subject = None
    if isinstance(subject_id, int) or (isinstance(subject_id, str) and subject_id.isdigit()):
        try:
            subject = Subject.objects.get(id=int(subject_id))
        except Subject.DoesNotExist:
            pass
    
    if not subject and isinstance(subject_id, str):
        subject = Subject.objects.filter(name__iexact=subject_id).first()
        
    if not subject:
        raise ValidationError(f"Subject '{subject_id}' not found.")

    # 3. Validate Subject is Elective and Basket Matches
    if not subject.is_elective:
        raise ValidationError(f"Subject '{subject.name}' is not marked as an elective.")
        
    if subject.basket_id != int(basket_id):
        raise ValidationError(f"Subject '{subject.name}' belongs to Basket {subject.basket_id}, not Basket {basket_id}.")

    # 4. Check Capacity
    current_enrolled = StudentElective.objects.filter(subject=subject).count()
    if current_enrolled >= subject.max_capacity:
        raise ValidationError(f"Subject '{subject.name}' is full (Max: {subject.max_capacity}).")

    # 5. Process Selection (Atomic)
    with transaction.atomic():
        # Check for existing selection in this basket
        existing_selection = StudentElective.objects.filter(student=student, basket_id=basket_id).first()
        
        if existing_selection:
            if existing_selection.subject == subject:
                return existing_selection # Already selected
            else:
                # Update existing selection (Switching electives)
                existing_selection.subject = subject
                existing_selection.save()
                return existing_selection
        else:
            # Create new selection
            selection = StudentElective.objects.create(
                student=student,
                subject=subject,
                basket_id=basket_id
            )
            return selection
