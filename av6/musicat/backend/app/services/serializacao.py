from ..models import Avaliacao, Artista, Album, Musica, Letra, Partitura, MusicaArtista

def serializar(obj, usuario=None):
    dados = {c.name: getattr(obj, c.name) for c in obj.__table__.columns if c.name != "senha_hash"}
    autor = getattr(obj, "autor", None)
    dados["autor"] = {"id": autor.id, "nome": autor.nome} if autor else None
    dados["pode_editar"] = bool(usuario and (usuario.papel == "admin" or obj.autor_id == usuario.id))
    dados["pode_excluir"] = dados["pode_editar"]

    nome_classe = obj.__class__.__name__
    if nome_classe in ("Artista", "Album", "Musica", "Partitura"):
        campo = nome_classe.lower() + "_id"
        filtros = {"artista_id": None, "album_id": None, "musica_id": None, "partitura_id": None}
        filtros[campo] = obj.id
        consulta = Avaliacao.query.filter_by(**filtros)
        notas = [a.nota for a in consulta.all()]
        dados["nota_media"] = round(sum(notas) / len(notas), 2) if notas else None
        dados["total_avaliacoes"] = len(notas)
        dados["minha_nota"] = next((a.nota for a in consulta.filter_by(usuario_id=usuario.id).all()), None) if usuario else None

    if isinstance(obj, Artista):
        dados["albuns"] = [{"id": a.id, "titulo": a.titulo, "ano": a.ano} for a in Album.query.filter_by(artista_id=obj.id, status="ativo").order_by(Album.ano).all()]
        vinculos = MusicaArtista.query.filter_by(artista_id=obj.id).all()
        dados["musicas"] = [{"id": v.musica.id, "titulo": v.musica.titulo, "principal": v.principal} for v in vinculos if v.musica.status == "ativo"]
    elif isinstance(obj, Album):
        dados["artista"] = {"id": obj.artista.id, "nome": obj.artista.nome}
        dados["musicas"] = [{"id": m.id, "titulo": m.titulo, "ano": m.ano} for m in Musica.query.filter_by(album_id=obj.id, status="ativo").all()]
    elif isinstance(obj, Musica):
        dados["genero"] = {"id": obj.genero.id, "nome": obj.genero.nome} if obj.genero else None
        dados["album"] = {"id": obj.album.id, "titulo": obj.album.titulo} if obj.album else None
        dados["artistas"] = [{"id": v.artista.id, "nome": v.artista.nome, "principal": v.principal} for v in obj.artistas]
        dados["letras"] = [{"id": l.id, "idioma": l.idioma, "texto": l.texto} for l in Letra.query.filter_by(musica_id=obj.id, status="ativo").all()]
        dados["partituras"] = [{"id": p.id, "titulo": p.titulo, "instrumento": p.instrumento.nome, "dificuldade": p.dificuldade, "arquivo_url": p.arquivo_url} for p in Partitura.query.filter_by(musica_id=obj.id, status="ativo").all()]
    elif isinstance(obj, Partitura):
        dados["musica"] = {"id": obj.musica.id, "titulo": obj.musica.titulo}
        dados["instrumento"] = {"id": obj.instrumento.id, "nome": obj.instrumento.nome}
    elif isinstance(obj, Letra):
        dados["musica"] = {"id": obj.musica.id, "titulo": obj.musica.titulo}
    return dados
