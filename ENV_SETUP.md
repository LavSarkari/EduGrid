# Environment Setup

## Frontend Environment Variables

Create a `.env.local` file in the root directory with the following:

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

### For Production

```env
NEXT_PUBLIC_API_URL=https://your-api-domain.com
```

## Backend Environment Variables

Create a `.env` file in the `backend` directory (see `backend/.env.example`):

```env
DATABASE_URL=sqlite:///./edugrid.db
SECRET_KEY=your-secret-key-change-this-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
CORS_ORIGINS=http://localhost:3000,http://127.0.0.1:3000
HOST=0.0.0.0
PORT=8000
```

## Quick Setup

1. **Frontend**: Copy `.env.example` to `.env.local` (if it exists) or create it manually
2. **Backend**: Copy `backend/.env.example` to `backend/.env` and update values as needed

## Notes

- `.env.local` is git-ignored and used for local development
- `NEXT_PUBLIC_*` variables are exposed to the browser in Next.js
- Backend `.env` should never be committed to version control

