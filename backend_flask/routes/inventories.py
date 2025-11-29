from flask import Blueprint, request, jsonify
from ..extensions import db
from ..models.inventory import Inventory

inventories_bp = Blueprint('inventories', __name__)


@inventories_bp.route('/inventory', methods=['GET'])
def list_inventories():
    items = Inventory.query.all()
    return jsonify([i.to_dict() for i in items])


@inventories_bp.route('/inventory', methods=['POST'])
def create_inventory():
    data = request.get_json() or {}
    company_id = data.get('company_id')
    name = data.get('name')
    sku = data.get('sku')
    quantity = data.get('quantity')
    price = data.get('price')
    description = data.get('description')
    if not company_id:
        return jsonify({'message': 'company_id required'}), 400
    item = Inventory(company_id=company_id, name=name, sku=sku, quantity=quantity, price=price, description=description)
    db.session.add(item)
    db.session.commit()
    return jsonify(item.to_dict()), 201
