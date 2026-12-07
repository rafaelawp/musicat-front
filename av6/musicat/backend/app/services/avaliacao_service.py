from ..extensions import db
from ..models import Avaliacao

def salvar_avaliacao(usuario, campo_alvo, alvo_id, nota):
    filtros = {campo_alvo: alvo_id, "usuario_id": usuario.id}
    avaliacao = Avaliacao.query.filter_by(**filtros).first()
    if avaliacao:
        avaliacao.nota = nota
    else:
        avaliacao = Avaliacao(**filtros, nota=nota)
        db.session.add(avaliacao)
    db.session.commit()
    return avaliacao

def remover_avaliacao(usuario_id, campo_alvo, alvo_id):
    avaliacao = Avaliacao.query.filter_by(**{campo_alvo: alvo_id, "usuario_id": usuario_id}).first()
    if avaliacao:
        db.session.delete(avaliacao)
        db.session.commit()
