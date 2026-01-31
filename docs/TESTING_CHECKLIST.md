# Testing Checklist - EduGrid

Use this checklist to verify all features are working correctly.

## Pre-Setup Verification

- [ ] Backend server runs on http://localhost:8000
- [ ] Frontend server runs on http://localhost:3000
- [ ] No console errors in browser
- [ ] No CORS errors in browser console
- [ ] Database initialized with sample data

## Authentication Tests

### Login
- [ ] Admin login works with `admin@college.edu` / `admin123`
- [ ] Teacher login works with `teacher@college.edu` / `teacher123`
- [ ] Invalid credentials show error message
- [ ] Token is stored in localStorage after login
- [ ] Redirects to correct dashboard based on role

### Registration
- [ ] New user registration works
- [ ] Password validation works
- [ ] Email uniqueness enforced
- [ ] Role selection works (admin/teacher)

### Session Management
- [ ] Token persists on page refresh
- [ ] Logout clears token
- [ ] Protected routes require authentication

## Faculty Management Tests

### View Faculty
- [ ] Faculty list loads correctly
- [ ] All faculty members displayed
- [ ] Faculty details shown (name, ID, subject)

### Create Faculty (Admin Only)
- [ ] Create new faculty works
- [ ] Validation for required fields
- [ ] Faculty ID uniqueness enforced
- [ ] Success message displayed

### Update Faculty (Admin Only)
- [ ] Edit faculty information works
- [ ] Changes saved correctly
- [ ] Updated data reflected immediately

### Delete Faculty (Admin Only)
- [ ] Delete faculty works
- [ ] Confirmation before deletion
- [ ] Faculty removed from list

## Room Management Tests

### View Rooms
- [ ] Room list loads correctly
- [ ] Room details shown (code, capacity, type)

### Create/Update/Delete Rooms (Admin Only)
- [ ] Create room works
- [ ] Update room works
- [ ] Delete room works
- [ ] Room code uniqueness enforced

## Batch Management Tests

### View Batches
- [ ] Batch list loads correctly
- [ ] Batch details shown (code, program, year, section)

### Create/Update/Delete Batches (Admin Only)
- [ ] Create batch works
- [ ] Update batch works
- [ ] Delete batch works

## Subject Management Tests

### View Subjects
- [ ] Subject list loads correctly
- [ ] All subjects displayed

### Create/Delete Subjects (Admin Only)
- [ ] Create subject works
- [ ] Delete subject works

## Timetable Generation Tests

### Generate Timetable
- [ ] Select batch for timetable generation
- [ ] Enter timetable title
- [ ] Generate button works
- [ ] Timetable generated successfully
- [ ] Timetable cells populated correctly
- [ ] Days and periods displayed correctly

### View Timetable
- [ ] Generated timetable displays correctly
- [ ] All cells show subject, room, faculty
- [ ] Empty slots shown correctly
- [ ] Timetable formatted properly

### Timetable Approval (Admin Only)
- [ ] Approve button works
- [ ] Timetable marked as approved
- [ ] Approved timetables visible to teachers

### Delete Timetable
- [ ] Delete timetable works
- [ ] Only owner or admin can delete
- [ ] Confirmation before deletion

## Conflict Detection Tests

### Automatic Conflict Detection
- [ ] Conflicts detected after generation
- [ ] Room overlap conflicts detected
- [ ] Faculty double-booking conflicts detected
- [ ] Conflict details shown correctly

### View Conflicts
- [ ] Conflict list loads
- [ ] Filter by timetable works
- [ ] Filter by resolved status works
- [ ] Conflict details displayed

### Resolve Conflicts (Admin Only)
- [ ] Resolve conflict works
- [ ] Conflict marked as resolved
- [ ] Resolved conflicts filtered correctly

## Dashboard Tests

### Admin Dashboard
- [ ] Dashboard loads correctly
- [ ] Welcome message shown
- [ ] Awaiting approval table shows timetables
- [ ] Subjects list displayed
- [ ] Quick actions work

### Teacher Dashboard
- [ ] Dashboard loads correctly
- [ ] Personal schedule displayed
- [ ] Classes today count shown
- [ ] Approved timetables accessible

## Data Input Tests

### Faculty Input
- [ ] Faculty table loads from API
- [ ] Edit faculty inline works
- [ ] Save changes works
- [ ] Data persists after refresh

## API Integration Tests

### API Endpoints
- [ ] `/api/v1/auth/login/` - Works
- [ ] `/api/v1/auth/register/` - Works
- [ ] `/api/v1/faculty/` - Works
- [ ] `/api/v1/rooms/` - Works
- [ ] `/api/v1/batches/` - Works
- [ ] `/api/v1/subjects/` - Works
- [ ] `/api/v1/timetables/` - Works
- [ ] `/api/v1/timetables/generate/` - Works
- [ ] `/api/v1/conflicts/` - Works

### API Authentication
- [ ] JWT token included in requests
- [ ] Unauthorized requests rejected
- [ ] Token refresh works

### API Error Handling
- [ ] 400 errors handled gracefully
- [ ] 401 errors handled gracefully
- [ ] 403 errors handled gracefully
- [ ] 404 errors handled gracefully
- [ ] 500 errors handled gracefully

## Algorithm Tests

### Timetable Generation Algorithm
- [ ] Generates timetables without conflicts (when possible)
- [ ] Respects fixed classes
- [ ] Respects faculty availability
- [ ] Respects leaves
- [ ] Assigns appropriate rooms
- [ ] Distributes classes evenly

### Conflict Detection Algorithm
- [ ] Detects room overlaps
- [ ] Detects faculty double-booking
- [ ] Provides suggested solutions
- [ ] Marks conflicts correctly

## Performance Tests

### Load Times
- [ ] Pages load within 2 seconds
- [ ] API calls complete within 1 second
- [ ] No memory leaks
- [ ] Smooth scrolling

### Data Handling
- [ ] Large lists paginated correctly
- [ ] Search/filter works efficiently
- [ ] No unnecessary API calls

## Browser Compatibility

- [ ] Works in Chrome
- [ ] Works in Firefox
- [ ] Works in Safari
- [ ] Works in Edge
- [ ] Mobile responsive

## Security Tests

- [ ] Passwords not visible in network requests
- [ ] Tokens stored securely
- [ ] Admin-only features protected
- [ ] Teacher-only features protected
- [ ] SQL injection prevented
- [ ] XSS attacks prevented

## Documentation

- [ ] README.md complete
- [ ] SETUP_GUIDE.md complete
- [ ] API_INTEGRATION.md complete
- [ ] Code comments present
- [ ] Error messages helpful

## Notes

Document any issues found during testing:

1. 
2. 
3. 

## Test Results

- **Date**: ___________
- **Tester**: ___________
- **Overall Status**: ⬜ Pass ⬜ Fail ⬜ Needs Fix
- **Critical Issues**: ___________
- **Minor Issues**: ___________

