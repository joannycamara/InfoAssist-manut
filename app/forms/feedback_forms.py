from flask_wtf import FlaskForm
from wtforms import IntegerField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, NumberRange, Optional, Length


class FeedbackForm(FlaskForm):
    service_rating = IntegerField("Qualidade do serviço", validators=[DataRequired(), NumberRange(1, 5)])
    technician_rating = IntegerField("Atendimento da equipe técnica", validators=[DataRequired(), NumberRange(1, 5)])
    platform_rating = IntegerField("Qualidade e facilidade da plataforma", validators=[DataRequired(), NumberRange(1, 5)])
    comment = TextAreaField("Comentário (opcional)", validators=[Optional(), Length(max=3000)])
    submit = SubmitField("Enviar avaliação")
