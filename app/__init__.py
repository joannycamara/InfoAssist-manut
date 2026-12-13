from pathlib import Path

from flask import Flask
from flask_login import LoginManager
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFProtect

from config import Config

db = SQLAlchemy()
login_manager = LoginManager()
csrf = CSRFProtect()


def create_app(config_class=Config):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(config_class)
    Path(app.instance_path).mkdir(parents=True, exist_ok=True)
    # SQLite stays in instance/ so running the app from another directory is safe.
    if app.config["SQLALCHEMY_DATABASE_URI"] == "sqlite:///infoassist.sqlite":
        app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{Path(app.instance_path) / 'infoassist.sqlite'}"
    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"
    login_manager.login_message = "Entre na sua conta para continuar."
    login_manager.login_message_category = "warning"
    csrf.init_app(app)

    from app import models  # noqa: F401
    from app.routes import auth_bp, main_bp, customer_bp, technician_bp
    from app.forms.request_forms import UpdateForm
    from app.models.service_request import ServiceRequest

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(customer_bp, url_prefix="/cliente")
    app.register_blueprint(technician_bp, url_prefix="/equipe")

    @app.context_processor
    def inject_shared_template_data():
        return {"ServiceRequest": ServiceRequest, "UpdateForm": UpdateForm}

    with app.app_context():
        db.create_all()
        from app.services.auth_service import AuthService
        AuthService.ensure_demo_technician()

    return app


@login_manager.user_loader
def load_user(identity):
    from app.models.user import Customer, Technician

    try:
        role, raw_id = identity.split(":", 1)
        model = Customer if role == "cliente" else Technician if role == "tecnico" else None
        return db.session.get(model, int(raw_id)) if model else None
    except (ValueError, TypeError):
        return None
