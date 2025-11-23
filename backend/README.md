# EduGrid Django Backend

Django REST Framework backend for the EduGrid timetable scheduling system. Built with Supabase migration readiness.

## 🚀 Quick Start

### Prerequisites

- Python 3.9 or higher
- pip (Python package manager)

### Installation

1. **Navigate to backend directory**:
   ```bash
   cd backend
   ```

2. **Create virtual environment** (recommended):
   ```bash
   python -m venv venv
   
   # On Windows:
   venv\Scripts\activate
   
   # On macOS/Linux:
   source venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**:
   Create a `.env` file in the `backend` directory (see `.env.example`):
   ```env
   SECRET_KEY=your-secret-key-change-this-in-production
   DEBUG=True
   DATABASE_URL=sqlite:///./edugrid.db
   CORS_ORIGINS=http://localhost:3000,http://127.0.0.1:3000
   ```

5. **Run migrations**:
   ```bash
   python manage.py migrate
   ```

6. **Initialize sample data**:
   ```bash
   python manage.py init_data
   ```

7. **Create superuser** (optional, for Django admin):
   ```bash
   python manage.py createsuperuser
   ```

8. **Run development server**:
   ```bash
   python manage.py runserver
   ```
   
   Or use the convenience scripts:
   - Windows: `start.bat`
   - Linux/Mac: `./start.sh`

9. **Access the API**:
   - API: http://localhost:8000
   - Admin Panel: http://localhost:8000/admin
   - API Root: http://localhost:8000/api/v1/

## 📁 Project Structure

```
backend/
├── edugrid_backend/          # Django project settings
│   ├── settings.py          # Main settings (Supabase-ready)
│   ├── urls.py              # URL routing
│   ├── wsgi.py              # WSGI config
│   └── asgi.py              # ASGI config
├── accounts/                 # User management app
│   ├── models.py
│   ├── views.py
│   ├── serializers.py
│   ├── urls.py
│   └── management/
│       └── commands/
│           └── init_data.py # Initialize sample data
├── faculty/                  # Faculty management app
├── rooms/                    # Room management app
├── batches/                  # Batch management app
├── subjects/                 # Subject management app
├── timetables/               # Timetable management app
│   └── services.py          # Timetable generation logic
├── conflicts/                # Conflict resolution app
│   └── services.py           # Conflict detection logic
├── manage.py                 # Django management script
├── requirements.txt          # Python dependencies
├── .env.example              # Environment variables template
├── start.bat                  # Windows startup script
└── start.sh                   # Linux/Mac startup script
```

## 🔐 Authentication

The API uses JWT (JSON Web Tokens) for authentication via `djangorestframework-simplejwt`.

### Default Users (created by init_data)

- **Admin**: 
  - Email: `admin@college.edu`
  - Password: `admin123`
  
- **Teacher**: 
  - Email: `teacher@college.edu`
  - Password: `teacher123`

### Authentication Endpoints

- `POST /api/v1/auth/login/` - Login and get tokens
- `POST /api/v1/auth/refresh/` - Refresh access token
- `POST /api/v1/auth/register/` - Register new user

### Using JWT Tokens

Include the token in the Authorization header:
```
Authorization: Bearer <your_access_token>
```

## 📡 API Endpoints

All endpoints are prefixed with `/api/v1/`

### Authentication
- `POST /api/v1/auth/register/` - Register new user
- `POST /api/v1/auth/login/` - Login and get token
- `GET /api/v1/users/me/` - Get current user info

### Faculty
- `GET /api/v1/faculty/` - List all faculty
- `POST /api/v1/faculty/` - Create faculty (admin)
- `GET /api/v1/faculty/{id}/` - Get faculty details
- `PUT /api/v1/faculty/{id}/` - Update faculty (admin)
- `DELETE /api/v1/faculty/{id}/` - Delete faculty (admin)

### Rooms
- `GET /api/v1/rooms/` - List all rooms
- `POST /api/v1/rooms/` - Create room (admin)
- `PUT /api/v1/rooms/{id}/` - Update room (admin)
- `DELETE /api/v1/rooms/{id}/` - Delete room (admin)

### Batches
- `GET /api/v1/batches/` - List all batches
- `POST /api/v1/batches/` - Create batch (admin)
- `PUT /api/v1/batches/{id}/` - Update batch (admin)
- `DELETE /api/v1/batches/{id}/` - Delete batch (admin)

### Subjects
- `GET /api/v1/subjects/` - List all subjects
- `POST /api/v1/subjects/` - Create subject (admin)
- `DELETE /api/v1/subjects/{id}/` - Delete subject (admin)

### Timetables
- `GET /api/v1/timetables/` - List timetables
- `GET /api/v1/timetables/{id}/` - Get timetable details
- `POST /api/v1/timetables/generate/` - Generate new timetable
- `POST /api/v1/timetables/` - Create timetable manually
- `PATCH /api/v1/timetables/{id}/approve/` - Approve timetable (admin)
- `DELETE /api/v1/timetables/{id}/` - Delete timetable

### Conflicts
- `GET /api/v1/conflicts/` - List conflicts
- `GET /api/v1/conflicts/{id}/` - Get conflict details
- `POST /api/v1/conflicts/{id}/resolve/` - Resolve conflict (admin)

## 🗄️ Database Configuration

### SQLite (Development - Default)

```env
DATABASE_URL=sqlite:///./edugrid.db
```

### PostgreSQL / Supabase (Production)

```env
DATABASE_URL=postgresql://user:password@host:port/database
```

For Supabase, use the connection string from your Supabase project settings.

The database configuration uses `dj-database-url` which automatically parses the connection string.

## 🔄 Supabase Migration

See `../SUPABASE_MIGRATION.md` for detailed migration instructions.

Quick steps:
1. Update `DATABASE_URL` in `.env` with your Supabase connection string
2. Run `python manage.py migrate`
3. Run `python manage.py init_data`

## 🛠️ Management Commands

### Initialize Sample Data
```bash
python manage.py init_data
```

### Create Superuser
```bash
python manage.py createsuperuser
```

### Run Migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### Django Shell
```bash
python manage.py shell
```

## 🔧 Configuration

Edit `.env` file to configure:

- `SECRET_KEY` - Django secret key (change in production!)
- `DEBUG` - Debug mode (True/False)
- `DATABASE_URL` - Database connection string
- `CORS_ORIGINS` - Allowed CORS origins (comma-separated)
- `ALLOWED_HOSTS` - Allowed hosts (comma-separated)

### Supabase Configuration (Optional)

- `SUPABASE_URL` - Supabase project URL
- `SUPABASE_KEY` - Supabase anon key
- `SUPABASE_SERVICE_KEY` - Supabase service role key

## 📝 Adding New Features

The project is structured with Django apps for modularity:

1. **Create a new app**:
   ```bash
   python manage.py startapp your_app_name
   ```

2. **Add to INSTALLED_APPS** in `edugrid_backend/settings.py`

3. **Create models, serializers, views, and URLs**

4. **Run migrations**:
   ```bash
   python manage.py makemigrations your_app_name
   python manage.py migrate
   ```

## 🧪 Testing

Test the API using:

1. **Django Admin**: http://localhost:8000/admin
2. **cURL**:
   ```bash
   curl -X POST "http://localhost:8000/api/v1/auth/login/" \
     -H "Content-Type: application/json" \
     -d '{"email":"admin@college.edu","password":"admin123"}'
   ```

## 🐛 Troubleshooting

- **Database errors**: Make sure to run `python manage.py migrate` first
- **Import errors**: Ensure virtual environment is activated
- **Port already in use**: Change port: `python manage.py runserver 8001`
- **CORS errors**: Check `CORS_ORIGINS` in `.env`

## 📚 Additional Resources

- [Django Documentation](https://docs.djangoproject.com/)
- [Django REST Framework](https://www.django-rest-framework.org/)
- [Supabase Documentation](https://supabase.com/docs)

