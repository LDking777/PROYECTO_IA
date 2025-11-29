from flask import Blueprint, request, jsonify, current_app
from ..extensions import db
from ..models.user import User
from flask_jwt_extended import create_access_token
from datetime import timedelta

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json() or {}
    username = data.get('username') or data.get('email')
    email = data.get('email')
    password = data.get('password')

    if not username or not password:
        return jsonify({'message': 'username and password required'}), 400

    # check if user exists
    existing = None
    if email:
        existing = User.query.filter((User.username == username) | (User.email == email)).first()
    else:
        existing = User.query.filter_by(username=username).first()

    if existing:
        return jsonify({'message': 'User already exists'}), 400

    user = User(username=username, email=email)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()

    access_token = create_access_token(identity={'id': user.id, 'username': user.username})
    return jsonify({'user': user.to_dict(), 'token': access_token}), 201


@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json() or {}
    identifier = data.get('username') or data.get('email')
    password = data.get('password')

    if not identifier or not password:
        return jsonify({'message': 'identifier and password required'}), 400

    user = User.query.filter((User.username == identifier) | (User.email == identifier)).first()
    if not user or not user.check_password(password):
        return jsonify({'message': 'Invalid credentials'}), 400

    access_token = create_access_token(identity={'id': user.id, 'username': user.username})
    return jsonify({'user': user.to_dict(), 'token': access_token})


@auth_bp.route('/', methods=['GET'])
def index():
    """Simple diagnostic endpoint for the auth blueprint."""
    base = request.host_url.rstrip('/')
    return jsonify({
        'message': 'Auth blueprint is active',
        'endpoints': {
            'register': f'{base}/api/auth/register (POST)',
            'login': f'{base}/api/auth/login (POST)'
        }
    })
