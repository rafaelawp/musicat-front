from ..extensions import db
from ..models import Artista, Album, Musica, Genero, Instrumento, MusicaArtista, Letra, Partitura

DEPENDENCIAS = {
    Artista: [(Album, "artista_id"), (MusicaArtista, "artista_id")],
    Album: [(Musica, "album_id")],
    Genero: [(Musica, "genero_id")],
    Instrumento: [(Partitura, "instrumento_id")],
    Musica: [(Letra, "musica_id"), (Partitura, "musica_id")],
}

class DependenciaExistente(Exception):
    pass

def excluir_publicacao(publicacao):
    for modelo, campo in DEPENDENCIAS.get(type(publicacao), []):
        if modelo.query.filter_by(**{campo: publicacao.id}).first():
            raise DependenciaExistente("Não é possível excluir: existem publicações dependentes.")
    db.session.delete(publicacao)
    db.session.commit()

def alterar_status(publicacao, status):
    publicacao.status = status
    db.session.commit()
    return publicacao
