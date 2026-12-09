// Firebase Authentication Integration for Student Guidance System
// Project: Student-Guidane (student-guidane)

const firebaseConfig = {
    apiKey: "AIzaSyDZiz0-wZXrOcNsNXyW3YIVgdk9wSZRjAA",
    authDomain: "student-guidane.firebaseapp.com",
    projectId: "student-guidane",
    storageBucket: "student-guidane.firebasestorage.app",
    messagingSenderId: "809565342497",
    appId: "1:809565342497:web:38d2077f7e416c48954c60"
};

// Initialize Firebase if not already initialized
if (typeof firebase !== 'undefined' && !firebase.apps.length) {
    firebase.initializeApp(firebaseConfig);
}

const googleProvider = (typeof firebase !== 'undefined') ? new firebase.auth.GoogleAuthProvider() : null;

/**
 * Detect TRUE in-app browsers where popups NEVER work.
 * Regular mobile Safari and Chrome DO support popups from user gestures.
 */
function isInAppBrowser() {
    const ua = navigator.userAgent || navigator.vendor || window.opera;
    return /FBAN|FBAV|Instagram|Telegram|Line\/|WhatsApp|Snapchat|Twitter|MicroMessenger|DuckDuckGo/i.test(ua);
}

let isProcessingAuth = false;

/**
 * Show inline loading state on the Google button (clean, no overlay)
 */
function showButtonLoading(btn, text) {
    if (!btn) return;
    btn.disabled = true;
    btn.dataset.originalHtml = btn.innerHTML;
    btn.innerHTML = `<span class="spinner-border spinner-border-sm me-2" role="status"></span>${text}`;
}

function resetButton(btn) {
    if (!btn) return;
    btn.disabled = false;
    btn.innerHTML = btn.dataset.originalHtml || '<i class="bi bi-google text-danger me-2"></i>Continue with Google';
}

/**
 * Show a minimal top-bar progress indicator for redirect returns
 * (much cleaner than a full-screen dark overlay)
 */
function showRedirectProgress() {
    let bar = document.getElementById('authProgressBar');
    if (!bar) {
        bar = document.createElement('div');
        bar.id = 'authProgressBar';
        bar.style.cssText = `
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 3px;
            background: linear-gradient(90deg, #6366f1, #8b5cf6, #a78bfa);
            z-index: 999999;
            animation: authProgress 2s ease-in-out infinite;
        `;
        // Add animation keyframes
        const style = document.createElement('style');
        style.textContent = `
            @keyframes authProgress {
                0% { transform: translateX(-100%); }
                50% { transform: translateX(0%); }
                100% { transform: translateX(100%); }
            }
        `;
        document.head.appendChild(style);
        document.body.appendChild(bar);
    }
    bar.style.display = 'block';

    // Also show a small centered card so user knows what's happening
    let card = document.getElementById('authStatusCard');
    if (!card) {
        card = document.createElement('div');
        card.id = 'authStatusCard';
        card.style.cssText = `
            position: fixed;
            top: 50%;
            left: 50%;
            transform: translate(-50%, -50%);
            background: white;
            border-radius: 16px;
            padding: 32px 40px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.15);
            z-index: 999998;
            text-align: center;
            font-family: system-ui, -apple-system, sans-serif;
            max-width: 320px;
            width: 90%;
        `;
        card.innerHTML = `
            <div style="margin-bottom: 16px;">
                <svg width="48" height="48" viewBox="0 0 48 48" xmlns="http://www.w3.org/2000/svg">
                    <circle cx="24" cy="24" r="20" fill="none" stroke="#6366f1" stroke-width="3" stroke-dasharray="90 150" stroke-linecap="round">
                        <animateTransform attributeName="transform" type="rotate" values="0 24 24;360 24 24" dur="1s" repeatCount="indefinite"/>
                    </circle>
                </svg>
            </div>
            <h6 style="margin: 0 0 8px; font-weight: 600; color: #1e293b; font-size: 1.05rem;">Signing you in...</h6>
            <p style="margin: 0; color: #64748b; font-size: 0.85rem;">Completing Google authentication</p>
        `;
        document.body.appendChild(card);
    }
    card.style.display = 'block';

    // Add a semi-transparent backdrop
    let backdrop = document.getElementById('authBackdrop');
    if (!backdrop) {
        backdrop = document.createElement('div');
        backdrop.id = 'authBackdrop';
        backdrop.style.cssText = `
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: rgba(255, 255, 255, 0.7);
            backdrop-filter: blur(4px);
            -webkit-backdrop-filter: blur(4px);
            z-index: 999997;
        `;
        document.body.appendChild(backdrop);
    }
    backdrop.style.display = 'block';
}

function hideRedirectProgress() {
    const bar = document.getElementById('authProgressBar');
    const card = document.getElementById('authStatusCard');
    const backdrop = document.getElementById('authBackdrop');
    if (bar) bar.style.display = 'none';
    if (card) card.style.display = 'none';
    if (backdrop) backdrop.style.display = 'none';
}

/**
 * Send authenticated Firebase user token to Flask backend session endpoint
 */
async function sendFirebaseUserToBackend(user) {
    if (isProcessingAuth) return;
    isProcessingAuth = true;

    showRedirectProgress();

    // Use API_BASE from api.js if available, otherwise default to localhost:5000
    const backendBase = (typeof API_BASE !== 'undefined') ? API_BASE : 'http://localhost:5000';

    try {
        const idToken = await user.getIdToken(false);
        const userTypeInput = document.getElementById('userTypeInput');
        const userType = userTypeInput ? userTypeInput.value : 'user';

        const response = await fetch(backendBase + '/auth/firebase-login', {
            method: 'POST',
            credentials: 'include', // required so the browser stores the session cookie
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                email: user.email,
                displayName: user.displayName || user.email.split('@')[0],
                uid: user.uid,
                idToken: idToken,
                user_type: userType
            })
        });

        const data = await response.json();

        if (data.success) {
            sessionStorage.removeItem('pending_google_login');
            window.location.replace(data.redirect === 'dashboard' ? '/dashboard' : '/account');
        } else {
            sessionStorage.removeItem('pending_google_login');
            hideRedirectProgress();
            showAuthAlert(data.message || 'Authentication error from server.', 'danger');
            isProcessingAuth = false;
        }
    } catch (err) {
        sessionStorage.removeItem('pending_google_login');
        hideRedirectProgress();
        console.error('Backend Auth Sync Error:', err);
        showAuthAlert('Failed to connect with application server. Please try again.', 'danger');
        isProcessingAuth = false;
    }
}

/**
 * Handle Google Sign-In:
 *   - In-app browsers (Telegram, FB, etc.): go straight to redirect (popup will never work)
 *   - All other browsers (desktop + mobile Safari/Chrome): try popup first, fall back to redirect
 */
async function handleFirebaseGoogleLogin() {
    if (typeof firebase === 'undefined' || !firebase.auth) {
        showAuthAlert('Firebase Auth library failed to load. Please check your internet connection.', 'danger');
        return;
    }

    const googleBtn = document.getElementById('googleLoginBtn') || document.querySelector('.google-login-btn');

    try {
        showButtonLoading(googleBtn, 'Connecting...');

        // If user is already authenticated in Firebase
        if (firebase.auth().currentUser) {
            await sendFirebaseUserToBackend(firebase.auth().currentUser);
            return;
        }

        // ONLY for true in-app browsers: skip popup entirely, go to redirect
        if (isInAppBrowser()) {
            console.log('[Auth] In-app browser detected, using redirect flow');
            sessionStorage.setItem('pending_google_login', 'true');
            showRedirectProgress();
            await firebase.auth().signInWithRedirect(googleProvider);
            return;
        }

        // ALL other browsers (desktop, mobile Safari, mobile Chrome): try popup FIRST
        // Popups work fine on mobile when triggered by a direct user gesture (button click)
        try {
            console.log('[Auth] Trying popup sign-in...');
            const result = await firebase.auth().signInWithPopup(googleProvider);
            if (result && result.user) {
                await sendFirebaseUserToBackend(result.user);
            }
        } catch (popupError) {
            // If popup is blocked or cancelled, fall back to redirect
            if (popupError.code === 'auth/popup-blocked' ||
                popupError.code === 'auth/cancelled-popup-request') {
                console.log('[Auth] Popup blocked, falling back to redirect...');
                sessionStorage.setItem('pending_google_login', 'true');
                showRedirectProgress();
                await firebase.auth().signInWithRedirect(googleProvider);
                return;
            }
            throw popupError;
        }

    } catch (error) {
        console.error('Firebase Google Sign-In Error:', error);
        sessionStorage.removeItem('pending_google_login');
        hideRedirectProgress();
        resetButton(googleBtn);
        handleAuthError(error);
    }
}

/**
 * Centralized error handler with user-friendly instructions
 */
function handleAuthError(error) {
    hideRedirectProgress();
    if (error.code === 'auth/popup-closed-by-user') return;

    if (error.code === 'auth/unauthorized-domain') {
        const host = window.location.hostname;
        showAuthAlert(
            `<b>Domain not authorized:</b> <code>${host}</code><br><br>` +
            `👉 Go to <b>Firebase Console > Authentication > Settings > Authorized domains</b>, ` +
            `click <b>Add domain</b>, and add: <code>${host}</code>`, 'warning'
        );
    } else if (error.code === 'auth/popup-blocked') {
        // Auto-fallback: don't just show error, actually redirect
        showAuthAlert('Popup blocked. Redirecting to Google sign-in...', 'info');
        sessionStorage.setItem('pending_google_login', 'true');
        showRedirectProgress();
        firebase.auth().signInWithRedirect(googleProvider);
    } else if (error.code === 'auth/operation-not-allowed') {
        showAuthAlert('Google Sign-in is not enabled. Go to Firebase Console > Authentication > Sign-in method > Google, and click Enable.', 'warning');
    } else {
        showAuthAlert(error.message || 'Failed to sign in with Google.', 'danger');
    }
}

/**
 * Display alert messages on the page
 */
function showAuthAlert(message, type = 'danger') {
    let alertDiv = document.getElementById('firebaseErrorAlert');
    if (!alertDiv) {
        alertDiv = document.createElement('div');
        alertDiv.id = 'firebaseErrorAlert';
        alertDiv.className = `alert alert-${type} alert-dismissible fade show mt-3`;
        const form = document.getElementById('loginForm') || document.getElementById('registerForm');
        if (form && form.parentNode) {
            form.parentNode.insertBefore(alertDiv, form);
        }
    } else {
        alertDiv.className = `alert alert-${type} alert-dismissible fade show mt-3`;
    }

    alertDiv.innerHTML = `
        <i class="bi bi-exclamation-triangle-fill me-2"></i>
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
    `;
    alertDiv.style.display = 'block';
    window.scrollTo({ top: 0, behavior: 'smooth' });
}

// ─── Page Load: Handle redirect returns ───────────────────────────────
document.addEventListener('DOMContentLoaded', function() {
    if (typeof firebase !== 'undefined' && firebase.auth) {
        const isPending = sessionStorage.getItem('pending_google_login') === 'true';

        // Show clean loading UI while processing redirect result
        if (isPending) {
            showRedirectProgress();
        }

        // 1. Process getRedirectResult
        firebase.auth().getRedirectResult().then(async (result) => {
            if (result && result.user) {
                await sendFirebaseUserToBackend(result.user);
            } else if (isPending) {
                // iOS Safari ITP may lose redirect result — check currentUser as fallback
                const currentUser = firebase.auth().currentUser;
                if (currentUser) {
                    await sendFirebaseUserToBackend(currentUser);
                }
            }
        }).catch((error) => {
            console.error('Redirect Sign-in Error:', error);
            sessionStorage.removeItem('pending_google_login');
            hideRedirectProgress();
            handleAuthError(error);
        });

        // 2. onAuthStateChanged — fastest fallback for iOS Safari ITP
        firebase.auth().onAuthStateChanged(async (user) => {
            if (user && sessionStorage.getItem('pending_google_login') === 'true') {
                await sendFirebaseUserToBackend(user);
            }
        });

        // 3. Timeout: if redirect takes > 15 seconds, something went wrong
        if (isPending) {
            setTimeout(() => {
                if (sessionStorage.getItem('pending_google_login') === 'true' && !isProcessingAuth) {
                    sessionStorage.removeItem('pending_google_login');
                    hideRedirectProgress();
                    showAuthAlert('Sign-in is taking too long. Please try again.', 'warning');
                }
            }, 15000);
        }
    }

    // Bind Google sign-in buttons
    const googleBtns = document.querySelectorAll('.google-login-btn, #googleLoginBtn, a[href*="google_login"]');
    googleBtns.forEach(btn => {
        btn.addEventListener('click', function(e) {
            e.preventDefault();
            handleFirebaseGoogleLogin();
        });
    });
});
