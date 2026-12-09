"""
security.py — Shared auth guards, rate limiter, and Firebase token verification.
"""

import os
from functools import wraps

from flask import jsonify, session
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from google.auth.transport import requests as google_requests
from google.oauth2 import id_token as google_id_token

from .model.user import User
from .model.teacher import Teacher

# In-memory storage is enough for a single gunicorn worker.
# Set RATELIMIT_STORAGE_URI (e.g. a Redis URL) if you scale to several workers.
limiter = Limiter(
    key_func=get_remote_address,
    storage_uri=os.getenv('RATELIMIT_STORAGE_URI', 'memory://'),
)

_google_request = google_requests.Request()


def is_production():
    """True when running on a hosting platform rather than a developer machine."""
    return bool(
        os.getenv('DATABASE_URL')
        or os.getenv('RAILWAY_ENVIRONMENT')
        or os.getenv('RENDER')
        or os.getenv('FLASK_ENV') == 'production'
    )


def current_user():
    user_id = session.get('user_id')
    return User.query.get(user_id) if user_id else None


def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({'error': 'Unauthorized', 'redirect': '/login'}), 401
        return f(*args, **kwargs)
    return decorated


def admin_required(f):
    """Checks the database on every request, so a revoked admin loses access at once."""
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({'error': 'Unauthorized', 'redirect': '/login'}), 401
        user = current_user()
        if not user or not user.is_admin:
            return jsonify({'error': 'Forbidden: Admin access required'}), 403
        return f(*args, **kwargs)
    return decorated


def teacher_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'teacher_id' not in session:
            return jsonify({'error': 'Unauthorized', 'redirect': '/login'}), 401
        teacher = Teacher.query.get(session['teacher_id'])
        if not teacher:
            session.clear()
            return jsonify({'error': 'Teacher session invalid', 'redirect': '/login'}), 401
        return f(*args, **kwargs)
    return decorated


def verify_firebase_token(token):
    """
    Verify a Firebase ID token's signature, audience, issuer and expiry.
    Returns the token claims, or raises ValueError if the token is not valid.
    """
    project_id = os.getenv('FIREBASE_PROJECT_ID', 'student-guidane')
    if not token:
        raise ValueError('Missing ID token')
    claims = google_id_token.verify_firebase_token(
        token, _google_request, audience=project_id, clock_skew_in_seconds=10
    )
    if not claims or claims.get('iss') != f'https://securetoken.google.com/{project_id}':
        raise ValueError('Wrong token issuer')
    return claims
