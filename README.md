# Projeto Flask CRUD com SQLAlchemy

Este é um exemplo de CRUD usando Flask e SQLAlchemy.

## Como Executar


1. Instale as dependências:
   pip install -r requirements.txt

2. Execute o aplicativo:
   Instancie seu .env:
      # Chave secreta para sessões e CSRF
      SECRET_KEY=uma_chave_super_secreta_aqui

      # URI do banco de dados
      DATABASE_URI=sqlite:///database.db

      # Pasta para uploads
      UPLOAD_FOLDER=uploads

3. Execute o aplicativo:
   python app.py

4. Acesse no navegador:
   - http://127.0.0.1:5000/