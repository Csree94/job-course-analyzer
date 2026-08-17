# Job & Course Skill Analyzer

AI-powered skill analysis for jobs and courses, powered by OpenRouter (NVIDIA Nemotron).

Users enter a job title, job description, course name, course description, or a
question (e.g. *"What skills are required for a Data Analyst?"*) and get a
structured report of required skills, tools, and requirements.

## Stack

| Layer    | Technology                                            |
| -------- | ----------------------------------------------------- |
| Frontend | React + TypeScript + Vite + ESLint (`frontend/`)      |
| Backend  | Python + FastAPI (`backend/`)                         |
| Database | SQLite + SQLAlchemy                                   |
| Auth     | JWT (PyJWT) + bcrypt password hashing                 |
| AI       | OpenRouter API (key stays on the backend only)       |

## Features

- Register / login with secure password hashing
- **3 free analyses** per FREE user — enforced by the backend, not just the UI
- Subscribe (demo, no real payments) → SUBSCRIBED = unlimited analyses
- Analysis history stored in SQLite, visible only to the owning user
- Structured results (Technical Skills, Programming Languages, Tools,
  Soft Skills, Education, Experience, Recommended Skills — or the course
  equivalents)

## Setup

### 1. Backend

```bash
cd backend

# Create and activate a virtual environment (Windows)
python -m venv venv
venv\Scripts\activate
# ...or on macOS/Linux: source venv/bin/activate

pip install -r requirements.txt

# Configure environment variables
cp .env.example .env
```

Edit `backend/.env` and fill in the real values:

| Variable            | What it is                                                      |
| ------------------- | --------------------------------------------------------------- |
| `OPENROUTER_API_KEY` | Your OpenRouter API key (get one at https://openrouter.ai/keys) |
| `SECRET_KEY`        | Random string used to sign JWTs (a value is pre-filled for you)  |

Optional: `OPENROUTER_MODEL` (default `nvidia/nemotron-3.5-lightning:free`)
and `ACCESS_TOKEN_EXPIRE_MINUTES` (default 1440 = 24h).

Run the backend:

```bash
uvicorn app.main:app --reload
```

- API base URL: http://localhost:8000
- Interactive docs: http://localhost:8000/docs

### 2. Frontend

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173.

The frontend calls the backend at `http://localhost:8000` by default. To point
it elsewhere, create `frontend/.env` with `VITE_API_URL=http://localhost:8000`.

## API endpoints

| Method | Endpoint                    | Description                        |
| ------ | --------------------------- | ---------------------------------- |
| POST   | `/auth/register`            | Create an account (starts FREE)    |
| POST   | `/auth/login`               | Log in, returns a JWT              |
| GET    | `/users/me`                 | Current user info                  |
| POST   | `/analysis`                 | Run an analysis (enforces the 3-free limit) |
| GET    | `/analysis/history`         | Current user's analysis history    |
| GET    | `/subscription/status`      | Plan + usage                       |
| POST   | `/subscription/subscribe`   | Demo: FREE → SUBSCRIBED (unlimited) |

All endpoints except `/auth/register` and `/auth/login` require a
`Authorization: Bearer <token>` header.

## Project layout

```
backend/
  app/
    main.py            # FastAPI app + CORS + routers
    database.py        # SQLite engine / session
    models.py          # User, Analysis
    schemas.py         # Pydantic request/response models
    auth.py            # bcrypt hashing + JWT helpers
    dependencies.py    # get_current_user (JWT auth)
    crud.py            # Database helpers
    openrouter.py      # OpenRouter API service (keep the key here)
    routes/            # auth, users, analysis, subscription
frontend/
  src/
    api.ts             # API client + types
    auth.tsx           # AuthProvider (token, user state)
    App.tsx            # Routes
    pages/             # Login, Register, Dashboard
```
