from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash

from app import db


class Customer(UserMixin, db.Model):
    __tablename__ = "customers"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(140), nullable=False)
    email = db.Column(db.String(180), unique=True, index=True, nullable=False)
    phone = db.Column(db.String(40), nullable=False)
    affiliation = db.Column(db.String(32), nullable=False)
    campus = db.Column(db.String(100), nullable=False)
    institutional_id = db.Column(db.String(50), nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    created_at = db.Column(db.DateTime, server_default=db.func.now(), nullable=False)
    requests = db.relationship("ServiceRequest", back_populates="customer", cascade="all, delete-orphan")

    @property
    def role(self):
        return "cliente"

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def get_id(self):
        return f"cliente:{self.id}"


class Technician(UserMixin, db.Model):
    __tablename__ = "technicians"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(140), nullable=False)
    username = db.Column(db.String(80), unique=True, index=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)

    @property
    def role(self):
        return "tecnico"

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def get_id(self):
        return f"tecnico:{self.id}"
