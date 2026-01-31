# Quick Start Guide - EduGrid

Get up and running in 5 minutes!

## 🚀 Fast Setup

### 1. Backend (Terminal 1)

```bash
cd backend
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate    # macOS/Linux
pip install -r requirements.txt
python manage.py migrate
python manage.py init_data
python manage.py runserver
```

✅ Backend running on http://localhost:8000

### 2. Frontend (Terminal 2)

```bash
# In project root
npm install
# Create .env.local with: NEXT_PUBLIC_API_URL=http://localhost:8000
npm run dev
```

✅ Frontend running on http://localhost:3000

### 3. Login

- Open http://localhost:3000
- Login with:
  - **Admin**: `admin@college.edu` / `admin123`
  - **Teacher**: `teacher@college.edu` / `teacher123`

## ✅ Verify It Works

1. **Login** - Should redirect to dashboard
2. **View Faculty** - Go to Input Data, see faculty list
3. **Generate Timetable** - Create timetable, check for conflicts
4. **View Conflicts** - Check conflict resolution page

## 🐛 Quick Fixes

**Backend won't start?**
```bash
cd backend
python manage.py migrate
```

**Frontend can't connect?**
- Check `.env.local` has: `NEXT_PUBLIC_API_URL=http://localhost:8000`
- Restart frontend server

**CORS errors?**
- Check backend `.env` has: `CORS_ORIGINS=http://localhost:3000`

## 📚 Full Documentation

- `SETUP_GUIDE.md` - Complete setup instructions
- `TESTING_CHECKLIST.md` - Test all features
- `backend/README.md` - Backend details
- `API_INTEGRATION.md` - API usage guide

