from flask import Blueprint, request, jsonify
from ..extensions import db
from ..models.company import Company

companies_bp = Blueprint('companies', __name__)


@companies_bp.route('/companies', methods=['GET'])
def list_companies():
    comps = Company.query.all()
    return jsonify([c.to_dict() for c in comps])


@companies_bp.route('/companies', methods=['POST'])
def create_company():
    data = request.get_json() or {}
    name = data.get('name')
    description = data.get('description')
    owner_id = data.get('owner_id')
    if not name:
        return jsonify({'message': 'name required'}), 400
    c = Company(name=name, description=description, owner_id=owner_id)
    db.session.add(c)
    db.session.commit()
    return jsonify(c.to_dict()), 201
