from flask import Blueprint, request, jsonify
from ..extensions import db
from ..models.user import User

users_bp = Blueprint('users', __name__)


@users_bp.route('/', methods=['GET'])
def list_users():
    users = User.query.all()
    # map model to frontend expected shape (name field)
    data = [
        {
            'id': u.id,
            'name': u.username,
            'email': u.email,
            'created_at': u.created_at.isoformat() if u.created_at else None,
        }
        for u in users
    ]
    return jsonify(data)


@users_bp.route('/<int:user_id>', methods=['GET'])
def get_user(user_id):
    u = User.query.get_or_404(user_id)
    return jsonify({'id': u.id, 'name': u.username, 'email': u.email, 'created_at': u.created_at.isoformat() if u.created_at else None})


@users_bp.route('/', methods=['POST'])
def create_user():
    data = request.get_json() or {}
    name = data.get('name') or data.get('username')
    email = data.get('email')
    password = data.get('password')
    if not name or not password:
        return jsonify({'message': 'name and password required'}), 400
    # check existing
    existing = User.query.filter((User.username == name) | (User.email == email)).first()
    if existing:
        return jsonify({'message': 'User already exists'}), 400
    user = User(username=name, email=email)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    return jsonify({'id': user.id, 'name': user.username, 'email': user.email, 'created_at': user.created_at.isoformat() if user.created_at else None}), 201


@users_bp.route('/<int:user_id>', methods=['PUT'])
def update_user(user_id):
    u = User.query.get_or_404(user_id)
    data = request.get_json() or {}
    name = data.get('name') or data.get('username')
    email = data.get('email')
    password = data.get('password')
    if name:
        u.username = name
    if email is not None:
        u.email = email
    if password:
        u.set_password(password)
    db.session.commit()
    return jsonify({'message': 'updated'})


@users_bp.route('/<int:user_id>', methods=['DELETE'])
def delete_user(user_id):
    u = User.query.get_or_404(user_id)
    db.session.delete(u)
    db.session.commit()
    return ('', 204)
