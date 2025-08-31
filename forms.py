from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, TextAreaField, FileField, RadioField, SubmitField
from wtforms.validators import DataRequired, Length

class LoginForm(FlaskForm):
    usuario = StringField('Usuário', validators=[DataRequired(), Length(max=80)])
    senha = PasswordField('Senha', validators=[DataRequired()])
    submit = SubmitField('Entrar')

class RegistroForm(FlaskForm):
    usuario = StringField('Usuário', validators=[DataRequired(), Length(max=80)])
    senha = PasswordField('Senha', validators=[DataRequired()])
    cargo = RadioField('Cargo', choices=[('Usuario','Usuário'),('Chefe','Chefe')], default='Usuario')
    submit = SubmitField('Registrar')

class ReceitaForm(FlaskForm):
    nome = StringField('Nome', validators=[DataRequired(), Length(max=128)])
    descricao = TextAreaField('Descrição', validators=[DataRequired()])
    ingredientes = TextAreaField('Ingredientes', validators=[DataRequired()])
    modo = TextAreaField('Modo de preparo', validators=[DataRequired()])
    imagem = FileField('Imagem (opcional)')
    submit = SubmitField('Salvar')
