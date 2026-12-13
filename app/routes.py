from datetime import datetime, time, timedelta

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_user, logout_user
from sqlalchemy import func

from app import db
from app.decorators import role_required
from app.forms.auth_forms import CustomerLoginForm, RegistrationForm, TechnicianLoginForm
from app.forms.feedback_forms import FeedbackForm
from app.forms.request_forms import DecisionForm, ServiceRequestForm, UpdateForm
from app.models.feedback import Feedback
from app.models.service_request import ServiceRequest
from app.models.user import Customer
from app.services.auth_service import AuthService
from app.services.feedback_service import FeedbackService
from app.services.request_service import RequestService, STATUSES

main_bp = Blueprint("main", __name__)
auth_bp = Blueprint("auth", __name__)
customer_bp = Blueprint("customer", __name__)
technician_bp = Blueprint("technician", __name__)


@main_bp.get("/")
def home():
    return render_template("index.html")


@main_bp.route("/acompanhar", methods=["GET", "POST"])
def track():
    result = None
    if request.method == "POST":
        number = request.form.get("number", "").strip().lstrip("#")
        code = request.form.get("access_code", "").strip().upper()
        result = ServiceRequest.query.filter_by(number=number, access_code=code).first()
        if not result:
            flash("Atendimento não encontrado. Confira o número e o código de acesso.", "danger")
    return render_template("solicitacoes/track.html", item=result)


@auth_bp.route("/cadastro", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("customer.dashboard" if current_user.role == "cliente" else "technician.dashboard"))
    form = RegistrationForm()
    if form.validate_on_submit():
        try:
            customer = AuthService.register_customer(form.name.data, form.email.data, form.phone.data, form.affiliation.data, form.campus.data, form.institutional_id.data, form.password.data)
            login_user(customer)
            flash("Cadastro concluído. Agora você pode solicitar uma manutenção.", "success")
            return redirect(url_for("customer.dashboard"))
        except ValueError as error:
            flash(str(error), "danger")
    return render_template("auth/register.html", form=form)


@auth_bp.route("/entrar", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("customer.dashboard" if current_user.role == "cliente" else "technician.dashboard"))
    form = CustomerLoginForm()
    if form.validate_on_submit():
        customer = AuthService.customer_by_email(form.email.data)
        if customer and customer.check_password(form.password.data):
            login_user(customer, remember=request.form.get("remember") == "on")
            return redirect(url_for("customer.dashboard"))
        flash("E-mail ou senha inválidos.", "danger")
    return render_template("auth/login.html", form=form)


@auth_bp.route("/equipe/entrar", methods=["GET", "POST"])
def technician_login():
    if current_user.is_authenticated:
        if current_user.role == "tecnico":
            return redirect(url_for("technician.dashboard"))
        logout_user()
    form = TechnicianLoginForm()
    if form.validate_on_submit():
        technician = AuthService.technician_by_username(form.username.data)
        if technician and technician.check_password(form.password.data):
            login_user(technician, remember=request.form.get("remember") == "on")
            return redirect(url_for("technician.dashboard"))
        flash("Usuário ou senha inválidos.", "danger")
    return render_template("auth/technician_login.html", form=form)


@auth_bp.post("/sair")
def logout():
    logout_user()
    flash("Você saiu da sua conta.", "info")
    return redirect(url_for("main.home"))


@customer_bp.route("/", methods=["GET"])
@role_required("cliente")
def dashboard():
    items = ServiceRequest.query.filter_by(customer_id=current_user.id).order_by(ServiceRequest.created_at.desc()).all()
    return render_template("cliente/dashboard.html", items=items)


@customer_bp.route("/solicitacoes/nova", methods=["GET", "POST"])
@role_required("cliente")
def new_request():
    form = ServiceRequestForm()
    if form.validate_on_submit():
        item = RequestService.create(current_user, form.data)
        flash(f"Solicitação #{item.number} enviada. A equipe técnica ainda precisa avaliá-la.", "success")
        return redirect(url_for("customer.request_detail", request_id=item.id))
    return render_template("solicitacoes/new.html", form=form)


@customer_bp.get("/solicitacoes/<int:request_id>")
@role_required("cliente")
def request_detail(request_id):
    item = ServiceRequest.query.filter_by(id=request_id, customer_id=current_user.id).first_or_404()
    form = FeedbackForm()
    if item.feedback:
        form.service_rating.data = item.feedback.service_rating
        form.technician_rating.data = item.feedback.technician_rating
        form.platform_rating.data = item.feedback.platform_rating
        form.comment.data = item.feedback.comment
    return render_template("solicitacoes/detail.html", item=item, form=form)


@customer_bp.route("/solicitacoes/<int:request_id>/avaliar", methods=["POST"])
@role_required("cliente")
def feedback(request_id):
    item = ServiceRequest.query.filter_by(id=request_id, customer_id=current_user.id).first_or_404()
    form = FeedbackForm()
    if form.validate_on_submit():
        try:
            FeedbackService.save(item, form.service_rating.data, form.technician_rating.data, form.platform_rating.data, form.comment.data or "")
            flash("Obrigado pelo feedback! Sua avaliação foi registrada.", "success")
        except ValueError as error:
            flash(str(error), "danger")
    else:
        flash("Selecione uma nota de 1 a 5 para os três critérios.", "danger")
    return redirect(url_for("customer.request_detail", request_id=item.id))


@technician_bp.get("/")
@role_required("tecnico")
def dashboard():
    query = request.args.get("q", "")
    status = request.args.get("status", "")
    items = RequestService.search(query, status if status in STATUSES + ["Aguardando análise técnica"] else "")
    counts = {s: ServiceRequest.query.filter_by(status=s).count() for s in ["Aguardando análise técnica", "Aceita", "Em análise", "Em manutenção", "Concluído", "Recusada"]}
    return render_template("tecnico/dashboard.html", items=items, counts=counts, query=query, status=status, statuses=STATUSES)


@technician_bp.post("/solicitacoes/<int:request_id>/decisao")
@role_required("tecnico")
def decide(request_id):
    item = ServiceRequest.query.get_or_404(request_id)
    form = DecisionForm()
    decision = request.form.get("decision", "")
    if form.validate_on_submit():
        try:
            RequestService.decide(item, decision, form.note.data or "")
            flash(f"Solicitação #{item.number}: {decision.lower()}.", "success")
        except ValueError as error:
            flash(str(error), "danger")
    return redirect(request.referrer or url_for("technician.dashboard"))


@technician_bp.post("/solicitacoes/<int:request_id>/atualizar")
@role_required("tecnico")
def update_request(request_id):
    item = ServiceRequest.query.get_or_404(request_id)
    form = UpdateForm()
    if form.validate_on_submit():
        try:
            RequestService.update(item, form.status.data, form.diagnosis.data or "", form.public_note.data or "")
            flash("Atendimento atualizado; o cliente já pode ver a atualização.", "success")
        except ValueError as error:
            flash(str(error), "danger")
    return redirect(request.referrer or url_for("technician.dashboard"))


@technician_bp.route("/feedback", methods=["GET"])
@role_required("tecnico")
def feedback_list():
    raw_rating = request.args.get("nota", "")
    try:
        rating = max(0, min(5, int(raw_rating))) if raw_rating else 0
    except ValueError:
        rating = 0
    start = end = None
    try:
        if request.args.get("inicio"):
            start = datetime.combine(datetime.strptime(request.args["inicio"], "%Y-%m-%d").date(), time.min)
        if request.args.get("fim"):
            end = datetime.combine(datetime.strptime(request.args["fim"], "%Y-%m-%d").date() + timedelta(days=1), time.min)
    except ValueError:
        flash("Informe as datas no formato válido.", "warning")
    feedbacks = FeedbackService.filtered(rating, start, end)
    averages = db.session.query(func.avg(Feedback.service_rating), func.avg(Feedback.technician_rating), func.avg(Feedback.platform_rating)).one()
    return render_template("tecnico/feedback.html", feedbacks=feedbacks, rating=rating, averages=averages)
