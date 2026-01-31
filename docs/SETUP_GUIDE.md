# Complete Setup Guide - EduGrid

This guide will help you set up both the frontend and backend from scratch.

## Prerequisites

Before starting, ensure you have:

- **Node.js** (v20 or higher) - [Download](https://nodejs.org/)
- **Python** (3.9 or higher) - [Download](https://www.python.org/downloads/)
- **Git** (optional) - [Download](https://git-scm.com/)

## Step 1: Backend Setup (Django)

### 1.1 Navigate to Backend Directory

```bash
cd backend
```

### 1.2 Create Virtual Environment

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 1.3 Install Dependencies

```bash
pip install -r requirements.txt
```

### 1.4 Create Environment File

Create a `.env` file in the `backend` directory:

```env
SECRET_KEY=django-insecure-change-this-in-production
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
DATABASE_URL=sqlite:///./edugrid.db
CORS_ORIGINS=http://localhost:3000,http://127.0.0.1:3000
```

### 1.5 Run Database Migrations

```bash
python manage.py migrate
```

### 1.6 Initialize Sample Data

```bash
python manage.py init_data
```

This creates:
- Admin user: `admin@college.edu` / `admin123`
- Teacher user: `teacher@college.edu` / `teacher123`
- Sample faculty, rooms, batches, and subjects

### 1.7 Start Backend Server

```bash
python manage.py runserver
```

The backend will run on **http://localhost:8000**

**Verify it's working:**
- Visit: http://localhost:8000/api/v1/
- Should see API root or JSON response

## Step 2: Frontend Setup (Next.js)

### 2.1 Navigate to Root Directory

```bash
cd ..  # Go back to project root
```

### 2.2 Install Dependencies

```bash
npm install
# or
yarn install
# or
pnpm install
```

### 2.3 Create Environment File

Create a `.env.local` file in the root directory:

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

### 2.4 Start Frontend Server

```bash
npm run dev
# or
yarn dev
# or
pnpm dev
```

The frontend will run on **http://localhost:3000**

## Step 3: Verify Integration

### 3.1 Test Login

1. Open http://localhost:3000
2. Click "Login"
3. Use credentials:
   - **Admin**: `admin@college.edu` / `admin123`
   - **Teacher**: `teacher@college.edu` / `teacher123`

### 3.2 Test API Connection

Open browser console (F12) and check for:
- No CORS errors
- Successful API calls
- Token stored in localStorage

### 3.3 Test Features

**As Admin:**
- View dashboard
- Manage faculty (Input Data page)
- Generate timetables
- View conflicts
- Approve timetables

**As Teacher:**
- View dashboard
- View approved timetables
- View personal schedule

## Step 4: Troubleshooting

### Backend Issues

**Port 8000 already in use:**
```bash
python manage.py runserver 8001
```
Then update `.env.local`: `NEXT_PUBLIC_API_URL=http://localhost:8001`

**Database errors:**
```bash
# Delete database and recreate
rm edugrid.db  # or delete manually
python manage.py migrate
python manage.py init_data
```

**Import errors:**
- Ensure virtual environment is activated
- Reinstall dependencies: `pip install -r requirements.txt`

**CORS errors:**
- Check `CORS_ORIGINS` in `backend/.env`
- Ensure frontend URL is included

### Frontend Issues

**API connection errors:**
- Verify backend is running on port 8000
- Check `.env.local` has correct `NEXT_PUBLIC_API_URL`
- Restart frontend server after changing `.env.local`

**Build errors:**
```bash
# Clear cache and reinstall
rm -rf .next node_modules
npm install
npm run dev
```

**TypeScript errors:**
- Run: `npm run lint` to see issues
- Most should auto-fix

## Step 5: Development Workflow

### Running Both Servers

**Terminal 1 (Backend):**
```bash
cd backend
venv\Scripts\activate  # Windows
# or
source venv/bin/activate  # macOS/Linux
python manage.py runserver
```

**Terminal 2 (Frontend):**
```bash
npm run dev
```

### Making Changes

1. **Backend changes**: Restart Django server (Ctrl+C, then run again)
2. **Frontend changes**: Next.js auto-reloads on save
3. **Database changes**: Run migrations
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

## Step 6: Testing Features

### Test Timetable Generation

1. Login as admin
2. Go to "Create Timetable"
3. Select a batch
4. Click "Generate Timetable"
5. Check for conflicts
6. Approve timetable

### Test Conflict Resolution

1. Generate a timetable
2. Go to "Conflict Resolution"
3. View detected conflicts
4. Resolve conflicts

### Test Faculty Management

1. Go to "Input Data"
2. Edit faculty information
3. Save changes
4. Verify updates

## Step 7: Production Preparation

### Backend

1. Update `.env`:
   ```env
   DEBUG=False
   SECRET_KEY=<strong-random-key>
   ALLOWED_HOSTS=your-domain.com
   DATABASE_URL=<production-database-url>
   ```

2. Collect static files:
   ```bash
   python manage.py collectstatic
   ```

### Frontend

1. Update `.env.local`:
   ```env
   NEXT_PUBLIC_API_URL=https://your-api-domain.com
   ```

2. Build:
   ```bash
   npm run build
   npm run start
   ```

## Quick Reference

### Default Credentials

- **Admin**: `admin@college.edu` / `admin123`
- **Teacher**: `teacher@college.edu` / `teacher123`

### Important URLs

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **Django Admin**: http://localhost:8000/admin
- **API Root**: http://localhost:8000/api/v1/

### Key Commands

**Backend:**
```bash
python manage.py runserver          # Start server
python manage.py migrate            # Run migrations
python manage.py init_data         # Initialize data
python manage.py createsuperuser   # Create admin
```

**Frontend:**
```bash
npm run dev      # Development server
npm run build    # Production build
npm run start    # Production server
npm run lint     # Check code quality
```

## Need Help?

- Check `backend/README.md` for backend details
- Check `README.md` for project overview
- Check `API_INTEGRATION.md` for API usage
- Check `SUPABASE_MIGRATION.md` for Supabase setup

