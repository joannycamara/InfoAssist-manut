from sqlalchemy import func

from app import db
from app.models.feedback import Feedback
from app.models.service_request import ServiceRequest


class FeedbackService:
    @staticmethod
    def save(item, service_rating, technician_rating, platform_rating, comment):
        if item.status != "Concluído":
            raise ValueError("Você poderá avaliar quando o atendimento for concluído.")
        feedback = item.feedback or Feedback(service_request=item)
        feedback.service_rating = service_rating
        feedback.technician_rating = technician_rating
        feedback.platform_rating = platform_rating
        feedback.comment = comment.strip()
        db.session.add(feedback)
        db.session.commit()
        return feedback

    @staticmethod
    def filtered(minimum=0, start=None, end=None):
        query = Feedback.query.join(Feedback.service_request)
        if minimum:
            average_total = Feedback.service_rating + Feedback.technician_rating + Feedback.platform_rating
            query = query.filter(average_total >= minimum * 3)
        if start:
            query = query.filter(Feedback.created_at >= start)
        if end:
            query = query.filter(Feedback.created_at < end)
        return query.order_by(Feedback.created_at.desc()).all()

