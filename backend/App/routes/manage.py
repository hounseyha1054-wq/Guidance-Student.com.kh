"""
manage.py — Knowledge base, assessment, and admin management API routes (no HTML rendering).
"""

from flask import Blueprint, request, jsonify, session
import re
import secrets
from sqlalchemy import func
from ..security import login_required, admin_required, current_user
from ..model.fact import Fact
from ..model.rule import Rule
from ..model.career import Career
from ..model.user import User, db
from ..service.fact_service import FactService
from ..service.rule_service import RuleService
from ..seed_fields import EXTRA_QUESTIONS_KH, EXTRA_CATEGORIES_KH

manage_bp = Blueprint('manage', __name__)


# ─── Facts ────────────────────────────────────────────────────────────────────

@manage_bp.route('/api/facts', methods=['GET', 'POST'])
def facts():
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'Unauthorized'}), 401

    if request.method == 'GET':
        items = Fact.query.all()
        return jsonify([i.to_dict() for i in items])

    user = current_user()
    if not user or not user.is_admin:
        return jsonify({'error': 'Admin access required'}), 403

    data = request.get_json() or {}
    category = (data.get('category') or '').strip()
    content = (data.get('content') or '').strip()
    if not category or not content:
        return jsonify({'error': 'category and content required'}), 400

    f = FactService.create_fact(user_id, category, content)
    return jsonify(f.to_dict()), 201


@manage_bp.route('/api/facts/<int:fact_id>', methods=['PUT', 'DELETE'])
def manage_fact_item(fact_id):
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'Unauthorized'}), 401

    fact = Fact.query.get(fact_id)
    if not fact:
        return jsonify({'error': 'Fact not found'}), 404

    user = current_user()
    if not user or not user.is_admin:
        return jsonify({'error': 'Permission denied'}), 403

    if request.method == 'DELETE':
        try:
            db.session.delete(fact)
            db.session.commit()
            return jsonify({'success': True})
        except Exception as e:
            db.session.rollback()
            return jsonify({'error': str(e)}), 500

    if request.method == 'PUT':
        data = request.get_json() or {}
        if 'category' in data:
            fact.category = (data['category'] or '').strip()
        if 'content' in data:
            fact.content = (data['content'] or '').strip()
        db.session.commit()
        return jsonify(fact.to_dict())


# ─── Rules ────────────────────────────────────────────────────────────────────

@manage_bp.route('/api/rules', methods=['GET', 'POST'])
def rules():
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'Unauthorized'}), 401

    if request.method == 'GET':
        items = Rule.query.all()
        return jsonify([i.to_dict() for i in items])

    user = current_user()
    if not user or not user.is_admin:
        return jsonify({'error': 'Admin access required'}), 403

    data = request.get_json() or {}
    domain = (data.get('domain') or '').strip()
    title = (data.get('title') or '').strip()
    description = (data.get('description') or '').strip()
    if not domain or not title:
        return jsonify({'error': 'domain and title required'}), 400

    r = RuleService.create_rule(user_id, domain, title, description)
    return jsonify(r.to_dict()), 201


@manage_bp.route('/api/rules/<int:rule_id>', methods=['PUT', 'DELETE'])
def manage_rule_item(rule_id):
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'Unauthorized'}), 401

    rule = Rule.query.get(rule_id)
    if not rule:
        return jsonify({'error': 'Rule not found'}), 404

    user = current_user()
    if not user or not user.is_admin:
        return jsonify({'error': 'Permission denied'}), 403

    if request.method == 'DELETE':
        try:
            db.session.delete(rule)
            db.session.commit()
            return jsonify({'success': True})
        except Exception as e:
            db.session.rollback()
            return jsonify({'error': str(e)}), 500

    if request.method == 'PUT':
        data = request.get_json() or {}
        if 'domain' in data:
            rule.domain = (data['domain'] or '').strip()
        if 'title' in data:
            rule.title = (data['title'] or '').strip()
        if 'description' in data:
            rule.description = (data['description'] or '').strip()
        db.session.commit()
        return jsonify(rule.to_dict())


# ─── Assessment ───────────────────────────────────────────────────────────────

QUESTION_TRANSLATIONS_KH = {
    "do you enjoy writing or reading code": "តើអ្នកចូលចិត្តសរសេរ ឬអានកូដកុំព្យូទ័រដែរឬទេ?",
    "do you enjoy solving logical or mathematical problems": "តើអ្នកចូលចិត្តដោះស្រាយបញ្ហាឡូជីខល ឬបញ្ហាគណិតវិទ្យាដែរឬទេ?",
    "are you interested in building websites or mobile apps": "តើអ្នកចាប់អារម្មណ៍លើការបង្កើតគេហទំព័រ ឬកម្មវិធីទូរស័ព្ទដែរឬទេ?",
    "are you comfortable working with computers for long hours": "តើអ្នកមានអារម្មណ៍ស្រួលក្នុងការធ្វើការជាមួយកុំព្យូទ័ររយៈពេលយូរដែរឬទេ?",
    "do you enjoy learning about new software and tools": "តើអ្នកចូលចិត្តស្វែងយល់ និងរៀនអំពីកម្មវិធី ឬឧបករណ៍បច្ចេកវិទ្យាថ្មីៗដែរឬទេ?",
    "are you interested in analyzing data using computers": "តើអ្នកចាប់អារម្មណ៍លើការវិភាគទិន្នន័យដោយប្រើកុំព្យូទ័រដែរឬទេ?",
    "do you enjoy finding and fixing errors in software": "តើអ្នកចូលចិត្តស្វែងរក និងជួសជុលកំហុស (Bugs) នៅក្នុងកម្មវិធីដែរឬទេ?",
    "are you interested in protecting systems from hackers": "តើអ្នកចាប់អារម្មណ៍លើការការពារប្រព័ន្ធកុំព្យូទ័រពីក្រុមហេគឃ័រ (Hackers) ដែរឬទេ?",
    "do you enjoy managing or organizing people and tasks": "តើអ្នកចូលចិត្តគ្រប់គ្រង ឬចាត់ចែងមនុស្ស និងការងារដែរឬទេ?",
    "are you interested in marketing or selling products": "តើអ្នកចាប់អារម្មណ៍លើការធ្វើទីផ្សារ ឬការលក់ផលិតផលដែរឬទេ?",
    "do you enjoy analyzing data to make business decisions": "តើអ្នកចូលចិត្តវិភាគទិន្នន័យដើម្បីធ្វើការសម្រេចចិត្តក្នុងអាជីវកម្មដែរឬទេ?",
    "are you comfortable presenting ideas to a group": "តើអ្នកមានទំនុកចិត្តក្នុងការធ្វើបទបង្ហាញ និងចែករំលែកគំនិតទៅកាន់ក្រុមមនុស្សដែរឬទេ?",
    "do you enjoy planning and leading projects": "តើអ្នកចូលចិត្តរៀបចំផែនការ និងដឹកនាំគម្រោងការងារដែរឬទេ?",
    "are you interested in understanding customer behavior": "តើអ្នកចាប់អារម្មណ៍លើការស្វែងយល់ពីឥរិយាបថ និងតម្រូវការរបស់អតិថិជនដែរឬទេ?",
    "do you enjoy negotiating or convincing others": "តើអ្នកចូលចិត្តការចរចា ឬការបញ្ចុះបញ្ចូលអ្នកដទៃដែរឬទេ?",
    "do you enjoy designing graphics or visual content": "តើអ្នកចូលចិត្តការរចនាក្រាហ្វិក ឬមាតិការូបភាពដែរឬទេ?",
    "are you interested in photography or video production": "តើអ្នកចាប់អារម្មណ៍លើការថតរូប ឬការផលិតវីដេអូដែរឬទេ?",
    "do you enjoy writing articles, stories, or content": "តើអ្នកចូលចិត្តសរសេរអត្ថបទ រឿងរ៉ាវ ឬបង្កើតមាតិកា (Content) ដែរឬទេ?",
    "do you enjoy creating posters, logos, or layouts": "តើអ្នកចូលចិត្តរចនាផ្ទាំងរូបភាព (Poster) ឡូហ្គោ ឬប្លង់រចនាដែរឬទេ?",
    "are you interested in editing photos or videos": "តើអ្នកចាប់អារម្មណ៍លើការកាត់តរូបថត ឬវីដេអូដែរឬទេ?",
    "do you enjoy coming up with new and original ideas": "តើអ្នកចូលចិត្តបង្កើតគំនិតថ្មីៗ និងប្លែកៗដោយខ្លួនឯងដែរឬទេ?",
    "are you interested in biology, chemistry, or physics": "តើអ្នកចាប់អារម្មណ៍លើមុខវិជ្ជាជីវវិទ្យា គីមីវិទ្យា ឬរូបវិទ្យាដែរឬទេ?",
    "do you enjoy conducting experiments or research": "តើអ្នកចូលចិត្តធ្វើការពិសោធន៍ ឬការស្រាវជ្រាវបែបវិទ្យាសាស្ត្រដែរឬទេ?",
    "are you interested in working in a hospital or clinic": "តើអ្នកចាប់អារម្មណ៍លើការធ្វើការនៅក្នុងមន្ទីរពេទ្យ ឬគ្លីនិកដែរឬទេ?",
    "do you enjoy studying how the human body works": "តើអ្នកចូលចិត្តសិក្សាអំពីដំណើរការនៃរាងកាយមនុស្សដែរឬទេ?",
    "are you interested in helping sick people recover": "តើអ្នកចាប់អារម្មណ៍លើការព្យាបាល និងជួយអ្នកជំងឺឱ្យជាសះស្បើយដែរឬទេ?",
    "do you enjoy reading scientific journals or articles": "តើអ្នកចូលចិត្តអានទស្សនាវដ្ដី ឬអត្ថបទស្រាវជ្រាវវិទ្យាសាស្ត្រដែរឬទេ?",
}

CATEGORY_TRANSLATIONS_KH = {
    "technology": "បច្ចេកវិទ្យា (Technology)",
    "business": "ពាណិជ្ជកម្ម (Business)",
    "creative": "ការច្នៃប្រឌិត (Creative)",
    "science": "វិទ្យាសាស្ត្រ (Science)",
    "general": "ទូទៅ (General)"
}

# Khmer text for the extra career fields lives next to their English text in seed_fields.py.
QUESTION_TRANSLATIONS_KH.update(EXTRA_QUESTIONS_KH)
CATEGORY_TRANSLATIONS_KH.update(EXTRA_CATEGORIES_KH)


@manage_bp.route('/api/assessment-questions', methods=['GET'])
@login_required
def get_assessment_questions():
    questions = []
    idx = 1

    for fact in _assessment_facts():
        clean_content = fact.content.strip()
        norm_content = clean_content.lower().rstrip('?.,!').strip()
        cat_clean = fact.category.strip()
        norm_cat = cat_clean.lower()

        q_en = clean_content
        q_kh = QUESTION_TRANSLATIONS_KH.get(norm_content, clean_content)
        cat_en = cat_clean
        cat_kh = CATEGORY_TRANSLATIONS_KH.get(norm_cat, cat_clean)

        questions.append({
            'id': idx,
            'fact_id': fact.id,
            'question': q_en,
            'question_en': q_en,
            'question_kh': q_kh,
            'category': cat_en,
            'category_en': cat_en,
            'category_kh': cat_kh,
            'fact': q_en,
            'fact_en': q_en,
            'fact_kh': q_kh,
            'type': 'yes_no'
        })
        idx += 1

    return jsonify(questions), 200


# ─── Inference engine ─────────────────────────────────────────────────────────
# Facts are the yes/no questions, grouped by category.
# Rules map a domain (= category) to a career and describe which interests lead to it.
# The result is always computed here, never in the browser.

_STOPWORDS = {
    'user', 'answers', 'answer', 'recommend', 'enjoy', 'interested', 'comfortable',
    'working', 'work', 'with', 'your', 'about', 'using', 'make', 'from', 'that',
    'this', 'have', 'does', 'long', 'hours', 'other', 'others', 'people', 'how',
    'and', 'the', 'for', 'you', 'are', 'yes', 'not', 'new', 'tools', 'tool',
}


def _stem(word):
    for suffix in ('ing', 'es', 'ed', 's', 'e'):
        if word.endswith(suffix) and len(word) - len(suffix) >= 3:
            return word[:-len(suffix)]
    return word


def _keywords(text):
    words = re.findall(r"[a-z]+", (text or '').lower())
    return {_stem(w) for w in words if len(w) >= 3 and w not in _STOPWORDS}


def _rule_keywords(rule):
    """Keywords of the condition part of a rule: '... YES to a, b and c → Recommend X'."""
    desc = rule.description or ''
    match = re.search(r"yes to(.*?)(?:→|->|=>|recommend|$)", desc, flags=re.IGNORECASE | re.DOTALL)
    condition = match.group(1) if match and match.group(1).strip() else desc
    return _keywords(condition) or _keywords(rule.title)


def _assessment_facts():
    return (Fact.query.join(User, User.id == Fact.user_id)
            .filter(User.is_admin == True)  # noqa: E712
            .order_by(Fact.id).all())


def _rank_careers(domain, yes_facts, rules):
    """
    Order the careers of one domain by how well the student's YES answers support them.

    A YES answer supports a rule when the question shares a keyword with the rule's
    condition. An answer that supports several careers is split between them, so a
    rule with broad wording does not win just by matching everything.
    """
    domain_rules = [r for r in rules if (r.domain or '').strip().lower() == domain.lower()]
    wanted = {r.id: _rule_keywords(r) for r in domain_rules}
    score = {r.id: 0.0 for r in domain_rules}
    matched = {r.id: set() for r in domain_rules}

    for fact in yes_facts:
        words = _keywords(fact.content)
        supported = [r for r in domain_rules if wanted[r.id] & words]
        for r in supported:
            score[r.id] += 1.0 / len(supported)
            matched[r.id] |= wanted[r.id] & words

    # Best supported first, then more distinct matched interests, then the older rule.
    ranked = sorted(domain_rules, key=lambda r: (round(score[r.id], 6), len(matched[r.id]), -r.id), reverse=True)
    return [r.title.strip() for r in ranked]


def infer_careers(facts, answers, rules):
    """
    facts:   list of Fact (the questions)
    answers: {fact_id: True/False}
    rules:   list of Rule
    Returns a dict with primary/secondary career, confidence and per-category scores.
    """
    categories = {}
    for f in facts:
        key = (f.category or 'General').strip()
        bucket = categories.setdefault(key.lower(), {'category': key, 'yes': 0, 'total': 0, 'yes_facts': []})
        bucket['total'] += 1
        if answers.get(f.id):
            bucket['yes'] += 1
            bucket['yes_facts'].append(f)

    scores = sorted(
        categories.values(),
        key=lambda b: (b['yes'] / b['total'], b['yes']),
        reverse=True,
    )
    category_scores = [{
        'category': b['category'], 'yes': b['yes'], 'total': b['total'],
        'percent': round(100 * b['yes'] / b['total']),
    } for b in scores]

    if not scores or scores[0]['yes'] == 0:
        return {'primary_career': None, 'secondary_career': None, 'confidence': 0,
                'primary_category': None, 'category_scores': category_scores}

    top = scores[0]
    top_careers = _rank_careers(top['category'], top['yes_facts'], rules) or [top['category']]
    primary = top_careers[0]

    secondary = None
    if len(scores) > 1 and scores[1]['yes'] > 0:
        second = scores[1]
        second_careers = _rank_careers(second['category'], second['yes_facts'], rules) or [second['category']]
        secondary = second_careers[0]
    elif len(top_careers) > 1:
        secondary = top_careers[1]

    return {
        'primary_career': primary,
        'secondary_career': secondary,
        'confidence': round(100 * top['yes'] / top['total']),
        'primary_category': top['category'],
        'category_scores': category_scores,
    }


def _find_career(title):
    if not title:
        return None
    return Career.query.filter(func.lower(Career.title) == title.strip().lower()).first()


@manage_bp.route('/api/submit-assessment', methods=['POST'])
@login_required
def submit_assessment():
    """Score the student's answers on the server, save the result and return it."""
    from datetime import datetime
    from ..model.activity import UserActivity

    user = current_user()
    if not user:
        return jsonify({'success': False, 'error': 'User not found'}), 404

    data = request.get_json() or {}
    raw_answers = data.get('answers')
    if not isinstance(raw_answers, dict) or not raw_answers:
        return jsonify({'success': False, 'error': 'answers are required'}), 400

    facts = _assessment_facts()
    if not facts:
        return jsonify({'success': False, 'error': 'No assessment questions are available yet.'}), 400

    answers = {}
    for key, value in raw_answers.items():
        try:
            fact_id = int(key)
        except (TypeError, ValueError):
            continue
        answers[fact_id] = str(value).strip().lower() in ('yes', 'true', '1')

    missing = [f.id for f in facts if f.id not in answers]
    if missing:
        return jsonify({'success': False, 'error': 'Please answer every question.',
                        'missing': missing}), 400

    result = infer_careers(facts, answers, Rule.query.all())
    if not result['primary_career']:
        return jsonify({
            'success': False,
            'error': 'You answered "No" to every question, so no career could be recommended. '
                     'Please retake the assessment.',
            'result': result,
        }), 422

    user.recommended_career = result['primary_career'][:120]
    user.secondary_career = (result['secondary_career'] or '')[:120] or None
    user.confidence_score = result['confidence']
    user.assessment_completed = True
    user.last_assessment = datetime.utcnow()

    db.session.add(UserActivity(
        user_id=user.id,
        activity_type='assessment_completed',
        description=(f"Career assessment completed. Recommended: {result['primary_career']}"
                     + (f", secondary: {result['secondary_career']}" if result['secondary_career'] else '')),
        score=result['confidence'],
        additional_data={'category_scores': result['category_scores']},
    ))
    db.session.commit()

    primary = _find_career(result['primary_career'])
    secondary = _find_career(result['secondary_career'])
    result['career'] = primary.to_dict() if primary else None
    result['secondary'] = secondary.to_dict() if secondary else None

    return jsonify({'success': True, 'result': result, 'user': user.to_dict()}), 200


@manage_bp.route('/api/user-profile', methods=['GET'])
@login_required
def get_user_profile():
    user = User.query.get(session['user_id'])
    if not user:
        return jsonify({'error': 'User not found'}), 404
    return jsonify(user.to_dict()), 200


# ─── Careers ──────────────────────────────────────────────────────────────────

@manage_bp.route('/api/careers', methods=['GET', 'POST'])
def manage_careers():
    if request.method == 'GET':
        careers = Career.query.all()
        return jsonify([c.to_dict() for c in careers])

    user = current_user()
    if not user or not user.is_admin:
        return jsonify({'error': 'Unauthorized'}), 403

    data = request.get_json() or {}
    try:
        new_career = Career(
            title=data.get('title'),
            category=data.get('category'),
            min_salary=int(data.get('min_salary', 0) or 0),
            max_salary=int(data.get('max_salary', 0) or 0),
            description=data.get('description'),
            required_skills=data.get('required_skills'),
            education_requirements=data.get('education_requirements')
        )
        db.session.add(new_career)
        db.session.commit()
        return jsonify({'success': True, 'career': new_career.to_dict()})
    except Exception as e:
        db.session.rollback()
        print(f"--> create career failed: {e}")
        return jsonify({'error': 'Could not create career'}), 500


@manage_bp.route('/api/careers/<int:career_id>', methods=['PUT', 'DELETE'])
def manage_career_item(career_id):
    user = current_user()
    if not user or not user.is_admin:
        return jsonify({'error': 'Unauthorized'}), 403

    career = Career.query.get(career_id)
    if not career:
        return jsonify({'error': 'Career not found'}), 404

    if request.method == 'DELETE':
        db.session.delete(career)
        db.session.commit()
        return jsonify({'success': True})

    data = request.get_json() or {}
    for field in ['title', 'category', 'description', 'required_skills', 'education_requirements']:
        if field in data:
            setattr(career, field, data[field])
    for field in ['min_salary', 'max_salary']:
        if field in data:
            setattr(career, field, int(data[field] or 0))
    db.session.commit()
    return jsonify(career.to_dict())


# ─── Admin: User CRUD ─────────────────────────────────────────────────────────

@manage_bp.route('/api/users/<int:user_id>', methods=['DELETE'])
@admin_required
def delete_user(user_id):
    current_user_id = session.get('user_id')
    if user_id == current_user_id:
        return jsonify({'error': 'Cannot delete yourself'}), 400

    from ..model.activity import UserActivity
    from ..model.teacher import StudentNote

    try:
        user = User.query.get(user_id)
        if not user:
            return jsonify({'error': 'User not found'}), 404
        if user.is_admin:
            return jsonify({'error': 'Administrator accounts cannot be deleted here'}), 403

        StudentNote.query.filter_by(student_id=user_id).delete()
        UserActivity.query.filter_by(user_id=user_id).delete()
        Fact.query.filter_by(user_id=user_id).delete()
        Rule.query.filter_by(user_id=user_id).delete()
        db.session.delete(user)
        db.session.commit()
        return jsonify({'success': True})
    except Exception as e:
        db.session.rollback()
        print(f"--> delete user failed: {e}")
        return jsonify({'error': 'Could not delete user'}), 500


@manage_bp.route('/api/admin/create-student', methods=['POST'])
@admin_required
def create_student_admin():
    data = request.get_json() or {}
    email = (data.get('email') or '').strip().lower()
    if not email or '@' not in email:
        return jsonify({'error': 'A valid email is required'}), 400
    if User.query.filter_by(email=email).first():
        return jsonify({'error': 'Email already exists'}), 400

    username = (data.get('username') or '').strip() or email.split('@')[0]
    base_username = username
    counter = 1
    while User.query.filter_by(username=username).first():
        username = f"{base_username}_{counter}"
        counter += 1

    # Random one-time password, shown to the admin once and never stored in plain text.
    temp_password = secrets.token_urlsafe(9)
    try:
        user = User(username=username, email=email, is_admin=False)
        user.set_password(temp_password)
        db.session.add(user)
        db.session.commit()
        return jsonify({
            'success': True,
            'message': 'Student created. Give them the temporary password and ask them to change it.',
            'temp_password': temp_password,
            'user': user.to_dict()
        })
    except Exception as e:
        db.session.rollback()
        print(f"--> create student failed: {e}")
        return jsonify({'error': 'Could not create student'}), 500
