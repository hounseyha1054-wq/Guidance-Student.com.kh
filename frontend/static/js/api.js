/**
 * api.js — Shared API client for the Student Guidance frontend.
 * All fetch calls go through here so the backend URL is configured in one place.
 */

// Local development talks to the Flask server on port 5000 of the same host.
//
// In production the API is called on the site's OWN address (/api/..., /auth/..., /uploads/...);
// vercel.json forwards those paths to the backend on Render. This keeps the login cookie
// "first-party". Safari (iPhone, iPad, Mac) and other privacy browsers throw away cookies
// set by a different site, which made every sign-in fail there.
const IS_LOCAL = ['localhost', '127.0.0.1'].includes(window.location.hostname);
const BACKEND_URL = 'https://guidance-student-com-kh.onrender.com';
let API_BASE = IS_LOCAL ? `http://${window.location.hostname}:5000` : '';

/**
 * Escape text before putting it into innerHTML, so user-supplied values
 * (names, emails, descriptions) can never run as HTML or script.
 */
function esc(value) {
    return String(value == null ? '' : value).replace(/[&<>"']/g, ch => (
        { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[ch]
    ));
}

/**
 * Wrapper around fetch that:
 *  - Prepends API_BASE to relative paths
 *  - Always sends cookies (credentials: 'include')
 *  - Sets Content-Type: application/json for JSON bodies
 *  - Sends the visitor to the login page when the session has ended
 */
async function apiFetch(path, options = {}) {
    const headers = { ...(options.headers || {}) };
    // The browser sets the multipart boundary itself for FormData.
    if (!(options.body instanceof FormData) && !headers['Content-Type']) {
        headers['Content-Type'] = 'application/json';
    }

    let response = await fetch(API_BASE + path, { ...options, credentials: 'include', headers });

    // Safety net: if this host does not forward API paths (the page is served somewhere
    // without the vercel.json rewrites), talk to the backend directly as before.
    const isJson = (response.headers.get('content-type') || '').includes('json');
    if (!IS_LOCAL && API_BASE === '' && !isJson && [404, 405].includes(response.status)) {
        API_BASE = BACKEND_URL;
        response = await fetch(API_BASE + path, { ...options, credentials: 'include', headers });
    }

    if (response.status === 401) {
        const data = await response.clone().json().catch(() => ({}));
        if (data.redirect) {
            window.location.href = '/login';
            throw new Error(data.error || 'Unauthorized');
        }
    }
    return response;
}

/** Call the API and parse the JSON body. Never throws on HTTP errors; returns {} if there is no JSON. */
async function apiJson(path, options = {}) {
    const res = await apiFetch(path, options);
    const data = await res.json().catch(() => ({}));
    return { ok: res.ok, status: res.status, data };
}

/** Human-readable error from an API response body. */
function apiError(data, fallback) {
    return (data && (data.message || data.error)) || fallback || 'Something went wrong. Please try again.';
}

/**
 * Check if the visitor is logged in by calling /api/me.
 * Returns the parsed JSON or null on failure.
 */
async function checkAuth() {
    try {
        const res = await apiFetch('/api/me');
        return await res.json();
    } catch (e) {
        return null;
    }
}

/** The role of a signed-in account: 'admin' | 'teacher' | 'student'. */
function roleOf(auth) {
    if (!auth || !auth.authenticated) return null;
    if (auth.type === 'teacher') return 'teacher';
    return auth.user && auth.user.is_admin ? 'admin' : 'student';
}

/** Where each role lands after signing in. */
function homeFor(role) {
    return { admin: '/dashboard', teacher: '/teacher-dashboard', student: '/account' }[role] || '/login';
}

/**
 * Make sure the visitor is signed in with the right role.
 * role = 'admin' | 'teacher' | 'student' | undefined (any signed-in account).
 * Not signed in  -> login page.  Wrong role -> that account's own home page.
 * Returns the auth object, or null when a redirect has started.
 */
async function requireAuth(role) {
    const auth = await checkAuth();
    const actual = roleOf(auth);
    if (!actual) {
        window.location.href = '/login';
        return null;
    }
    if (role && role !== actual) {
        window.location.href = homeFor(actual);
        return null;
    }
    auth.role = actual;
    return auth;
}

/** Log out, then go to the login page. */
async function logout() {
    try {
        await apiFetch('/api/logout', { method: 'POST' });
    } catch (e) { /* ignore */ }
    window.location.href = '/login';
}
