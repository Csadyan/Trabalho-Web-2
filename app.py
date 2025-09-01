import os
import uuid
from flask import Flask, render_template, redirect, url_for, session, flash, request, send_from_directory
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from flask_wtf import CSRFProtect
from werkzeug.utils import secure_filename
import bcrypt

from extensions import db
from models import Usuario, Receita, Comentario
from settings import Config
from forms import LoginForm, RegistroForm, ReceitaForm, RegistroRedefinirSenha, RegistroRedefinirSenhaLogin

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

    db.init_app(app)
    csrf = CSRFProtect(app)
    login_manager = LoginManager(app)
    login_manager.login_view = "login"

    with app.app_context():
        db.create_all()

    @login_manager.user_loader
    def load_user(user_id):
        return Usuario.query.get(int(user_id))

    @app.route("/")
    def inicio():
        return redirect(url_for("login"))

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if current_user.is_authenticated:
            return redirect(url_for("home"))
        form = LoginForm()
        if form.validate_on_submit():
            usuario = Usuario.query.filter_by(usuario=form.usuario.data).first()
            if usuario and bcrypt.checkpw(form.senha.data.encode("utf-8"), usuario.senha_hash.encode("utf-8")):
                login_user(usuario, remember=True)
                return redirect(url_for("home"))
            flash("Usuário ou senha inválidos")
        return render_template("login.html", form=form)

    @app.route('/logout', methods=['POST'])
    @login_required
    def logout():
        logout_user()
        return redirect(url_for('login'))


    @app.route("/registrar", methods=["GET", "POST"])
    def registrar():
        if current_user.is_authenticated:
            return redirect(url_for("home"))
        form = RegistroForm()
        if form.validate_on_submit():
            if Usuario.query.filter_by(usuario=form.usuario.data).first():
                flash("Usuário já existe")
            else:
                senha_hash = bcrypt.hashpw(form.senha.data.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
                novo_usuario = Usuario(usuario=form.usuario.data, senha_hash=senha_hash, cargo=form.cargo.data, security_pass_clue=form.pista_palavra_de_segurança.data, security_pass=form.palavra_de_segurança.data)
                db.session.add(novo_usuario)
                db.session.commit()
                flash("Usuário registrado com sucesso!")
                return redirect(url_for("login"))
        return render_template("registrar.html", form=form)

    @app.route("/redefinir_senha/login", methods=["GET", "POST"])
    def redefinir_login():
        form = RegistroRedefinirSenhaLogin()
        if form.validate_on_submit():
            usuario = Usuario.query.filter_by(usuario=form.usuario.data).first()
            if usuario:
                return redirect(url_for("redefinir_senha", usuario_id=usuario.id))
            else:
                flash("Usuário não existe!")
                return redirect(url_for("redefinir_login"))
        return render_template("redefinir_senha_login.html", form=form)

    @app.route("/redefinir_senha/<int:usuario_id>", methods=["GET", "POST"])
    def redefinir_senha(usuario_id):
        usuario = Usuario.query.get_or_404(usuario_id)
        form = RegistroRedefinirSenha()
        
        if form.validate_on_submit():
            if form.senha.data != form.senha_confirmacao.data:
                flash("As senhas não coincidem!")
                return redirect(url_for("redefinir_senha", usuario_id=usuario_id))
            
            if usuario.security_pass != form.palavra_de_segurança.data:
                flash("Palavra de segurança incorreta!")
                return redirect(url_for("redefinir_senha", usuario_id=usuario_id))
            senha_hash = bcrypt.hashpw(form.senha.data.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
            usuario.senha_hash = senha_hash
            db.session.commit()
            
            flash("Senha redefinida com sucesso!")
            return redirect(url_for("login"))
        
        return render_template("redefinir_senha.html", form=form, usuario_id=usuario_id, security_clue = usuario.security_pass_clue)

    @app.route("/home")
    @login_required
    def home():
        receitas = Receita.query.all()
        return render_template("home.html", receitas=receitas, usuario=current_user)

    @app.route("/criar_receita", methods=["GET", "POST"])
    @login_required
    def criar_receita():
        if current_user.cargo != "Chefe":
            flash("Apenas Chefes podem criar receitas.")
            return redirect(url_for("home"))

        form = ReceitaForm()
        if form.validate_on_submit():
            imagem_path = None
            imagem_file = request.files.get("imagem")
            if imagem_file and imagem_file.filename:
                filename = secure_filename(imagem_file.filename)
                unique_name = f"{uuid.uuid4().hex}_{filename}"
                path = os.path.join(app.config['UPLOAD_FOLDER'], unique_name)
                imagem_file.save(path)
                imagem_path = unique_name

            nova_receita = Receita(
                nome=form.nome.data,
                descricao=form.descricao.data,
                ingredientes=form.ingredientes.data,
                modo_de_preparo=form.modo.data,
                imagem=imagem_path,
                usuario_id=current_user.id
            )
            db.session.add(nova_receita)
            db.session.commit()
            flash("Receita criada com sucesso!")
            return redirect(url_for("home"))

        return render_template("criar_receita.html", form=form, usuario=current_user)

    @app.route("/uploads/<path:filename>")
    @login_required
    def serve_upload(filename):
        return send_from_directory(app.config["UPLOAD_FOLDER"], filename)

    @app.route("/receita/<int:receita_id>", methods=["GET", "POST"])
    @login_required
    def detalhes_receita(receita_id):
        receita = Receita.query.get_or_404(receita_id)
        if request.method == "POST":
            titulo = request.form.get("titulo")
            conteudo = request.form.get("conteudo")
            if titulo and conteudo:
                novo_comentario = Comentario(
                    usuario_id=current_user.id,
                    receita_id=receita.id,
                    titulo=titulo,
                    conteudo=conteudo
                )
                db.session.add(novo_comentario)
                db.session.commit()
                flash("Comentário adicionado com sucesso!")
                return redirect(url_for("detalhes_receita", receita_id=receita.id))
        comentarios = Comentario.query.filter_by(receita_id=receita.id).all()
        return render_template("detalhes_receita.html", receita=receita, usuario=current_user, comentarios=comentarios)

    @app.route("/receita/<int:receita_id>/editar", methods=["GET", "POST"])
    @login_required
    def editar_receita(receita_id):
        receita = Receita.query.get_or_404(receita_id)
        if receita.usuario_id != current_user.id:
            flash("Você não tem permissão para editar esta receita.")
            return redirect(url_for("detalhes_receita", receita_id=receita.id))

        form = ReceitaForm(obj=receita)
        if form.validate_on_submit():
            receita.nome = form.nome.data
            receita.descricao = form.descricao.data
            receita.ingredientes = form.ingredientes.data
            receita.modo_de_preparo = form.modo.data
            db.session.commit()
            flash("Receita atualizada com sucesso!")
            return redirect(url_for("detalhes_receita", receita_id=receita.id))

        return render_template("editar_receita.html", form=form, receita=receita, usuario=current_user)

    @app.route("/comentario/<int:comentario_id>/editar", methods=["POST"])
    @login_required
    def editar_comentario(comentario_id):
        comentario = Comentario.query.get_or_404(comentario_id)
        if comentario.usuario_id != current_user.id:
            flash("Você não tem permissão para editar este comentário.")
            return redirect(url_for("detalhes_receita", receita_id=request.form["receita_id"]))
        comentario.titulo = request.form["titulo"]
        comentario.conteudo = request.form["conteudo"]
        db.session.commit()
        flash("Comentário atualizado com sucesso!")
        return redirect(url_for("detalhes_receita", receita_id=request.form["receita_id"]))

    @app.route("/receita/<int:receita_id>/deletar", methods=["POST"])
    @login_required
    def deletar_receita(receita_id):
        receita = Receita.query.get_or_404(receita_id)
        if receita.usuario_id != current_user.id:
            flash("Você não tem permissão para deletar esta receita.")
            return redirect(url_for("detalhes_receita", receita_id=receita.id))
        db.session.delete(receita)
        db.session.commit()
        flash("Receita deletada com sucesso!")
        return redirect(url_for("home"))

    return app

app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
