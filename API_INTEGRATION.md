# API Integration Guide

This document explains how the frontend integrates with the backend API.

## API Client

The API client is located in `src/lib/api.ts` and provides functions for all backend endpoints.

### Usage Example

```typescript
import { authAPI, facultyAPI, timetablesAPI } from "@/lib/api";

// Login
const response = await authAPI.login("admin@college.edu", "admin123");
// Token is automatically stored in localStorage

// Get all faculty
const faculty = await facultyAPI.getAll();

// Generate timetable
const timetable = await timetablesAPI.generate({
  batch_id: 1,
  title: "CSE-2 Week 12",
  week: "Week 12"
});
```

## Available API Modules

### Authentication (`authAPI`)
- `login(email, password)` - Login and get token
- `register(email, password, full_name, role)` - Register new user
- `getCurrentUser()` - Get current authenticated user
- `logout()` - Clear token

### Faculty (`facultyAPI`)
- `getAll()` - Get all faculty
- `getById(id)` - Get faculty by ID
- `create(faculty)` - Create new faculty
- `update(id, faculty)` - Update faculty
- `delete(id)` - Delete faculty

### Rooms (`roomsAPI`)
- `getAll()` - Get all rooms
- `create(room)` - Create new room
- `update(id, room)` - Update room
- `delete(id)` - Delete room

### Batches (`batchesAPI`)
- `getAll()` - Get all batches
- `create(batch)` - Create new batch
- `update(id, batch)` - Update batch
- `delete(id)` - Delete batch

### Subjects (`subjectsAPI`)
- `getAll()` - Get all subjects
- `create(subject)` - Create new subject
- `delete(id)` - Delete subject

### Timetables (`timetablesAPI`)
- `getAll(batch_id?)` - Get all timetables (optionally filtered by batch)
- `getById(id)` - Get timetable by ID
- `generate(data)` - Generate new timetable
- `create(data)` - Create timetable manually
- `approve(id)` - Approve timetable (admin only)
- `delete(id)` - Delete timetable

### Conflicts (`conflictsAPI`)
- `getAll(timetable_id?, is_resolved?)` - Get conflicts
- `getById(id)` - Get conflict by ID
- `resolve(id)` - Resolve conflict

### Users (`usersAPI`)
- `getAll()` - Get all users (admin only)
- `getMe()` - Get current user

## React Hooks

### `useAuth()`
Hook for managing authentication state:

```typescript
import { useAuth } from "@/lib/hooks/useAuth";

function MyComponent() {
  const { user, loading, logout } = useAuth();
  
  if (loading) return <div>Loading...</div>;
  if (!user) return <div>Please login</div>;
  
  return <div>Welcome, {user.full_name}!</div>;
}
```

### `useAPI()`
Hook for fetching data with loading and error states:

```typescript
import { useAPI } from "@/lib/hooks/useAPI";
import { facultyAPI } from "@/lib/api";

function FacultyList() {
  const { data, loading, error, refetch } = useAPI(() => facultyAPI.getAll());
  
  if (loading) return <div>Loading...</div>;
  if (error) return <div>Error: {error}</div>;
  
  return (
    <div>
      {data?.map(f => <div key={f.id}>{f.name}</div>)}
      <button onClick={refetch}>Refresh</button>
    </div>
  );
}
```

## Configuration

API URL is configured via environment variable:

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

The API client automatically uses this URL. Default is `http://localhost:8000`.

## Authentication

All API requests (except login/register) automatically include the JWT token from localStorage in the Authorization header:

```
Authorization: Bearer <token>
```

The token is stored when you call `authAPI.login()` and removed when you call `authAPI.logout()`.

## Error Handling

All API functions throw errors that can be caught:

```typescript
try {
  await facultyAPI.create({ name: "Dr. Smith", subject: "Math" });
} catch (error) {
  console.error("Failed to create faculty:", error.message);
}
```

## Example: Complete Component

```typescript
"use client";

import { useState } from "react";
import { facultyAPI } from "@/lib/api";
import { useAPI } from "@/lib/hooks/useAPI";

export default function FacultyManagement() {
  const { data: faculty, loading, error, refetch } = useAPI(() => facultyAPI.getAll());
  const [newFaculty, setNewFaculty] = useState({ name: "", subject: "" });

  const handleCreate = async () => {
    try {
      await facultyAPI.create({
        faculty_id: `FAC${Date.now()}`,
        name: newFaculty.name,
        subject: newFaculty.subject,
      });
      setNewFaculty({ name: "", subject: "" });
      refetch();
    } catch (err: any) {
      alert(err.message);
    }
  };

  if (loading) return <div>Loading...</div>;
  if (error) return <div>Error: {error}</div>;

  return (
    <div>
      <h2>Faculty</h2>
      <div>
        <input
          value={newFaculty.name}
          onChange={(e) => setNewFaculty({ ...newFaculty, name: e.target.value })}
          placeholder="Name"
        />
        <input
          value={newFaculty.subject}
          onChange={(e) => setNewFaculty({ ...newFaculty, subject: e.target.value })}
          placeholder="Subject"
        />
        <button onClick={handleCreate}>Add</button>
      </div>
      <ul>
        {faculty?.map((f) => (
          <li key={f.id}>{f.name} - {f.subject}</li>
        ))}
      </ul>
    </div>
  );
}
```

