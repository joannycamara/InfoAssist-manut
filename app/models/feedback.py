from datetime import datetime

from app import db


class Feedback(db.Model):
    __tablename__ = "feedback"
    id = db.Column(db.Integer, primary_key=True)
    service_request_id = db.Column(db.Integer, db.ForeignKey("service_requests.id"), unique=True, nullable=False, index=True)
    service_rating = db.Column(db.Integer, nullable=False)
    technician_rating = db.Column(db.Integer, nullable=False)
    platform_rating = db.Column(db.Integer, nullable=False)
    comment = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    service_request = db.relationship("ServiceRequest", back_populates="feedback")
