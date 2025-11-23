# Backend Structure Overview

This document explains the organization of the Django backend.

## Directory Structure

```
backend/
│
├── edugrid_backend/          # Main Django project configuration
│   ├── __init__.py
│   ├── settings.py           # Django settings (Supabase-ready)
│   ├── urls.py               # Main URL routing
│   ├── wsgi.py               # WSGI configuration
│   └── asgi.py               # ASGI configuration
│
├── accounts/                  # User & Authentication App
│   ├── models.py             # Custom User model
│   ├── views.py              # Auth views (login, register)
│   ├── serializers.py        # User serializers
│   ├── urls.py               # Account URLs
│   ├── admin.py              # Django admin config
│   └── management/
│       └── commands/
│           └── init_data.py  # Initialize sample data
│
├── faculty/                   # Faculty Management App
│   ├── models.py
│   ├── views.py
│   ├── serializers.py
│   ├── urls.py
│   └── admin.py
│
├── rooms/                     # Room Management App
│   ├── models.py
│   ├── views.py
│   ├── serializers.py
│   ├── urls.py
│   └── admin.py
│
├── batches/                   # Batch Management App
│   ├── models.py
│   ├── views.py
│   ├── serializers.py
│   ├── urls.py
│   └── admin.py
│
├── subjects/                   # Subject Management App
│   ├── models.py
│   ├── views.py
│   ├── serializers.py
│   ├── urls.py
│   └── admin.py
│
├── timetables/                # Timetable Management App
│   ├── models.py
│   ├── views.py
│   ├── serializers.py
│   ├── urls.py
│   ├── services.py            # Timetable generation logic
│   └── admin.py
│
├── conflicts/                 # Conflict Resolution App
│   ├── models.py
│   ├── views.py
│   ├── serializers.py
│   ├── urls.py
│   ├── services.py            # Conflict detection logic
│   └── admin.py
│
├── manage.py                   # Django management script
├── requirements.txt            # Python dependencies
├── .env.example               # Environment variables template
├── .gitignore                 # Git ignore rules
├── README.md                   # Main documentation
├── start.bat                   # Windows startup script
└── start.sh                    # Linux/Mac startup script
```

## App Organization

Each Django app follows a consistent structure:

- **models.py** - Database models
- **views.py** - API view functions/classes
- **serializers.py** - Data serialization for API
- **urls.py** - URL routing for the app
- **admin.py** - Django admin configuration
- **apps.py** - App configuration

## Key Files

### `edugrid_backend/settings.py`
- Main Django configuration
- Database settings (SQLite/PostgreSQL/Supabase)
- REST Framework configuration
- JWT authentication settings
- CORS configuration

### `manage.py`
- Django management script
- Used for migrations, running server, etc.

### `requirements.txt`
- All Python dependencies
- Django, DRF, JWT, database drivers, etc.

## Adding New Features

To add a new feature:

1. Create a new Django app:
   ```bash
   python manage.py startapp new_feature
   ```

2. Add to `INSTALLED_APPS` in `settings.py`

3. Create models, serializers, views, URLs

4. Add URL routing in `edugrid_backend/urls.py`

5. Run migrations:
   ```bash
   python manage.py makemigrations new_feature
   python manage.py migrate
   ```

## Database Models

Models are organized by app:
- **accounts.User** - Custom user model with roles
- **faculty.Faculty** - Faculty/teacher information
- **rooms.Room** - Classroom/room information
- **batches.Batch** - Student batch/class information
- **subjects.Subject** - Subject/course information
- **timetables.Timetable** - Timetable container
- **timetables.TimetableCell** - Individual timetable slots
- **conflicts.Conflict** - Detected conflicts

## Services

Business logic is separated into service files:
- `timetables/services.py` - Timetable generation algorithm
- `conflicts/services.py` - Conflict detection logic

This keeps views clean and logic reusable.

