# Copilot instructions for contributors (concise)

These instructions help an AI coding agent be immediately productive in the EduGrid repository.

1) Big picture
- Frontend: Next.js TypeScript App Router in `src/` (routes under `src/app`). UI components live in `src/components/`. Global app config is in `src/lib/config.ts` and the API client in `src/lib/api.ts`.
- Backend: Django (Django REST Framework) in `backend/`. Apps are domain-oriented (`accounts`, `faculty`, `rooms`, `batches`, `subjects`, `timetables`, `conflicts`). Business logic lives in app `services.py` files (notably `backend/timetables/services.py` and `backend/conflicts/services.py`).

2) Dev workflows & commands (explicit)
- Frontend: run from repo root:
  - `npm install` then `npm run dev` (starts Next dev with Turbopack, default port 3000).
  - Build: `npm run build`; Prod: `npm run start`.
- Backend (Windows):
  - `cd backend`
  - Create venv: `python -m venv venv` then `venv\Scripts\activate`.
  - `pip install -r requirements.txt`
  - Migrate: `python manage.py migrate` and seed sample data: `python manage.py init_data`.
  - Run server: `python manage.py runserver` or use `start.bat` on Windows.
- Env files:
  - Frontend: `.env.local` — set `NEXT_PUBLIC_API_URL` (default `http://localhost:8000`). See `src/lib/config.ts` for usage.
  - Backend: `backend/.env` (copy `.env.example`): set `DATABASE_URL`, `SECRET_KEY`, `CORS_ORIGINS`.

3) Authentication & API patterns
- API base: `config.apiBase` -> `${NEXT_PUBLIC_API_URL}/api/v1`. See `src/lib/config.ts`.
- Token key in the browser: localStorage key `auth_token` (managed in `src/lib/api.ts`). Header format: `Authorization: Bearer <token>`.
- Use `src/lib/api.ts` helper `apiRequest()` or the exported `*API` objects (`authAPI`, `timetablesAPI`, etc.) when adding or changing client code.

4) Where to change behavior (common edit points)
- Add new REST endpoints: create models/serializers/views in the appropriate Django app (e.g. `backend/subjects/`) and register routes in the app `urls.py` and project `edugrid_backend/urls.py`.
- Complex domain logic: extend or modify `services.py` inside the relevant app (timetabling algorithm and conflict resolution live in `backend/timetables/services.py` and `backend/conflicts/services.py`). Prefer adding small, well-tested helper functions there.
- Frontend routing/UX: modify files under `src/app/` (App Router). For global UI behavior, check `src/app/layout.tsx` and `src/app/globals.css`.

5) Project-specific conventions & patterns
- Domain-oriented Django apps: each domain (batches, rooms, faculty) has its own `models.py`, `serializers.py`, `views.py`, `urls.py` and sometimes `services.py` for business logic.
- Initialization: `python manage.py init_data` seeds default users and test data — use the sample credentials in `README.md` for debugging.
- Token lifecycle: frontend stores `access_token` in `auth_token` and uses `apiRequest()` which automatically attaches the header unless `skipAuth: true` is passed. When adding client calls that must not include auth, set `skipAuth`.
- Frontend search/autocomplete components call backend search endpoints (see `src/components/CourseAutocomplete.tsx` and `SubjectAutocomplete.tsx`) — prefer the `*API.search()` helpers.

6) Integration & external dependencies
- Database: default SQLite for dev (`DATABASE_URL=sqlite:///./edugrid.db`), project is Supabase/Postgres-ready. See `SUPABASE_MIGRATION.md` before switching DB.
- Auth: JWT via `djangorestframework-simplejwt` (backend). All non-auth endpoints expect JWT in `Authorization` header.

7) Files to consult when you need context (quick map)
- Root: `README.md`, `QUICK_START.md`, `SETUP_GUIDE.md`, `COMPLETE_SETUP.md` — environment & quick-start
- Frontend: `src/lib/api.ts`, `src/lib/config.ts`, `src/app/layout.tsx`, `src/components/` (UI patterns)
- Backend: `backend/manage.py`, `backend/requirements.txt`, `backend/start.bat|start.sh`, `backend/edugrid_backend/settings.py`, `backend/*/views.py`, `backend/*/serializers.py`, `backend/*/services.py` (domain logic)

8) Helpful examples to follow
- To add a new frontend call:
  - Create a helper in `src/lib/api.ts` following existing `*API` objects (use `apiRequest()`), then call from component.
- To add a new backend endpoint:
  - Add model -> serializer -> viewset -> `urls.py`, then run `makemigrations` + `migrate`, and optionally update `init_data` to seed test data.

9) Safety & tests
- There are no dedicated test suites in the repo; keep backend changes isolated, run migrations locally, and use `python manage.py init_data` to recreate sample data for manual testing.

10) When in doubt (where to look first)
- For UI issues: `src/components/*` and `src/app/*`.
- For API/DB issues: `backend/*/views.py`, `backend/*/serializers.py`, `backend/*/services.py`, and `backend/manage.py` commands.

If you want I can refine sections with concrete code snippets (e.g., a template for adding an API endpoint or a sample frontend request). Any unclear or missing parts you'd like me to expand?
