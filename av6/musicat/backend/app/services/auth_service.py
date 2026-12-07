from sqlalchemy import func
from werkzeug.security import generate_password_hash, check_password_hash
from ..extensions import db
from ..models import Usuario

class EmailExistente(Exception):
    pass

def cadastrar_usuario(nome, email, senha):
    if Usuario.query.filter(func.lower(Usuario.email) == email.lower()).first():
        raise EmailExistente()
    usuario = Usuario(nome=nome, email=email.lower(), senha_hash=generate_password_hash(senha), papel="usuario")
    db.session.add(usuario)
    db.session.commit()
    return usuario

def autenticar(email, senha):
    usuario = Usuario.query.filter(func.lower(Usuario.email) == email.lower()).first()
    if not usuario or not check_password_hash(usuario.senha_hash, senha):
        return None
    return usuario
