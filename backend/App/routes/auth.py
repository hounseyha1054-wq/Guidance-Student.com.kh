"""
auth.py — Authentication & User API routes (no HTML rendering)
All responses are JSON. The frontend (HTML/JS) handles all UI.
"""

from flask import Blueprint, request, jsonify, session, redirect, url_for, Response
import json
from datetime import datetime
import os
from werkzeug.utils import secure_filename
import csv
import io
import secrets
from ..extensions import oauth
from ..model.user import User, db
from ..model.activity import UserActivity
from ..model.teacher import Teacher, StudentNote
from ..model.fact import Fact
from ..model.rule import Rule
from ..model.career import Career
from collections import OrderedDict
from sqlalchemy import func
from flask_limiter.util import get_remote_address
from ..security import (login_required, admin_required, teacher_required,
                        limiter, verify_firebase_token, PER_CONNECTION_LIMIT)

auth_bp = Blueprint('auth', __name__)

UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), '..', '..', 'uploads')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
MIN_PASSWORD_LENGTH = 8


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


# ─── Auth Endpoints ───────────────────────────────────────────────────────────

@auth_bp.route('/api/login', methods=['POST'])
@limiter.limit('30 per minute')
@limiter.limit(PER_CONNECTION_LIMIT, key_func=get_remote_address)
def api_login():
    data = request.get_json() or {}
    ident = (data.get('username') or data.get('email') or '').strip()
    password = data.get('password') or ''
    user_type = data.get('user_type', 'user')

    if not ident or not password:
        return jsonify({'success': False, 'message': 'Email/username and password are required.'}), 400

    if user_type in ['user', 'admin']:
        user = User.query.filter((User.username == ident) | (User.email == ident)).first()
        if user and user.check_password(password):
            if user_type == 'admin' and not user.is_admin:
                return jsonify({'success': False, 'message': 'Access Denied: This account does not have administrator privileges. Switch to User tab.'}), 403
            if user_type == 'user' and user.is_admin:
                return jsonify({'success': False, 'message': 'Notice: This account has administrator privileges. Switch to Admin tab.'}), 403

            session.clear()
            session['user_id'] = user.id
            session['username'] = user.username
            session['is_admin'] = user.is_admin

            redirect_page = 'dashboard' if user.is_admin else 'account'
            return jsonify({
                'success': True,
                'message': 'Login successful',
                'is_admin': user.is_admin,
                'redirect': redirect_page,
                'user': user.to_dict()
            })
        return jsonify({'success': False, 'message': 'Invalid username/email or password.'}), 401

    elif user_type == 'teacher':
        teacher = Teacher.query.filter((Teacher.username == ident) | (Teacher.email == ident)).first()
        if teacher and teacher.check_password(password):
            session.clear()
            session['teacher_id'] = teacher.id
            session['teacher_name'] = teacher.get_full_name()
            session['teacher_email'] = teacher.email
            return jsonify({
                'success': True,
                'message': 'Teacher login successful',
                'redirect': 'teacher_dashboard',
                'teacher': teacher.to_dict()
            })
        return jsonify({'success': False, 'message': 'Invalid username/email or password.'}), 401

    return jsonify({'success': False, 'message': 'Invalid user_type.'}), 400


@auth_bp.route('/api/register', methods=['POST'])
@limiter.limit('20 per minute')
@limiter.limit(PER_CONNECTION_LIMIT, key_func=get_remote_address)
def api_register():
    data = request.get_json() or {}
    email = (data.get('email') or '').strip().lower()
    password = data.get('password') or ''
    confirm_password = data.get('confirm_password') or ''

    if not email or not password:
        return jsonify({'success': False, 'message': 'Email and password are required.'}), 400
    if password != confirm_password:
        return jsonify({'success': False, 'message': 'Passwords do not match.'}), 400
    if len(password) < 8:
        return jsonify({'success': False, 'message': 'Password must be at least 8 characters.'}), 400
    if User.query.filter_by(email=email).first():
        return jsonify({'success': False, 'message': 'Email already registered.'}), 400

    username = (data.get('username') or '').strip() or email.split('@')[0]
    base_username = username
    counter = 1
    while User.query.filter_by(username=username).first():
        username = f"{base_username}_{counter}"
        counter += 1

    new_user = User(
        username=username,
        email=email,
        first_name=(data.get('first_name') or '').strip(),
        last_name=(data.get('last_name') or '').strip(),
        phone=(data.get('phone') or '').strip(),
        is_admin=False
    )
    new_user.set_password(password)
    db.session.add(new_user)
    db.session.commit()

    return jsonify({'success': True, 'message': 'Registration successful. Please log in.'}), 201


@auth_bp.route('/auth/firebase-login', methods=['POST'])
@limiter.limit('30 per minute')
@limiter.limit(PER_CONNECTION_LIMIT, key_func=get_remote_address)
def firebase_login():
    """Handle client-side Firebase authentication (Google Sign-In).

    The identity comes only from the verified Firebase ID token.
    The email/displayName fields in the request body are ignored.
    """
    data = request.get_json() or {}
    user_type = data.get('user_type', 'user')

    try:
        claims = verify_firebase_token(data.get('idToken'))
    except Exception as e:
        print(f"--> Firebase token rejected: {e}")
        return jsonify({'success': False, 'message': 'Google sign-in could not be verified. Please try again.'}), 401

    email = (claims.get('email') or '').strip().lower()
    display_name = (claims.get('name') or '').strip()

    if not email:
        return jsonify({'success': False, 'message': 'Email is required from authentication provider.'}), 400
    if not claims.get('email_verified'):
        return jsonify({'success': False, 'message': 'This Google account email is not verified.'}), 403

    user = User.query.filter_by(email=email).first()
    if not user:
        username = email.split('@')[0]
        base_username = username
        counter = 1
        while User.query.filter_by(username=username).first():
            username = f"{base_username}_{counter}"
            counter += 1

        parts = display_name.split(' ', 1) if display_name else [username, '']
        user = User(
            username=username,
            email=email,
            first_name=parts[0],
            last_name=parts[1] if len(parts) > 1 else '',
            is_admin=False
        )
        user.set_password(secrets.token_urlsafe(16))
        db.session.add(user)
        db.session.commit()

    if user_type == 'admin' and not user.is_admin:
        return jsonify({'success': False, 'message': 'Access Denied: This account does not have administrator privileges. Switch to User tab.'}), 403
    if user_type == 'user' and user.is_admin:
        return jsonify({'success': False, 'message': 'Notice: This account has administrator privileges. Switch to Admin tab.'}), 403

    session.clear()
    session['user_id'] = user.id
    session['username'] = user.username
    session['is_admin'] = user.is_admin
    session.pop('teacher_id', None)

    redirect_page = 'dashboard' if user.is_admin else 'account'
    return jsonify({
        'success': True,
        'redirect': redirect_page,
        'is_admin': user.is_admin,
        'user': user.to_dict()
    })


@auth_bp.route('/api/logout', methods=['POST'])
def api_logout():
    session.clear()
    return jsonify({'success': True, 'message': 'Logged out'})


# ─── Session / Auth State ─────────────────────────────────────────────────────

@auth_bp.route('/api/me', methods=['GET'])
def me():
    """Return current session info (used by frontend to check auth state)."""
    if 'user_id' in session:
        user = User.query.get(session['user_id'])
        if user:
            return jsonify({'authenticated': True, 'type': 'user', 'user': user.to_dict()})
    if 'teacher_id' in session:
        teacher = Teacher.query.get(session['teacher_id'])
        if teacher:
            return jsonify({'authenticated': True, 'type': 'teacher', 'teacher': teacher.to_dict()})
    return jsonify({'authenticated': False}), 200


# ─── Profile ──────────────────────────────────────────────────────────────────

@auth_bp.route('/api/profile', methods=['GET', 'POST'])
@login_required
def update_profile():
    user = User.query.get(session['user_id'])
    if not user:
        return jsonify({'success': False, 'error': 'User not found'}), 404

    if request.method == 'GET':
        return jsonify(user.to_dict())

    # POST: update profile
    if request.content_type and 'multipart/form-data' in request.content_type:
        data = request.form
    else:
        data = request.get_json() or {}

    new_email = (data.get('email') or '').strip().lower()
    if new_email:
        if '@' not in new_email:
            return jsonify({'success': False, 'error': 'Invalid email address'}), 400
        existing = User.query.filter_by(email=new_email).first()
        if existing and existing.id != user.id:
            return jsonify({'success': False, 'error': 'Email already in use'}), 400
        user.email = new_email

    for field in ['first_name', 'last_name', 'phone']:
        if field in data:
            setattr(user, field, data[field])

    if data.get('password'):
        if len(data['password']) < MIN_PASSWORD_LENGTH:
            return jsonify({'success': False, 'error': 'Password must be at least 8 characters'}), 400
        user.set_password(data['password'])

    # Handle profile image upload
    if 'profile_image' in request.files:
        file = request.files['profile_image']
        if file and file.filename and allowed_file(file.filename):
            os.makedirs(UPLOAD_FOLDER, exist_ok=True)
            timestamp = int(datetime.utcnow().timestamp())
            filename = secure_filename(f"{user.id}_{timestamp}_{file.filename}")
            file.save(os.path.join(UPLOAD_FOLDER, filename))
            user.profile_image = f"/uploads/{filename}"

    db.session.commit()
    return jsonify({'success': True, 'user': user.to_dict()})


@auth_bp.route('/uploads/<path:filename>')
def serve_upload(filename):
    """Serve uploaded profile images."""
    from flask import send_from_directory
    return send_from_directory(UPLOAD_FOLDER, filename)


# ─── Activity ─────────────────────────────────────────────────────────────────

@auth_bp.route('/api/activity', methods=['POST'])
@login_required
def save_activity():
    data = request.get_json() or {}
    activity_type = str(data.get('activity_type') or 'general')[:80]
    if activity_type == 'assessment_completed':
        # Only /api/submit-assessment may record a completed assessment.
        return jsonify({'error': 'Invalid activity_type'}), 400
    activity = UserActivity(
        user_id=session['user_id'],
        activity_type=activity_type,
        description=str(data.get('description') or '')[:2000],
        score=data.get('score'),
        duration_seconds=data.get('duration_seconds'),
        additional_data=data.get('additional_data')
    )
    db.session.add(activity)
    db.session.commit()
    return jsonify({'success': True, 'activity': activity.to_dict()}), 201


@auth_bp.route('/api/activities', methods=['GET'])
@login_required
def get_activities():
    activities = UserActivity.query.filter_by(
        user_id=session['user_id']
    ).order_by(UserActivity.created_at.desc()).limit(50).all()
    return jsonify([a.to_dict() for a in activities])


# ─── Admin: User Management ───────────────────────────────────────────────────

@auth_bp.route('/api/admin/activities', methods=['GET'])
@admin_required
def admin_all_activities():
    activity_type = request.args.get('activity_type')
    search = request.args.get('search', '').strip()

    q = UserActivity.query.join(User, User.id == UserActivity.user_id)
    if activity_type:
        q = q.filter(UserActivity.activity_type == activity_type)
    if search:
        q = q.filter(User.username.ilike(f"%{search}%"))

    rows = q.order_by(UserActivity.created_at.desc()).all()
    return jsonify([a.to_dict() for a in rows])


@auth_bp.route('/api/admin/user-activities/<int:user_id>', methods=['GET'])
@admin_required
def admin_user_activities(user_id):
    user = User.query.get(user_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404
    activities = UserActivity.query.filter_by(user_id=user_id).order_by(UserActivity.created_at.desc()).all()
    return jsonify({'user': user.to_dict(), 'activities': [a.to_dict() for a in activities]})


@auth_bp.route('/api/admin/users', methods=['GET'])
@admin_required
def admin_list_users():
    search = request.args.get('search', '').strip()
    sort_by = request.args.get('sort_by', 'latest')
    sort_dir = request.args.get('sort_dir', 'desc')
    activity_type = request.args.get('activity_type')

    users_q = User.query.filter_by(is_admin=False)
    if search:
        users_q = users_q.filter(User.username.ilike(f"%{search}%"))
    users = users_q.all()

    # Activity counts for all users in one query
    counts = dict(
        db.session.query(UserActivity.user_id, func.count(UserActivity.id))
        .group_by(UserActivity.user_id).all()
    )

    # Latest activity per user in one query
    latest_sub = db.session.query(
        UserActivity.user_id.label('uid'),
        func.max(UserActivity.id).label('latest_id')
    )
    if activity_type:
        latest_sub = latest_sub.filter(UserActivity.activity_type == activity_type)
    latest_sub = latest_sub.group_by(UserActivity.user_id).subquery()
    latest_rows = UserActivity.query.join(
        latest_sub, UserActivity.id == latest_sub.c.latest_id
    ).all()
    latest_by_user = {a.user_id: a for a in latest_rows}

    result = []
    for u in users:
        latest = latest_by_user.get(u.id)
        u_dict = u.to_dict()
        u_dict['activity_count'] = counts.get(u.id, 0)
        u_dict['latest_activity'] = latest.to_dict() if latest else None
        result.append(u_dict)

    # Sort
    if sort_by == 'username':
        result.sort(key=lambda x: x['username'].lower(), reverse=(sort_dir == 'desc'))
    elif sort_by == 'count':
        result.sort(key=lambda x: x['activity_count'], reverse=(sort_dir == 'desc'))
    else:  # latest
        def latest_key(x):
            la = x.get('latest_activity')
            return la['created_at'] if la else ''
        result.sort(key=latest_key, reverse=(sort_dir == 'desc'))

    return jsonify(result)


@auth_bp.route('/api/admin/stats', methods=['GET'])
@admin_required
def admin_stats():
    total_users = User.query.filter_by(is_admin=False).count()
    total_activities = UserActivity.query.count()
    total_facts = Fact.query.count()
    total_rules = Rule.query.count()
    total_careers = Career.query.count()

    # Career stats
    users_with_career = User.query.filter(User.recommended_career.isnot(None)).all()
    career_counts = {}
    for u in users_with_career:
        career_counts[u.recommended_career] = career_counts.get(u.recommended_career, 0) + 1

    careers_by_title = {c.title: c for c in Career.query.all()}

    career_stats = []
    total_rec = len(users_with_career)
    for name, count in career_counts.items():
        career_obj = careers_by_title.get(name)
        avg_salary = None
        if career_obj and career_obj.min_salary and career_obj.max_salary:
            # Middle of the yearly range, e.g. "$11.4K"
            avg_salary = f"${(career_obj.min_salary + career_obj.max_salary) / 2000:.1f}K"
        career_stats.append({
            'name': name,
            'count': count,
            'percentage': int((count / total_rec) * 100) if total_rec > 0 else 0,
            'avg_salary': avg_salary
        })
    career_stats.sort(key=lambda x: x['count'], reverse=True)

    # Area chart: monthly registrations
    monthly_counts = OrderedDict()
    for m in ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']:
        monthly_counts[m] = 0
    current_year = datetime.now().year
    for (created_at,) in db.session.query(User.created_at).filter(User.is_admin.isnot(True)).all():
        if created_at and created_at.year == current_year:
            m = created_at.strftime('%b')
            if m in monthly_counts:
                monthly_counts[m] += 1

    # Category pie chart
    categories = {}
    for u in users_with_career:
        c = careers_by_title.get(u.recommended_career)
        cat = c.category if c else 'Other'
        categories[cat] = categories.get(cat, 0) + 1

    return jsonify({
        'total_users': total_users,
        'total_activities': total_activities,
        'total_facts': total_facts,
        'total_rules': total_rules,
        'total_careers': total_careers,
        'career_stats': career_stats,
        'chart_categories': categories,
        'area_chart': {
            'labels': list(monthly_counts.keys()),
            'data': list(monthly_counts.values())
        }
    })


@auth_bp.route('/api/admin/export-activities', methods=['GET'])
@admin_required
def admin_export_activities():
    activity_type = request.args.get('activity_type')
    search = request.args.get('search', '').strip()

    q = UserActivity.query.join(User, User.id == UserActivity.user_id)
    if activity_type:
        q = q.filter(UserActivity.activity_type == activity_type)
    if search:
        q = q.filter(User.username.ilike(f"%{search}%"))

    rows = q.order_by(UserActivity.created_at.desc()).all()

    si = io.StringIO()
    writer = csv.writer(si)
    writer.writerow(['id', 'user_id', 'username', 'activity_type', 'description', 'score', 'duration_seconds', 'created_at', 'additional_data'])
    usernames = dict(db.session.query(User.id, User.username).all())
    for r in rows:
        username = usernames.get(r.user_id, '')
        additional = r.additional_data if r.additional_data is not None else ''
        writer.writerow([r.id, r.user_id, username, r.activity_type,
                         (r.description or '').replace('\n', ' '),
                         r.score or '', r.duration_seconds or '', r.created_at,
                         json.dumps(additional) if isinstance(additional, dict) else additional])

    output = si.getvalue()
    si.close()
    return Response(output, headers={
        'Content-Disposition': 'attachment; filename=activities_export.csv',
        'Content-Type': 'text/csv; charset=utf-8'
    })


@auth_bp.route('/api/admin/teachers', methods=['GET', 'POST'])
@admin_required
def admin_teachers():
    if request.method == 'GET':
        teachers = Teacher.query.all()
        return jsonify([t.to_dict() for t in teachers])

    data = request.get_json() or {}
    if not data.get('email') or not data.get('username'):
        return jsonify({'error': 'email and username required'}), 400

    password = data.get('password') or ''
    if len(password) < MIN_PASSWORD_LENGTH:
        return jsonify({'error': f'password is required (at least {MIN_PASSWORD_LENGTH} characters)'}), 400

    if Teacher.query.filter(
        (Teacher.email == data['email']) | (Teacher.username == data['username'])
    ).first():
        return jsonify({'error': 'Email or username already exists'}), 400

    teacher = Teacher(
        username=data['username'],
        email=data['email'],
        first_name=data.get('first_name', ''),
        last_name=data.get('last_name', ''),
        department=data.get('department', ''),
        phone=data.get('phone', '')
    )
    teacher.set_password(password)
    db.session.add(teacher)
    db.session.commit()
    return jsonify({'success': True, 'teacher': teacher.to_dict()}), 201


@auth_bp.route('/api/admin/teachers/<int:teacher_id>', methods=['DELETE'])
@admin_required
def admin_delete_teacher(teacher_id):
    teacher = Teacher.query.get(teacher_id)
    if not teacher:
        return jsonify({'error': 'Teacher not found'}), 404
    try:
        db.session.delete(teacher)  # their notes are removed by the relationship cascade
        db.session.commit()
        return jsonify({'success': True})
    except Exception as e:
        db.session.rollback()
        print(f"--> delete teacher failed: {e}")
        return jsonify({'error': 'Could not delete teacher'}), 500


@auth_bp.route('/api/teacher/dashboard', methods=['GET'])
@teacher_required
def teacher_dashboard_data():
    teacher_id = session['teacher_id']
    teacher = Teacher.query.get(teacher_id)
    students = User.query.filter_by(is_admin=False).all()
    activities = UserActivity.query.order_by(UserActivity.created_at.desc()).limit(100).all()
    notes = StudentNote.query.filter_by(teacher_id=teacher_id).all()

    return jsonify({
        'teacher': teacher.to_dict(),
        'students': [s.to_dict() for s in students],
        'activities': [a.to_dict() for a in activities],
        'notes': [n.to_dict() for n in notes],
        'total_students': len(students),
        'total_activities': len(activities)
    })


@auth_bp.route('/api/teacher/notes', methods=['POST'])
@teacher_required
def save_teacher_note():
    data = request.get_json() or {}
    student = User.query.get(data.get('student_id')) if data.get('student_id') else None
    if not student or student.is_admin:
        return jsonify({'error': 'Student not found'}), 404
    note_text = str(data.get('note_text') or '').strip()
    if not note_text:
        return jsonify({'error': 'note_text is required'}), 400
    note_type = data.get('note_type') or 'general'
    if note_type not in ('general', 'progress', 'concern', 'achievement'):
        note_type = 'general'
    note = StudentNote(
        teacher_id=session['teacher_id'],
        student_id=student.id,
        note_text=note_text[:5000],
        note_type=note_type
    )
    db.session.add(note)
    db.session.commit()
    return jsonify({'success': True, 'note': note.to_dict()}), 201
