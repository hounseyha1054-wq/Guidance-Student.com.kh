# Student Guidance — Backend (Flask REST API)

## Setup

```bash
cd backend
pip install -r requirements.txt
```

Copy `.env.example` to `.env` and fill in your values:
```bash
cp .env.example .env
```

## Run

```bash
python app.py
```

The API runs on **http://localhost:5000**

## Key environment variables

| Variable | Description |
|---|---|
| `SECRET_KEY` | Flask session secret. **Required in production**; without it a random key is used and every restart logs everyone out |
| `FRONTEND_URL` | Your frontend origin for CORS (e.g. `http://localhost:5500`) |
| `DATABASE_URL` | PostgreSQL URL (optional — SQLite used by default) |
| `GOOGLE_CLIENT_ID` | Google OAuth client ID |
| `GOOGLE_CLIENT_SECRET` | Google OAuth client secret |
| `ADMIN_USERNAME` | Default admin username (seeded on first run) |
| `ADMIN_EMAIL` | Default admin email |
| `ADMIN_PASSWORD` | Admin password for the first run. If unset, a random one is generated and printed once in the logs |
| `FIREBASE_PROJECT_ID` | Firebase project used to verify Google sign-in tokens (default `student-guidane`) |

## API Endpoints

| Method | Path | Auth | Description |
|---|---|---|---|
| POST | `/api/login` | — | Login (returns session cookie) |
| POST | `/api/register` | — | Register new user |
| POST | `/auth/firebase-login` | — | Firebase/Google sign-in |
| POST | `/api/logout` | — | Logout |
| GET | `/api/me` | — | Current session info |
| GET/POST | `/api/profile` | login | Get/update user profile |
| GET | `/api/activities` | login | Current user's activities |
| GET | `/api/assessment-questions` | login | Get assessment questions |
| POST | `/api/submit-assessment` | login | Send answers `{fact_id: "yes"/"no"}`; the server scores them with the facts and rules, saves the result and returns it |
| GET | `/api/user-profile` | login | Get current user profile |
| GET/POST | `/api/facts` | login/admin | List or create facts |
| PUT/DELETE | `/api/facts/<id>` | admin | Update or delete fact |
| GET/POST | `/api/rules` | login/admin | List or create rules |
| PUT/DELETE | `/api/rules/<id>` | admin | Update or delete rule |
| GET/POST | `/api/careers` | — / admin | List or create careers |
| GET | `/api/admin/users` | admin | List all students |
| GET | `/api/admin/stats` | admin | Dashboard stats + chart data |
| GET | `/api/admin/activities` | admin | All system activities |
| GET | `/api/admin/user-activities/<id>` | admin | Activities for one user |
| GET | `/api/admin/export-activities` | admin | Download CSV |
| GET/POST | `/api/admin/teachers` | admin | List or create teachers (password required, 8+ characters) |
| DELETE | `/api/admin/teachers/<id>` | admin | Delete a teacher and their notes |
| GET | `/api/teacher/dashboard` | teacher | Students, activities and the teacher's notes |
| POST | `/api/teacher/notes` | teacher | Add a note about a student |
| POST | `/api/admin/create-student` | admin | Create student account (returns a one-time temporary password) |
| DELETE | `/api/users/<id>` | admin | Delete user |

## Production (Render / Heroku)

The `Procfile` works as-is. Set environment variables in your platform dashboard.
