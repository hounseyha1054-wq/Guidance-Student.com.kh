// Google sign-in (Firebase Authentication) for the Student Guidance System.
//
// How it works:
//   1. The Google account chooser opens in a pop-up window, started directly by the tap.
//      The pop-up flow is the one that works in Safari; the old full-page redirect flow
//      loses its result there because Safari isolates storage between sites.
//   2. Google's proof of identity (an ID token) is sent to our backend, which starts
//      the normal session. The backend is reached on this site's own address (see api.js),
//      so the session cookie is first-party and Safari keeps it.
//   3. We confirm the session really exists before leaving the page, so a blocked cookie
//      gives a clear message instead of bouncing back to the login page.

const firebaseConfig = {
    apiKey: "AIzaSyDZiz0-wZXrOcNsNXyW3YIVgdk9wSZRjAA",
    authDomain: "student-guidane.firebaseapp.com",
    projectId: "student-guidane",
    storageBucket: "student-guidane.firebasestorage.app",
    messagingSenderId: "809565342497",
    appId: "1:809565342497:web:38d2077f7e416c48954c60"
};

const firebaseReady = typeof firebase !== 'undefined' && !!firebase.auth;
if (firebaseReady && !firebase.apps.length) firebase.initializeApp(firebaseConfig);

const googleProvider = firebaseReady ? new firebase.auth.GoogleAuthProvider() : null;
// Always show the account chooser, so a shared phone does not silently reuse the last account.
if (googleProvider) googleProvider.setCustomParameters({ prompt: 'select_account' });

function authText(key, fallback) {
    return typeof t === 'function' ? t(key, fallback) : fallback;
}

/**
 * True inside the mini-browsers that apps (Facebook, Messenger, Instagram, TikTok, Line,
 * Telegram ...) open when a link is tapped. Google refuses to sign in there, and pop-ups
 * do not work, so we ask the visitor to open the page in Safari or Chrome instead.
 */
function isInAppBrowser() {
    const ua = navigator.userAgent || '';
    if (/FBAN|FBAV|FB_IAB|FBIOS|Instagram|Line\/|MicroMessenger|Snapchat|Twitter|TikTok|musical_ly|BytedanceWebview|Telegram|WhatsApp|Zalo/i.test(ua)) return true;
    const iOS = /iPhone|iPad|iPod/i.test(ua);
    if (iOS && !/Safari\//i.test(ua)) return true;      // iOS web view (real browsers all say "Safari/")
    if (/Android/i.test(ua) && /; wv\)/i.test(ua)) return true;   // Android web view
    return false;
}

function googleButton() {
    return document.getElementById('googleLoginBtn') || document.querySelector('.google-login-btn');
}

function setGoogleBusy(busy) {
    const btn = googleButton();
    if (!btn) return;
    if (busy) {
        if (!btn.dataset.originalHtml) btn.dataset.originalHtml = btn.innerHTML;
        btn.disabled = true;
        btn.innerHTML = `<span class="spinner-border spinner-border-sm" role="status"></span><span>${authText('google_connecting', 'Connecting…')}</span>`;
    } else {
        btn.disabled = false;
        if (btn.dataset.originalHtml) btn.innerHTML = btn.dataset.originalHtml;
        if (typeof refreshI18n === 'function') refreshI18n(btn);
    }
}

/** Show a message above the form. `html` is trusted markup built in this file only. */
function showAuthAlert(html, type = 'danger') {
    let box = document.getElementById('firebaseErrorAlert');
    if (!box) {
        box = document.createElement('div');
        box.id = 'firebaseErrorAlert';
        const form = document.getElementById('loginForm') || document.getElementById('registerForm');
        if (form && form.parentNode) form.parentNode.insertBefore(box, form);
    }
    const icon = type === 'info' ? 'bi-info-circle-fill' : 'bi-exclamation-triangle-fill';
    box.className = `alert alert-${type} mb-3`;
    box.setAttribute('role', 'alert');
    box.innerHTML = `<i class="bi ${icon}"></i><div class="flex-grow-1">${html}</div>`;
    box.style.display = '';
    box.scrollIntoView({ block: 'nearest', behavior: 'smooth' });
}

function clearAuthAlert() {
    const box = document.getElementById('firebaseErrorAlert');
    if (box) box.style.display = 'none';
}

function safeText(value) {
    return typeof esc === 'function' ? esc(value) : String(value).replace(/[&<>"']/g, '');
}

/** Tell the visitor to leave the in-app browser, and give them the link to take along. */
function showInAppNotice() {
    showAuthAlert(
        `<div class="fw-semibold mb-1">${authText('google_inapp_title', 'Open this page in Safari or Chrome')}</div>` +
        `<div>${authText('google_inapp_body', 'Google sign-in does not work inside this app\'s built-in browser. Tap the ⋯ or share button and choose “Open in Safari” / “Open in browser”, or copy the link and paste it there. You can still sign in here with your email and password.')}</div>` +
        `<button type="button" class="btn btn-sm btn-outline-secondary mt-2" id="copySiteLinkBtn"><i class="bi bi-link-45deg"></i><span>${authText('copy_link', 'Copy link')}</span></button>`,
        'info'
    );
    const copyBtn = document.getElementById('copySiteLinkBtn');
    if (copyBtn) copyBtn.addEventListener('click', async () => {
        const url = window.location.href;
        try {
            await navigator.clipboard.writeText(url);
        } catch (e) {
            const field = document.createElement('input');
            field.value = url;
            document.body.appendChild(field);
            field.select();
            try { document.execCommand('copy'); } catch (e2) { /* ignore */ }
            field.remove();
        }
        copyBtn.querySelector('span').textContent = authText('link_copied', 'Link copied');
    });
}

let authInProgress = false;

/** Exchange the Google identity for a session on our backend, then go to the account's home page. */
async function finishSignIn(user) {
    const userTypeInput = document.getElementById('userTypeInput');
    const body = JSON.stringify({
        idToken: await user.getIdToken(),
        user_type: userTypeInput ? userTypeInput.value : 'user'
    });

    // The free backend sleeps when idle and can take a while to wake up: try twice.
    let result = null;
    for (let attempt = 0; attempt < 2 && !result; attempt++) {
        try {
            const res = await apiFetch('/auth/firebase-login', { method: 'POST', body });
            const data = await res.json().catch(() => null);
            if (data && (res.ok || res.status < 500)) result = data;
        } catch (e) { /* network error: retry once */ }
    }

    // The Firebase session is only needed to obtain the token; do not keep it on the device.
    firebase.auth().signOut().catch(() => {});

    if (!result) {
        showAuthAlert(authText('error_connection', 'Could not reach the server. Please try again.'));
        return;
    }
    if (!result.success) {
        showAuthAlert(safeText(result.message || authText('google_failed', 'Google sign-in failed. Please try again.')));
        return;
    }

    // Make sure the browser kept the session cookie before leaving this page.
    const auth = await checkAuth();
    const role = roleOf(auth);
    if (!role) {
        showAuthAlert(authText('google_cookie_blocked', 'You were signed in, but this browser did not keep the session. Turn off private browsing or “Block all cookies”, then try again.'), 'warning');
        return;
    }
    window.location.replace(homeFor(role));
}

/** Runs directly from the tap on the Google button; the pop-up must open before any waiting. */
async function handleFirebaseGoogleLogin() {
    if (authInProgress) return;
    if (!firebaseReady) {
        showAuthAlert(authText('google_unavailable', 'Google sign-in could not be loaded. Check your internet connection and reload the page.'));
        return;
    }
    if (isInAppBrowser()) {
        showInAppNotice();
        return;
    }

    authInProgress = true;
    clearAuthAlert();
    setGoogleBusy(true);
    try {
        const result = await firebase.auth().signInWithPopup(googleProvider);
        if (result && result.user) await finishSignIn(result.user);
    } catch (error) {
        console.error('Google sign-in error:', error);
        handleAuthError(error);
    } finally {
        authInProgress = false;
        setGoogleBusy(false);
    }
}

function handleAuthError(error) {
    const code = (error && error.code) || '';
    // The visitor closed the Google window: nothing to report.
    if (code === 'auth/popup-closed-by-user' || code === 'auth/cancelled-popup-request' || code === 'auth/user-cancelled') return;

    if (code === 'auth/popup-blocked') {
        showAuthAlert(authText('google_popup_blocked', 'Your browser blocked the Google window. Tap “Continue with Google” again, and choose “Allow” if the browser asks about pop-ups.'), 'warning');
    } else if (code === 'auth/network-request-failed') {
        showAuthAlert(authText('error_connection', 'Could not reach the server. Please try again.'));
    } else if (code === 'auth/web-storage-unsupported' || code === 'auth/operation-not-supported-in-this-environment') {
        showAuthAlert(authText('google_cookie_blocked', 'You were signed in, but this browser did not keep the session. Turn off private browsing or “Block all cookies”, then try again.'), 'warning');
    } else if (code === 'auth/unauthorized-domain') {
        // Setup problem, shown for the site owner.
        showAuthAlert(`<b>Domain not authorized:</b> <code>${safeText(window.location.hostname)}</code><br>` +
            'Add it in Firebase Console → Authentication → Settings → Authorized domains.', 'warning');
    } else if (code === 'auth/operation-not-allowed') {
        showAuthAlert('Google sign-in is not enabled. Enable it in Firebase Console → Authentication → Sign-in method.', 'warning');
    } else {
        showAuthAlert(authText('google_failed', 'Google sign-in failed. Please try again.'));
    }
}

document.addEventListener('DOMContentLoaded', () => {
    document.querySelectorAll('.google-login-btn, #googleLoginBtn').forEach(btn => {
        btn.addEventListener('click', ev => {
            ev.preventDefault();
            handleFirebaseGoogleLogin();
        });
    });

    // Say it before the first tap, so the visitor does not waste a try.
    if (googleButton() && isInAppBrowser()) showInAppNotice();
});
