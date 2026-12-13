from sqlalchemy import func

from app import db
from app.models.user import Customer, Technician


class AuthService:
    @staticmethod
    def ensure_demo_technician():
        if not Technician.query.filter_by(username="tecnico").first():
            technician = Technician(name="Marina Souza", username="tecnico")
            technician.set_password("ifrn2025")
            db.session.add(technician)
            db.session.commit()

    @staticmethod
    def register_customer(name, email, phone, affiliation, campus, institutional_id, password):
        normalized_email = email.strip().lower()
        if Customer.query.filter(func.lower(Customer.email) == normalized_email).first():
            raise ValueError("Este e-mail já está cadastrado. Entre na sua conta.")
        customer = Customer(name=name.strip(), email=normalized_email, phone=phone.strip(), affiliation=affiliation, campus=campus, institutional_id=institutional_id.strip())
        customer.set_password(password)
        db.session.add(customer)
        db.session.commit()
        return customer

    @staticmethod
    def customer_by_email(email):
        return Customer.query.filter(func.lower(Customer.email) == email.strip().lower()).first()

    @staticmethod
    def technician_by_username(username):
        return Technician.query.filter(func.lower(Technician.username) == username.strip().lower()).first()
