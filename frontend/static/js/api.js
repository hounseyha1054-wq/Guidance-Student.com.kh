/**
 * api.js — Shared API client for the Student Guidance frontend.
 * All fetch calls go through here so the backend URL is configured in one place.
 */

// Change this to your deployed backend URL in production
const API_BASE = window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1'
    ? 'http://localhost:5000'
    : 'https://guidance-student-com-kh.onrender.com'; // ← replace with your actual Render URL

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
 */
async function apiFetch(path, options = {}) {
    const url = API_BASE + path;
    const defaults = {
        credentials: 'include',
        headers: { 'Content-Type': 'application/json', ...(options.headers || {}) },
    };

    // Don't set Content-Type for FormData (browser sets it with boundary)
    if (options.body instanceof FormData) {
        delete defaults.headers['Content-Type'];
    }

    const response = await fetch(url, { ...defaults, ...options });

    // If the backend returns 401 with a redirect hint, send user to login
    if (response.status === 401) {
        const data = await response.json().catch(() => ({}));
        if (data.redirect) {
            window.location.href = '/login';
        }
        throw new Error(data.error || 'Unauthorized');
    }

    return response;
}

/**
 * Check if the user is logged in by calling /api/me.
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

/**
 * Redirect to login.html if not authenticated.
 * Pass role = 'admin' | 'teacher' | 'user' to enforce role.
 */
async function requireAuth(role) {
    const auth = await checkAuth();
    if (!auth || !auth.authenticated) {
        window.location.href = '/login';
        return null;
    }
    if (role === 'admin' && (!auth.user || !auth.user.is_admin)) {
        window.location.href = '/login';
        return null;
    }
    if (role === 'teacher' && auth.type !== 'teacher') {
        window.location.href = '/login';
        return null;
    }
    return auth;
}

/**
 * Logout helper — calls the API then redirects to login.html
 */
async function logout() {
    try {
        await apiFetch('/api/logout', { method: 'POST' });
    } catch (e) { /* ignore */ }
    window.location.href = '/login';
}
