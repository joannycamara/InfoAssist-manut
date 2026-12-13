from flask_wtf import FlaskForm
from wtforms import SelectField, StringField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Length, Optional


class ServiceRequestForm(FlaskForm):
    equipment_type = SelectField("Tipo de equipamento", choices=[("", "Selecione"), ("Computador", "Computador"), ("Notebook", "Notebook"), ("Impressora", "Impressora"), ("Monitor", "Monitor"), ("Outro", "Outro")], validators=[DataRequired()])
    equipment = StringField("Identificação do equipamento", validators=[DataRequired(), Length(max=180)])
    asset_tag = StringField("Patrimônio ou número de série", validators=[Optional(), Length(max=80)])
    description = TextAreaField("Descrição do problema", validators=[DataRequired(), Length(min=10, max=4000)])
    submit = SubmitField("Enviar para avaliação técnica")


class DecisionForm(FlaskForm):
    note = TextAreaField("Mensagem para o cliente", validators=[Optional(), Length(max=2000)])


class UpdateForm(FlaskForm):
    status = SelectField("Status", choices=[(s, s) for s in ["Recebido", "Em análise", "Em manutenção", "Concluído", "Sem reparo"]], validators=[DataRequired()])
    diagnosis = TextAreaField("Diagnóstico técnico", validators=[Optional(), Length(max=4000)])
    public_note = TextAreaField("Observação visível ao cliente", validators=[Optional(), Length(max=2000)])
