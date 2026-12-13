import secrets
from datetime import datetime

from app import db


class ServiceRequest(db.Model):
    __tablename__ = "service_requests"
    id = db.Column(db.Integer, primary_key=True)
    number = db.Column(db.String(24), unique=True, index=True, nullable=False)
    access_code = db.Column(db.String(16), nullable=False)
    customer_id = db.Column(db.Integer, db.ForeignKey("customers.id"), nullable=False, index=True)
    equipment_type = db.Column(db.String(60), nullable=False)
    equipment = db.Column(db.String(180), nullable=False)
    asset_tag = db.Column(db.String(80), nullable=True)
    description = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(40), nullable=False, default="Aguardando análise técnica", index=True)
    decision_note = db.Column(db.Text, nullable=True)
    diagnosis = db.Column(db.Text, nullable=True)
    public_note = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    customer = db.relationship("Customer", back_populates="requests")
    updates = db.relationship("RequestUpdate", back_populates="service_request", cascade="all, delete-orphan", order_by="RequestUpdate.created_at.desc()")
    feedback = db.relationship("Feedback", back_populates="service_request", uselist=False, cascade="all, delete-orphan")

    @staticmethod
    def new_number():
        while True:
            candidate = f"{datetime.now().year}-{secrets.randbelow(900000) + 100000}"
            if not ServiceRequest.query.filter_by(number=candidate).first():
                return candidate

    @staticmethod
    def new_access_code():
        return f"IFRN-{secrets.token_hex(2).upper()}"


class RequestUpdate(db.Model):
    __tablename__ = "request_updates"
    id = db.Column(db.Integer, primary_key=True)
    service_request_id = db.Column(db.Integer, db.ForeignKey("service_requests.id"), nullable=False, index=True)
    status = db.Column(db.String(40), nullable=False)
    message = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    service_request = db.relationship("ServiceRequest", back_populates="updates")
