from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import StringField, TextAreaField, SelectField, SubmitField, PasswordField
from wtforms.validators import DataRequired, Email, EqualTo, Length, ValidationError
from app.models import User

class RegistrationForm(FlaskForm):
    username = StringField('Ім\'я користувача', 
                          validators=[DataRequired(), Length(min=3, max=80)])
    email = StringField('Email', 
                       validators=[DataRequired(), Email()])
    password = PasswordField('Пароль', 
                            validators=[DataRequired(), Length(min=6)])
    password2 = PasswordField('Повторіть пароль', 
                             validators=[DataRequired(), EqualTo('password')])
    submit = SubmitField('Зареєструватися')
    
    def validate_username(self, username):
        user = User.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError('Це ім\'я вже зайняте. Оберіть інше.')
    
    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError('Цей email вже використовується.')

class LoginForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Пароль', validators=[DataRequired()])
    submit = SubmitField('Увійти')

class ItemForm(FlaskForm):
    title = StringField('Назва речі', validators=[DataRequired(), Length(max=100)])
    description = TextAreaField('Опис', validators=[DataRequired()])
    category = SelectField('Категорія', 
                          choices=[
                              ('одяг', 'Одяг'),
                              ('книги', 'Книги'),
                              ('техніка', 'Техніка'),
                              ('інше', 'Інше')
                          ],
                          validators=[DataRequired()])
    condition = SelectField('Стан', 
                           choices=[
                               ('новий', 'Новий'),
                               ('як новий', 'Як новий'),
                               ('добрий', 'Добрий'),
                               ('задовільний', 'Задовільний')
                           ],
                           validators=[DataRequired()])
    photo = FileField('Фото (необов\'язково)', 
                     validators=[FileAllowed(['jpg', 'jpeg', 'png', 'gif'])])
    submit = SubmitField('Зберегти')
    
class ExchangeForm(FlaskForm):
    sender_item_id = SelectField('Ваша річ для обміну', coerce=int, validators=[DataRequired()])
    message = TextAreaField('Повідомлення (необов\'язково)', validators=[Length(max=500)])
    submit = SubmitField('Запропонувати обмін')