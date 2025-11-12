from flask_wtf import FlaskForm
from wtforms import BooleanField, PasswordField, StringField, SubmitField
from wtforms.validators import Email, EqualTo, Length, DataRequired, ValidationError

from ..models import User


class LoginForm(FlaskForm):
    username = StringField("用户名", validators=[DataRequired(), Length(min=3, max=64)])
    password = PasswordField("密码", validators=[DataRequired(), Length(min=6, max=128)])
    remember_me = BooleanField("记住我")
    submit = SubmitField("登录")


class RegisterForm(FlaskForm):
    username = StringField("用户名", validators=[DataRequired(), Length(min=3, max=64)])
    email = StringField("邮箱", validators=[DataRequired(), Email(), Length(max=128)])
    password = PasswordField("密码", validators=[DataRequired(), Length(min=6, max=128)])
    password_confirm = PasswordField(
        "确认密码",
        validators=[
            DataRequired(),
            EqualTo("password", message="两次输入的密码不一致"),
        ],
    )
    submit = SubmitField("注册")

    def validate_username(self, field: StringField) -> None:
        if User.query.filter_by(username=field.data).first():
            raise ValidationError("用户名已存在，请更换一个。")

    def validate_email(self, field: StringField) -> None:
        if User.query.filter_by(email=field.data).first():
            raise ValidationError("邮箱已被注册。")

