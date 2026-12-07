from ..extensions import db
from ..models import Usuario

class UsuarioNaoEncontrado(Exception):
    pass

def promover_usuario(usuario_id):
    usuario = db.session.get(Usuario, usuario_id)
    if not usuario:
        raise UsuarioNaoEncontrado()
    usuario.papel = "admin"
    db.session.commit()
    return usuario
