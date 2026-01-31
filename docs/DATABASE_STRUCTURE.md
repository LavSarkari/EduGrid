# Database Structure - Proper Hierarchy

## Overview
The database has been restructured with proper ForeignKey relationships and hierarchical organization. Each university now has complete data isolation.

## Database Hierarchy

```
University (Top Level)
├── Course (belongs to University)
│   ├── Department (belongs to University, optionally to Course)
│   │   ├── Faculty (belongs to Department)
│   │   └── Batch (belongs to Department and Course)
│   ├── Curriculum (belongs to Course)
│   └── User (HoD, Teacher - belongs to University, optionally to Course)
├── Room (belongs to University, optionally to Department)
├── Subject (belongs to University - university-specific)
└── User (University Admin - belongs to University)
```

## Model Changes

### 1. User Model (`accounts/models.py`)
- **Changed**: `university_id` (IntegerField) → `university` (ForeignKey)
- **Changed**: `course_id` (IntegerField) → `course` (ForeignKey)
- **Added**: Legacy properties `university_id` and `course_id` for backward compatibility
- **Indexes**: Added composite indexes on `(university, role)` and `(course, role)`

### 2. Faculty Model (`faculty/models.py`)
- **Changed**: `department_id` (IntegerField) → `department` (ForeignKey, required)
- **Changed**: `faculty_id` is now unique per department (not globally unique)
- **Changed**: `email` is no longer globally unique (can be same across universities)
- **Added**: Legacy property `department_id` for backward compatibility

### 3. Batch Model (`batches/models.py`)
- **Changed**: `department_id` (IntegerField) → `department` (ForeignKey, required)
- **Changed**: `course_id` (IntegerField) → `course` (ForeignKey, required)
- **Changed**: `code` is now unique per department (not globally unique)
- **Added**: Legacy properties `department_id` and `course_id` for backward compatibility

### 4. Room Model (`rooms/models.py`)
- **Changed**: `department_id` (IntegerField) → `department` (ForeignKey, nullable)
- **Changed**: `university_id` (IntegerField) → `university` (ForeignKey, required)
- **Changed**: `code` is now unique per university (not globally unique)
- **Added**: Legacy properties `department_id` and `university_id` for backward compatibility

### 5. Curriculum Model (`curriculum/models.py`)
- **Changed**: `course_id` (IntegerField) → `course` (ForeignKey, required)
- **Added**: Legacy property `course_id` for backward compatibility

### 6. Subject Model (`subjects/models.py`)
- **Changed**: `name` and `code` are now unique per university (not globally unique)
- **Added**: `university` (ForeignKey, nullable) - null means global subject
- **Note**: Subjects can be university-specific or global (university=null)

## Key Benefits

1. **Data Isolation**: Each university's data is completely isolated
2. **Referential Integrity**: ForeignKey constraints ensure data consistency
3. **Cascade Deletion**: Deleting a university automatically cleans up related data
4. **Better Queries**: Django ORM can efficiently join related tables
5. **Backward Compatibility**: Legacy `_id` properties allow existing code to work

## Migration Steps

1. **Create Migrations**:
   ```bash
   python manage.py makemigrations accounts
   python manage.py makemigrations faculty
   python manage.py makemigrations batches
   python manage.py makemigrations rooms
   python manage.py makemigrations curriculum
   python manage.py makemigrations subjects
   ```

2. **Review Migrations**: Check the generated migrations to ensure they handle data migration properly

3. **Run Migrations**:
   ```bash
   python manage.py migrate
   ```

4. **Update Code**: Update views and serializers to use ForeignKey relationships instead of `_id` fields (legacy properties will work but using ForeignKey is better)

## Important Notes

- **Legacy Properties**: All models have `_id` properties for backward compatibility, but new code should use ForeignKey relationships
- **Unique Constraints**: Many fields that were globally unique are now unique per university/department
- **Subject Isolation**: Subjects are now university-specific by default (can be global if university=null)
- **Data Migration**: Existing data will need to be migrated - the migration files will handle this

## Next Steps

1. Update views to use ForeignKey relationships
2. Update serializers to use nested serializers where appropriate
3. Update frontend to handle the new structure
4. Test thoroughly with multiple universities

