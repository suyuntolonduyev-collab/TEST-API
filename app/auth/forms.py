from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, SubmitField
from wtforms.validators import DataRequired, Email, EqualTo, Length, ValidationError
from ..models import User


class RegistrationForm(FlaskForm):
    username = StringField("Имя пользователя",
                           validators=[DataRequired(), Length(3, 64)])
    email = StringField("Email",
                        validators=[DataRequired(), Email(), Length(max=120)])
    password = PasswordField("Пароль",
                             validators=[DataRequired(), Length(min=6, max=128)])
    password2 = PasswordField("Повторите пароль",
                              validators=[DataRequired(), EqualTo("password", "Пароли не совпадают")])
    submit = SubmitField("Зарегистрироваться")

    def validate_username(self, field):
        if User.query.filter_by(username=field.data.strip()).first():
            raise ValidationError("Это имя уже занято.")

    def validate_email(self, field):
        if User.query.filter_by(email=field.data.strip().lower()).first():
            raise ValidationError("Этот email уже зарегистрирован.")


class LoginForm(FlaskForm):
    email = StringField("Email", validators=[DataRequired(), Email()])
    password = PasswordField("Пароль", validators=[DataRequired()])
    remember = BooleanField("Запомнить меня")
    submit = SubmitField("Войти")
