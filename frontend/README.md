# Student Guidance — Frontend (Plain HTML + Vanilla JS)

No build tools. No npm. Just open the files in a browser or serve them with any static file server.

## Quick Start

```bash
cd frontend
python dev_server.py          # http://localhost:5500
```

`dev_server.py` serves the folder and applies the same clean-URL rewrites as
`vercel.json`, so `/login`, `/dashboard`, `/account` ... work locally exactly as
they do on Vercel. Start the backend on port 5000 as well (see `backend/README.md`).

## Configuration

The backend URL is chosen in **`static/js/api.js`**: on `localhost` it uses
`http://localhost:5000`, anywhere else it uses the deployed Render backend.

## Pages

| URL | File | Who | Description |
|---|---|---|---|
| `/login` | `pages/login.html` | everyone | Sign in (Student / Teacher / Admin, Google for students) |
| `/register` | `pages/register.html` | everyone | Student registration |
| `/account` | `pages/account.html` | student | Portal: result, profile, activity history |
| `/assessment` | `pages/assessment.html` | student | Career assessment and result |
| `/dashboard` | `pages/dashboard.html` | admin | Statistics, charts, recent students |
| `/all-employees` | `pages/all_employees.html` | admin | Student list: search, filter, add, delete |
| `/user-activities?id=` | `pages/user_activities.html` | admin | Activity history of one student |
| `/teachers` | `pages/teachers.html` | admin | Add and remove teachers |
| `/manage-facts` | `pages/manage_facts.html` | admin | Knowledge base facts (the questions) |
| `/manage-rules` | `pages/manage_rules.html` | admin | Rules that map a field to a career |
| `/questionnaires` | `pages/questionnaires.html` | admin | Preview of the questionnaire |
| `/teacher-dashboard` | `pages/teacher_dashboard.html` | teacher | Students, results and guidance notes |

A signed-in user who opens a page for another role is sent to their own home page.

## Static Files

| File | Description |
|---|---|
| `static/css/app.css` | The design system: colours (light/dark), layout shell, components |
| `static/js/api.js` | API client, auth check, role redirects |
| `static/js/layout.js` | Sidebar/top bar, toasts, confirm dialog, profile editor, formatting helpers |
| `static/js/theme-lang.js` | Dark mode + English/Khmer translations |
| `static/js/students.js` | Shared student table cells, add/delete student, CSV export |
| `static/js/career-card.js` | Career recommendation card |
| `static/js/assessment.js` | Assessment questionnaire (scoring is done by the backend) |
| `static/js/firebase-auth.js` | Google Sign-In |
