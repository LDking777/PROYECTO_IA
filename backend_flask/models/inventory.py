from ..extensions import db
from datetime import datetime


class Inventory(db.Model):
    __tablename__ = 'inventories'

    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, nullable=False)
    quantity = db.Column(db.Integer, nullable=True)
    price = db.Column(db.Numeric, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    sku = db.Column(db.Text, nullable=True)
    name = db.Column(db.Text, nullable=True)
    description = db.Column(db.Text, nullable=True)

    def to_dict(self):
        return {
            'id': self.id,
            'company_id': self.company_id,
            'quantity': self.quantity,
            'price': float(self.price) if self.price is not None else None,
            'sku': self.sku,
            'name': self.name,
            'description': self.description,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }
