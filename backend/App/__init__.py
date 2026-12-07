from flask import Flask, jsonify
import os
from dotenv import load_dotenv
from sqlalchemy import text
from flask_cors import CORS
from .model.user import db
from .model.activity import UserActivity
from .model.teacher import Teacher, StudentNote
from .extensions import oauth
from .routes.auth import auth_bp
from .routes.manage import manage_bp


def create_app():
    # Load .env from project root
    current_dir = os.path.dirname(__file__)
    project_root = os.path.dirname(current_dir)
    env_paths = [os.path.join(project_root, '.env'), os.path.join(os.getcwd(), '.env')]

    for path in env_paths:
        if os.path.exists(path):
            load_dotenv(path)
            print(f"--> Loaded .env from: {path}")
            break

    app = Flask(__name__)
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY') or 'dev_secret_career_guidance_2026_key'

    # Cross-origin cookie settings (required for Vercel → Render)
    is_production = os.getenv('DATABASE_URL') is not None
    app.config['SESSION_COOKIE_SAMESITE'] = 'None' if is_production else 'Lax'
    app.config['SESSION_COOKIE_SECURE'] = True if is_production else False
    app.config['SESSION_COOKIE_HTTPONLY'] = True

    # Build allowed origins list from environment
    allowed_origins = [
        'http://localhost:5500',
        'http://127.0.0.1:5500',
        'http://localhost:3000',
    ]
    # Add any extra origins from env (comma-separated supported)
    frontend_url = os.getenv('FRONTEND_URL', '')
    for url in frontend_url.split(','):
        url = url.strip()
        if url and url not in allowed_origins:
            allowed_origins.append(url)

    print(f"--> CORS allowed origins: {allowed_origins}")

    CORS(app,
         origins=allowed_origins,
         supports_credentials=True,
         allow_headers=['Content-Type', 'Authorization', 'X-Requested-With'],
         methods=['GET', 'POST', 'PUT', 'DELETE', 'OPTIONS'],
         expose_headers=['Content-Type'],
         max_age=600)

    # Ensure Flask instance folder exists
    os.makedirs(app.instance_path, exist_ok=True)

    # Database Configuration
    db_url = os.getenv('DATABASE_URL')
    if db_url:
        if db_url.startswith("postgres://"):
            db_url = db_url.replace("postgres://", "postgresql://", 1)
        print(f"--> CONNECTING TO DATABASE: {db_url.split('@')[-1]}")
        app.config['SQLALCHEMY_DATABASE_URI'] = db_url
    else:
        print("--> WARNING: DATABASE_URL not found. Using SQLite fallback.")
        sqlite_path = os.path.join(app.instance_path, 'app.db')
        sqlite_uri = 'sqlite:///' + sqlite_path.replace('\\', '/')
        app.config['SQLALCHEMY_DATABASE_URI'] = sqlite_uri

    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    db.init_app(app)

    # Initialize OAuth (Google Sign-In server-side callback still supported)
    oauth.init_app(app)
    oauth.register(
        name='google',
        client_id=os.getenv('GOOGLE_CLIENT_ID'),
        client_secret=os.getenv('GOOGLE_CLIENT_SECRET'),
        server_metadata_url='https://accounts.google.com/.well-known/openid-configuration',
        client_kwargs={'scope': 'openid email profile'}
    )

    app.register_blueprint(auth_bp)
    app.register_blueprint(manage_bp)

    # Root health-check
    @app.route('/')
    def index():
        return jsonify({'status': 'ok', 'message': 'Student Guidance API is running'})

    @app.errorhandler(404)
    def not_found_error(e):
        return jsonify({'error': 'Not found', 'status': 404}), 404

    @app.errorhandler(500)
    def internal_error(e):
        return jsonify({'error': 'Internal server error', 'status': 500}), 500

    with app.app_context():
        db.create_all()
        # SQLite column migrations
        try:
            if 'sqlite' in app.config.get('SQLALCHEMY_DATABASE_URI', ''):
                with db.engine.connect() as conn:
                    res = conn.execute(text("PRAGMA table_info('users')")).fetchall()
                    cols = [r[1] for r in res]
                    for col, definition in [
                        ('is_admin',    'BOOLEAN DEFAULT 0'),
                        ('profile_image', 'VARCHAR(255)'),
                        ('first_name',  'VARCHAR(80)'),
                        ('last_name',   'VARCHAR(80)'),
                        ('phone',       'VARCHAR(20)'),
                    ]:
                        if col not in cols:
                            conn.execute(text(f"ALTER TABLE users ADD COLUMN {col} {definition}"))
                            conn.commit()
        except Exception as e:
            print(f"Migration error: {e}")

        from .seed import seed_default_data
        seed_default_data()

    return app
