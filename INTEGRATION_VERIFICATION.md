# Frontend-Backend Integration Verification

This document verifies that all frontend API calls match the backend endpoints.

## ✅ Verified API Endpoints

### Authentication
- ✅ `POST /api/v1/auth/login/` - Frontend: `authAPI.login()`
- ✅ `POST /api/v1/auth/register/` - Frontend: `authAPI.register()`
- ✅ `GET /api/v1/users/me/` - Frontend: `authAPI.getCurrentUser()`
- ✅ `POST /api/v1/auth/refresh/` - Available for token refresh

### Faculty
- ✅ `GET /api/v1/faculty/` - Frontend: `facultyAPI.getAll()`
- ✅ `GET /api/v1/faculty/{id}/` - Frontend: `facultyAPI.getById()`
- ✅ `POST /api/v1/faculty/` - Frontend: `facultyAPI.create()`
- ✅ `PUT /api/v1/faculty/{id}/` - Frontend: `facultyAPI.update()`
- ✅ `DELETE /api/v1/faculty/{id}/` - Frontend: `facultyAPI.delete()`

### Rooms
- ✅ `GET /api/v1/rooms/` - Frontend: `roomsAPI.getAll()`
- ✅ `POST /api/v1/rooms/` - Frontend: `roomsAPI.create()`
- ✅ `PUT /api/v1/rooms/{id}/` - Frontend: `roomsAPI.update()`
- ✅ `DELETE /api/v1/rooms/{id}/` - Frontend: `roomsAPI.delete()`

### Batches
- ✅ `GET /api/v1/batches/` - Frontend: `batchesAPI.getAll()`
- ✅ `POST /api/v1/batches/` - Frontend: `batchesAPI.create()`
- ✅ `PUT /api/v1/batches/{id}/` - Frontend: `batchesAPI.update()`
- ✅ `DELETE /api/v1/batches/{id}/` - Frontend: `batchesAPI.delete()`

### Subjects
- ✅ `GET /api/v1/subjects/` - Frontend: `subjectsAPI.getAll()`
- ✅ `POST /api/v1/subjects/` - Frontend: `subjectsAPI.create()`
- ✅ `DELETE /api/v1/subjects/{id}/` - Frontend: `subjectsAPI.delete()`

### Timetables
- ✅ `GET /api/v1/timetables/?batch_id={id}` - Frontend: `timetablesAPI.getAll()`
- ✅ `GET /api/v1/timetables/{id}/` - Frontend: `timetablesAPI.getById()`
- ✅ `POST /api/v1/timetables/generate/` - Frontend: `timetablesAPI.generate()`
- ✅ `POST /api/v1/timetables/` - Frontend: `timetablesAPI.create()`
- ✅ `PATCH /api/v1/timetables/{id}/approve/` - Frontend: `timetablesAPI.approve()`
- ✅ `DELETE /api/v1/timetables/{id}/` - Frontend: `timetablesAPI.delete()`

### Conflicts
- ✅ `GET /api/v1/conflicts/?timetable_id={id}&is_resolved={bool}` - Frontend: `conflictsAPI.getAll()`
- ✅ `GET /api/v1/conflicts/{id}/` - Frontend: `conflictsAPI.getById()`
- ✅ `POST /api/v1/conflicts/{id}/resolve/` - Frontend: `conflictsAPI.resolve()`

### Users
- ✅ `GET /api/v1/users/` - Frontend: `usersAPI.getAll()`
- ✅ `GET /api/v1/users/me/` - Frontend: `usersAPI.getMe()`

## 🔧 Configuration

### Frontend
- API Base URL: `http://localhost:8000/api/v1` (from `.env.local`)
- Token Storage: `localStorage.getItem('auth_token')`
- Token Header: `Authorization: Bearer <token>`

### Backend
- CORS Origins: `http://localhost:3000,http://127.0.0.1:3000`
- JWT Authentication: Enabled
- Token Lifetime: 30 minutes

## ✅ Integration Status

All endpoints are properly connected and verified!

## 🧪 Test Commands

### Test Login
```bash
curl -X POST http://localhost:8000/api/v1/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@college.edu","password":"admin123"}'
```

### Test Faculty List (with token)
```bash
curl http://localhost:8000/api/v1/faculty/ \
  -H "Authorization: Bearer <your_token>"
```

### Test Timetable Generation (with token)
```bash
curl -X POST http://localhost:8000/api/v1/timetables/generate/ \
  -H "Authorization: Bearer <your_token>" \
  -H "Content-Type: application/json" \
  -d '{"batch_id":1,"title":"Test Timetable"}'
```

## 📝 Notes

- All endpoints use trailing slashes (Django REST Framework standard)
- JWT tokens are automatically included in requests
- Error handling is consistent across all endpoints
- Response formats match between frontend and backend

