# EduGrid - Detailed Setup Guide

Complete installation and configuration instructions for development and production.

---

## Prerequisites

### System Requirements
- **OS**: Windows 10/11, macOS, or Linux
- **RAM**: Minimum 4GB
- **Disk**: 2GB free space

### Software Required
- **Python**: 3.10 or higher ([Download](https://www.python.org/downloads/))
- **Node.js**: 18.x or higher ([Download](https://nodejs.org/))
- **Git**: Latest version ([Download](https://git-scm.com/))
- **PostgreSQL** (Optional, for production): 14+ ([Download](https://www.postgresql.org/download/))

---

## Quick Setup (5 Minutes)

### 1. Clone Repository
```bash
git clone https://github.com/your-org/edugrid.git
cd edugrid
```

### 2. Backend Setup
```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# For Windows:
venv\Scripts\activate
# For Mac/Linux:
# source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run migrations
python manage.py migrate

# Load demo data
python scripts/flush_and_seed_sms.py

# Create superuser (optional)
python manage.py createsuperuser

# Start server
python manage.py runserver
```

**Backend running at**: http://localhost:8000

### 3. Frontend Setup
```bash
# Open new terminal, go to project root
cd edugrid

# Install dependencies
npm install

# Start development server
npm run dev
```

**Frontend running at**: http://localhost:3000

---

## Detailed Backend Setup

### Step 1: Python Environment

#### Install Python 3.10+
1. Download from python.org
2. During installation:
   - ✅ Check "Add Python to PATH"
   - ✅ Check "Install pip"

#### Verify Installation
```bash
python --version  # Should show 3.10 or higher
pip --version     # Should show pip version
```

### Step 2: Virtual Environment

#### Create Virtual Environment
```bash
cd backend
python -m venv venv
```

This creates a folder `venv/` with isolated Python environment.

#### Activate Virtual Environment

**Windows (PowerShell)**:
```bash
venv\Scripts\activate
```

**Windows (CMD)**:
```bash
venv\Scripts\activate.bat
```

**Mac/Linux**:
```bash
source venv/bin/activate
```

You should see `(venv)` in your terminal prompt.

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

**Core Dependencies**:
- Django 4.2
- Django REST Framework
- djangorestframework-simplejwt
- django-cors-headers
- psycopg2-binary (for PostgreSQL)
- Pillow (for image handling)

### Step 4: Database Configuration

#### Option A: SQLite (Development - Default)
No configuration needed! Django uses SQLite by default.

#### Option B: PostgreSQL (Production)

1. **Install PostgreSQL**
2. **Create Database**:
```sql
CREATE DATABASE edugrid;
CREATE USER edugrid_user WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE edugrid TO edugrid_user;
```

3. **Update `backend/edugrid_backend/settings.py`**:
```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'edugrid',
        'USER': 'edugrid_user',
        'PASSWORD': 'your_password',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
```

### Step 5: Run Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

This creates all database tables.

### Step 6: Load Demo Data

```bash
# Option 1: SMS Lucknow data
python scripts/flush_and_seed_sms.py

# Option 2: Quick check (no data load)
python scripts/quick_check.py
```

### Step 7: Create Admin User (Optional)

```bash
python manage.py createsuperuser
```

Follow prompts to create admin account.

### Step 8: Start Server

```bash
python manage.py runserver
```

Or specify port:
```bash
python manage.py runserver 8080
```

**Verify**: Visit http://localhost:8000/api/v1/

---

## Detailed Frontend Setup

### Step 1: Node.js Installation

1. Download from nodejs.org
2. Install (includes npm)
3. Verify:
```bash
node --version  # Should show v18+
npm --version   # Should show v9+
```

### Step 2: Install Dependencies

```bash
cd edugrid  # Project root
npm install
```

This installs all packages from `package.json`:
- Next.js 14
- React 18
- Tailwind CSS
- Axios
- React Icons

### Step 3: Environment Variables

Create `.env.local` in project root:
```bash
NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1
```

### Step 4: Start Development Server

```bash
npm run dev
```

**Verify**: Visit http://localhost:3000

---

## Production Deployment

### Backend (Django)

#### 1. Update Settings
```python
# edugrid_backend/settings.py

DEBUG = False
ALLOWED_HOSTS = ['yourdomain.com', 'www.yourdomain.com']

# Use PostgreSQL
DATABASES = { ... }  # See above

# Static files
STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles')
```

#### 2. Collect Static Files
```bash
python manage.py collectstatic
```

#### 3. Deploy Options

**Option A: Railway**
1. Create account on railway.app
2. Connect GitHub repo
3. Add PostgreSQL database
4. Set environment variables
5. Deploy

**Option B: Render**
1. Create account on render.com
2. New Web Service
3. Connect repo
4. Build command: `pip install -r requirements.txt`
5. Start command: `gunicorn edugrid_backend.wsgi:application`

**Option C: AWS EC2**
1. Launch EC2 instance (Ubuntu)
2. Install Python, PostgreSQL
3. Clone repo
4. Setup Nginx + Gunicorn
5. Configure SSL with Let's Encrypt

### Frontend (Next.js)

#### 1. Update Environment
```bash
# .env.production
NEXT_PUBLIC_API_URL=https://api.yourdomain.com/api/v1
```

#### 2. Build
```bash
npm run build
```

#### 3. Deploy Options

**Option A: Vercel (Recommended)**
1. Connect GitHub repo to Vercel
2. Add environment variable
3. Deploy automatically

**Option B: Netlify**
1. Connect repo
2. Build command: `npm run build`
3. Publish directory: `.next`

---

## Troubleshooting

### Backend Issues

**"Module not found" Error**
```bash
# Make sure venv is activated
venv\Scripts\activate

# Reinstall dependencies
pip install -r requirements.txt
```

**"Port already in use"**
```bash
# Find process on port 8000
netstat -ano | findstr :8000

# Kill process (Windows)
taskkill /PID <PID> /F

# Or use different port
python manage.py runserver 8080
```

**Database migration errors**
```bash
# Reset migrations (CAREFUL - loses data)
python manage.py flush
python manage.py migrate --run-syncdb
```

### Frontend Issues

**"Module not found" Error**
```bash
# Clear cache and reinstall
rm -rf node_modules package-lock.json
npm install
```

**"Port 3000 already in use"**
```bash
# Kill process (Windows)
netstat -ano | findstr :3000
taskkill /PID <PID> /F

# Or use different port
npm run dev -- -p 3001
```

**Build fails**
```bash
# Clear Next.js cache
rm -rf .next
npm run build
```

---

## Development Workflow

### 1. Daily Startup
```bash
# Terminal 1 - Backend
cd backend
venv\Scripts\activate
python manage.py runserver

# Terminal 2 - Frontend
npm run dev
```

### 2. Making Changes

**Backend (Django)**:
- Edit Python files
- Server auto-reloads
- If models changed: `python manage.py makemigrations && python manage.py migrate`

**Frontend (Next.js)**:
- Edit .tsx files
- Browser auto-refreshes
- Changes visible immediately

### 3. Testing
```bash
# Backend tests
python manage.py test

# Frontend tests  
npm test
```

---

## Database Management

### Backup Data
```bash
# SQLite
cp backend/db.sqlite3 backend/db_backup.sqlite3

# PostgreSQL
pg_dump edugrid > backup.sql
```

### Reset Database
```bash
cd backend

# Delete database
rm db.sqlite3  # SQLite only

# Recreate
python manage.py migrate
python scripts/flush_and_seed_sms.py
```

---

## Security Checklist

Before going live:

- [ ] Set `DEBUG = False`
- [ ] Generate new `SECRET_KEY`
- [ ] Use PostgreSQL (not SQLite)
- [ ] Enable HTTPS
- [ ] Set `ALLOWED_HOSTS`
- [ ] Configure CORS properly
- [ ] Use environment variables for secrets
- [ ] Enable rate limiting
- [ ] Regular backups
- [ ] Monitor logs

---

## Next Steps

1. ✅ Setup complete
2. 🔑 Login with demo credentials
3. 🎨 Customize branding
4. 📊 Generate test timetables
5. 👥 Add real data
6. 🚀 Deploy to production

---

**Need help?** Check:
- [API Documentation](API.md)
- [Demo Guide](DEMO.md)
- GitHub Issues
