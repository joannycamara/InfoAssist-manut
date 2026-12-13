from app import create_app, db
from app.models import Customer, Feedback, RequestUpdate, ServiceRequest, Technician

app = create_app()

__all__ = ["app", "db", "Customer", "Technician", "ServiceRequest", "RequestUpdate", "Feedback"]
