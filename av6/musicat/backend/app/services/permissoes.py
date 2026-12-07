from flask_jwt_extended import get_jwt_identity
from ..models import Usuario

def usuario_atual():
    ident=get_jwt_identity()
    return Usuario.query.get(int(ident)) if ident else None

def pode_modificar(usuario, publicacao):
    return bool(usuario and (usuario.papel == "admin" or publicacao.autor_id == usuario.id))
