#!/usr/bin/env bash
# init-dev.sh - POSIX init script for EduGrid (Linux / macOS)
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT_DIR"

echo "Installing frontend dependencies (npm)..."
if [ -f package.json ]; then
  npm install
else
  echo "package.json not found in repo root. Skipping npm install." >&2
fi

echo "Setting up backend virtualenv..."
if [ ! -d backend/venv ]; then
  python3 -m venv backend/venv
else
  echo "backend/venv already exists; reusing."
fi

VENV_PIP="${ROOT_DIR}/backend/venv/bin/pip"
VENV_PYTHON="${ROOT_DIR}/backend/venv/bin/python"
if [ -x "$VENV_PIP" ]; then
  echo "Installing backend Python dependencies..."
  "$VENV_PIP" install --upgrade pip
  "$VENV_PIP" install -r backend/requirements.txt
else
  echo "pip not found in venv. Ensure Python is installed." >&2
fi

if [ ! -f backend/.env ]; then
  if [ -f backend/.env.example ]; then
    cp backend/.env.example backend/.env
    echo "Copied backend/.env.example -> backend/.env"
  else
    cat > backend/.env <<EOF
SECRET_KEY=change-me
DEBUG=True
DATABASE_URL=sqlite:///./edugrid.db
CORS_ORIGINS=http://localhost:3000
EOF
    echo "Wrote minimal backend/.env"
  fi
else
  echo "backend/.env exists; leaving unchanged."
fi

if [ ! -f .env.local ]; then
  echo "NEXT_PUBLIC_API_URL=http://localhost:8000" > .env.local
  echo "Created .env.local"
else
  echo ".env.local exists; leaving unchanged."
fi

if [ -x "$VENV_PYTHON" ]; then
  (cd backend && "$VENV_PYTHON" manage.py migrate && "$VENV_PYTHON" manage.py init_data)
else
  echo "venv Python not found; cannot run migrations/init_data." >&2
fi

echo "Initialization finished. Start frontend: npm run dev; backend: ./start.sh or cd backend && venv/bin/python manage.py runserver"
