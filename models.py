# models.py
from extensions import db
from flask_login import UserMixin

class Usuario(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    usuario = db.Column(db.String(80), unique=True, nullable=False)
    senha_hash = db.Column(db.String(255), nullable=False)
    security_pass_clue = db.Column(db.String(128), nullable=False)
    security_pass = db.Column(db.String(128), nullable=False)
    cargo = db.Column(db.String(128), nullable=True, default="Usuario")

    oauth_provider = db.Column(db.String(50), nullable=True)
    oauth_sub = db.Column(db.String(255), nullable=True)

class Receita(db.Model):
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    nome = db.Column(db.String(128), nullable=False)
    descricao = db.Column(db.String(8096), nullable=False)        # note o nome alterado
    ingredientes = db.Column(db.String(8096), nullable=False)
    modo_de_preparo = db.Column(db.String(8096), nullable=False)
    imagem = db.Column(db.String(256), nullable=True)

    usuario_id = db.Column(db.Integer, db.ForeignKey('usuario.id'), nullable=False)
    usuario = db.relationship('Usuario', backref=db.backref('receitas', lazy=True))

class Comentario(db.Model):
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)

    usuario_id = db.Column(db.Integer, db.ForeignKey('usuario.id'), nullable=False)
    receita_id = db.Column(db.Integer, db.ForeignKey('receita.id'), nullable=False)

    titulo = db.Column(db.String(128), nullable=False)
    conteudo = db.Column(db.String(8096), nullable=True)

    usuario = db.relationship('Usuario', backref=db.backref('comentarios', lazy=True))
    receita = db.relationship('Receita', backref=db.backref('comentarios', lazy=True))
