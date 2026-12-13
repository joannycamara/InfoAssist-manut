from flask_wtf import FlaskForm
from wtforms import PasswordField, SelectField, StringField, SubmitField
from wtforms.validators import DataRequired, Email, EqualTo, Length


class RegistrationForm(FlaskForm):
    name = StringField("Nome completo", validators=[DataRequired(), Length(min=3, max=140)])
    email = StringField("E-mail", validators=[DataRequired(), Email(), Length(max=180)])
    phone = StringField("Telefone", validators=[DataRequired(), Length(min=8, max=40)])
    affiliation = SelectField("Vínculo institucional", choices=[("Aluno", "Aluno"), ("Servidor", "Servidor"), ("Colaborador", "Colaborador")], validators=[DataRequired()])
    campus = SelectField("Campus", choices=[("", "Selecione o campus"), ("Natal-Central", "Natal-Central"), ("Natal-Zona Norte", "Natal-Zona Norte"), ("Mossoró", "Mossoró"), ("Parnamirim", "Parnamirim"), ("Outro", "Outro")], validators=[DataRequired()])
    institutional_id = StringField("Matrícula ou SIAPE", validators=[DataRequired(), Length(min=3, max=50)])
    password = PasswordField("Senha", validators=[DataRequired(), Length(min=8, message="Use pelo menos 8 caracteres.")])
    confirm_password = PasswordField("Confirmar senha", validators=[DataRequired(), EqualTo("password", message="As senhas devem ser iguais.")])
    submit = SubmitField("Criar cadastro")


class CustomerLoginForm(FlaskForm):
    email = StringField("E-mail", validators=[DataRequired(), Email()])
    password = PasswordField("Senha", validators=[DataRequired()])
    submit = SubmitField("Entrar")


class TechnicianLoginForm(FlaskForm):
    username = StringField("Usuário", validators=[DataRequired()])
    password = PasswordField("Senha", validators=[DataRequired()])
    submit = SubmitField("Entrar na equipe")
