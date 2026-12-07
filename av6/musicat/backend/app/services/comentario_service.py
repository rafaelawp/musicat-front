from ..extensions import db
from ..models import Comentario
from ..models.entidades import agora

def criar_comentario(usuario, campo_alvo, alvo_id, texto):
    comentario = Comentario(autor_id=usuario.id, texto=texto, **{campo_alvo: alvo_id})
    db.session.add(comentario)
    db.session.commit()
    return comentario

def editar_comentario(comentario, texto):
    comentario.texto = texto
    comentario.editado_em = agora()
    db.session.commit()
    return comentario

def alterar_status(comentario, status):
    comentario.status = status
    db.session.commit()
    return comentario

def excluir_comentario(comentario):
    db.session.delete(comentario)
    db.session.commit()
