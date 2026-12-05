# VoiceBeyond - Common Entry (Step 0.1)

Backend: FastAPI + SQLAlchemy + Alembic + PostgreSQL
Frontend: React (Vite)

## 1. Database (once)
Run in psql / pgAdmin as the postgres user:

    CREATE USER vb_user WITH PASSWORD 'vb_password_change_me';
    CREATE DATABASE voicebeyond OWNER vb_user;

## 2. Backend
    cd backend
    python -m venv venv
    venv\Scripts\activate          (Mac/Linux: source venv/bin/activate)
    pip install -r requirements.txt
    copy .env.example .env         (Mac/Linux: cp .env.example .env)   <- then edit the password if you changed it
    alembic upgrade head
    uvicorn app.main:app --reload

Check: http://localhost:8000/api/health  and  http://localhost:8000/docs

## 3. Frontend
    cd frontend
    npm install
    copy .env.example .env         (Mac/Linux: cp .env.example .env)
    npm run dev

Check: http://localhost:5173 shows "API: ok, DB: connected"

## Adding tables later
1. Create a new file in backend/app/models/
2. Add one import line in backend/app/models/__init__.py
3. alembic revision --autogenerate -m "describe change"
4. alembic upgrade head
