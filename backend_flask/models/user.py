from ..extensions import db
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from ..extensions import db as _db

try:
    import bcrypt
except Exception:
    bcrypt = None


class User(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    # Map the model attribute `username` to the database column `full_name`
    # Some deployments (existing Postgres) use `full_name` as the column.
    username = db.Column('full_name', db.String(128), unique=True, nullable=False)
    email = db.Column(db.String(256), unique=True, nullable=True)
    password_hash = db.Column(db.String(256), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def set_password(self, password: str):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        # Try werkzeug first (app-generated hashes)
        try:
            return check_password_hash(self.password_hash, password)
        except ValueError:
            # Hash format not recognized by werkzeug
            pass

        # If stored as bcrypt ($2b$... / $2y$...), verify with bcrypt
        if bcrypt and isinstance(self.password_hash, str) and self.password_hash.startswith('$2'):
            try:
                return bcrypt.checkpw(password.encode('utf-8'), self.password_hash.encode('utf-8'))
            except Exception:
                return False

        # If stored password looks like plain-text (no $ separators), accept match and re-hash
        if isinstance(self.password_hash, str) and ('$' not in self.password_hash):
            if self.password_hash == password:
                # re-hash with werkzeug and persist
                self.set_password(password)
                try:
                    _db.session.add(self)
                    _db.session.commit()
                except Exception:
                    # if commit fails, ignore the persistence but login succeeds
                    pass
                return True

        return False

    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }
