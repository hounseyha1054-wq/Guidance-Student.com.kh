# Student Guidance — Frontend (Plain HTML + Vanilla JS)

No build tools. No npm. Just open the files in a browser or serve them with any static file server.

## Quick Start

**Option 1 — VS Code Live Server (recommended)**

Install the "Live Server" extension in VS Code, right-click `pages/login.html` → **Open with Live Server**.  
It runs on `http://localhost:5500`.

**Option 2 — Python simple server**

```bash
cd frontend
python -m http.server 5500
```

Then open `http://localhost:5500/pages/login.html`

## Configuration

The backend URL is set in **`static/js/api.js`**:

```js
const API_BASE = 'http://localhost:5000';
```

Change this to your deployed backend URL for production.

## Pages

| File | Description |
|---|---|
| `pages/login.html` | Login (User / Admin / Teacher tabs + Google Sign-In) |
| `pages/register.html` | Student registration |
| `pages/account.html` | Student portal (profile, career result, activities) |
| `pages/assessment.html` | Career assessment questionnaire |
| `pages/dashboard.html` | Admin dashboard (stats, charts, student management) |
| `pages/manage_facts.html` | Admin: manage knowledge base facts |
| `pages/manage_rules.html` | Admin: manage business rules |
| `pages/questionnaires.html` | Admin: view all assessment questions |
| `pages/all_employees.html` | Admin: full student list |
| `pages/user_activities.html` | Admin: activity history for a student |

## Static Files

| File | Description |
|---|---|
| `static/js/api.js` | Shared API client (configure `API_BASE` here) |
| `static/js/firebase-auth.js` | Firebase Google Sign-In integration |
| `static/js/auth.js` | Assessment quiz engine + form validation |
| `static/js/dashboard.js` | Facts/rules CRUD UI + charts |
| `static/js/theme-lang.js` | Dark mode + EN/KH language switcher |
| `static/css/theme.css` | Global theme & dark mode variables |
| `static/css/dashboard.css` | Dashboard-specific styles |
| `static/css/auth.css` | Auth page styles |
