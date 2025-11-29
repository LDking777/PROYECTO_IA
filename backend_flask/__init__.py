from flask import Flask, send_from_directory, jsonify
from flask_cors import CORS
import os
from dotenv import load_dotenv
import sys

# Ensure project root is on sys.path so top-level `model` package is importable
_project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if _project_root not in sys.path:
    sys.path.insert(0, _project_root)

from .config import DevelopmentConfig, ProductionConfig
from .extensions import db, jwt
from .routes.auth import auth_bp
from .routes.users import users_bp
from .routes.companies import companies_bp
from .routes.inventories import inventories_bp
from .routes.ml import ml_bp
from .routes.chatbot_ui import chatbot_ui


def create_app(config_name: str | None = None):
    """Application factory. Use `config_name='production'` for production settings."""
    # Determine frontend path (project_root/frontend)
    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
    frontend_path = os.path.join(project_root, 'frontend')

    # If frontend exists, we'll serve it; otherwise disable static serving
    if os.path.isdir(frontend_path):
        app = Flask(__name__, static_folder=frontend_path, static_url_path='')
    else:
        app = Flask(__name__, static_folder=None)

    # Load environment variables from backend/.env (if present)
    env_path = os.path.join(project_root, 'backend', '.env')
    if os.path.exists(env_path):
        load_dotenv(env_path)

    # If individual PG env vars exist but DATABASE_URL is not set, construct it
    if not os.environ.get('DATABASE_URL'):
        pg_user = os.environ.get('PGUSER')
        pg_host = os.environ.get('PGHOST')
        pg_db = os.environ.get('PGDATABASE')
        pg_pass = os.environ.get('PGPASSWORD')
        pg_port = os.environ.get('PGPORT')
        if pg_user and pg_host and pg_db:
            pg_port = pg_port or '5432'
            if pg_pass:
                os.environ['DATABASE_URL'] = f"postgresql://{pg_user}:{pg_pass}@{pg_host}:{pg_port}/{pg_db}"
            else:
                os.environ['DATABASE_URL'] = f"postgresql://{pg_user}@{pg_host}:{pg_port}/{pg_db}"

    # Load configuration
    if config_name == 'production':
        app.config.from_object(ProductionConfig)
    else:
        app.config.from_object(DevelopmentConfig)

    # Initialize extensions
    db.init_app(app)
    jwt.init_app(app)

    # Configure CORS for API routes (can be overridden with env var)
    CORS(app, resources={r"/api/*": {"origins": app.config.get('CORS_ORIGINS', '*')}})

    # Register blueprints
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    # Register api endpoints under single /api prefix so frontend paths match exactly
    app.register_blueprint(users_bp, url_prefix='/api')
    app.register_blueprint(companies_bp, url_prefix='/api')
    app.register_blueprint(inventories_bp, url_prefix='/api')
    app.register_blueprint(ml_bp, url_prefix='/api')
    # Chatbot UI (serves model templates/static)
    app.register_blueprint(chatbot_ui)

    # Create DB tables automatically in development
    with app.app_context():
        if app.config.get('AUTO_CREATE_DB'):
            db.create_all()

    # Health check
    @app.route('/health', methods=['GET'])
    def health():
        return ('OK', 200)

    # Serve frontend static files if present.
    if os.path.isdir(frontend_path):
        # Serve index and other static assets for SPA-style frontend
        @app.route('/', defaults={'path': ''})
        @app.route('/<path:path>')
        def serve_frontend(path):
            if path != '' and os.path.exists(os.path.join(frontend_path, path)):
                return send_from_directory(frontend_path, path)
            # fallback to index.html
            index_file = os.path.join(frontend_path, 'index.html')
            if os.path.exists(index_file):
                return send_from_directory(frontend_path, 'index.html')
            return jsonify({'service': 'backend_flask', 'status': 'running', 'auth_index': '/api/auth/'}), 200
    else:
        @app.route('/', methods=['GET'])
        def index():
            return jsonify({'service': 'backend_flask', 'status': 'running', 'auth_index': '/api/auth/'}), 200

    return app
