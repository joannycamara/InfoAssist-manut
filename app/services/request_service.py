from sqlalchemy import or_

from app import db
from app.models.service_request import RequestUpdate, ServiceRequest
from app.models.user import Customer

STATUSES = ["Aceita", "Recusada", "Recebido", "Em análise", "Em manutenção", "Concluído", "Sem reparo"]


class RequestService:
    @staticmethod
    def create(customer, data):
        item = ServiceRequest(
            number=ServiceRequest.new_number(), access_code=ServiceRequest.new_access_code(),
            customer=customer, equipment_type=data["equipment_type"], equipment=data["equipment"].strip(),
            asset_tag=(data.get("asset_tag") or "").strip(), description=data["description"].strip(),
        )
        db.session.add(item)
        db.session.flush()
        db.session.add(RequestUpdate(service_request=item, status=item.status, message="Solicitação enviada e aguardando análise da equipe técnica."))
        db.session.commit()
        return item

    @staticmethod
    def decide(item, decision, note):
        if item.status != "Aguardando análise técnica":
            raise ValueError("Esta solicitação já foi analisada.")
        if decision not in ("Aceita", "Recusada"):
            raise ValueError("Escolha aceitar ou recusar a solicitação.")
        if decision == "Recusada" and not note.strip():
            raise ValueError("Informe a justificativa para recusar a solicitação.")
        item.status = decision
        item.decision_note = note.strip()
        item.public_note = note.strip()
        db.session.add(RequestUpdate(service_request=item, status=decision, message=note.strip() or "Solicitação aprovada pela equipe técnica."))
        db.session.commit()
        return item

    @staticmethod
    def update(item, status, diagnosis, public_note):
        if status not in STATUSES:
            raise ValueError("Status inválido.")
        if item.status in ("Aguardando análise técnica", "Recusada"):
            raise ValueError("A solicitação precisa ser aceita antes de atualizar o serviço.")
        if status == "Sem reparo" and not public_note.strip():
            raise ValueError("Informe a justificativa para atendimento sem reparo.")
        item.status = status
        item.diagnosis = diagnosis.strip()
        item.public_note = public_note.strip()
        db.session.add(RequestUpdate(service_request=item, status=status, message=public_note.strip() or diagnosis.strip() or f"Status atualizado para {status}."))
        db.session.commit()
        return item

    @staticmethod
    def search(query="", status=""):
        records = ServiceRequest.query.join(ServiceRequest.customer)
        if query.strip():
            term = f"%{query.strip()}%"
            records = records.filter(or_(ServiceRequest.number.ilike(term), ServiceRequest.equipment.ilike(term), Customer.name.ilike(term), Customer.email.ilike(term)))
        if status:
            records = records.filter(ServiceRequest.status == status)
        return records.order_by(ServiceRequest.created_at.desc()).all()
