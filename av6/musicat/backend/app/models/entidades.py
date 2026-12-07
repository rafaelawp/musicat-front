from datetime import datetime, timezone
from sqlalchemy import CheckConstraint, Index, UniqueConstraint, text
from sqlalchemy.orm import declared_attr
from ..extensions import db

def agora(): return datetime.now(timezone.utc)

class Publicacao:
    id = db.Column(db.Integer, primary_key=True)
    autor_id = db.Column(db.Integer, db.ForeignKey("usuario.id", ondelete="RESTRICT"), nullable=False)
    status = db.Column(db.Enum("ativo", "arquivado", name="status_publicacao"), nullable=False, default="ativo")
    criado_em = db.Column(db.DateTime(timezone=True), default=agora, nullable=False)
    atualizado_em = db.Column(db.DateTime(timezone=True), default=agora, onupdate=agora, nullable=False)
    @declared_attr
    def autor(cls):
        return db.relationship("Usuario", foreign_keys=lambda: [cls.autor_id])

class Usuario(db.Model):
    __tablename__="usuario"
    id=db.Column(db.Integer,primary_key=True); nome=db.Column(db.String(120),nullable=False)
    email=db.Column(db.String(255),nullable=False); senha_hash=db.Column(db.String(255),nullable=False)
    papel=db.Column(db.Enum("usuario","admin",name="papel_usuario"),nullable=False,default="usuario")
    criado_em=db.Column(db.DateTime(timezone=True),default=agora,nullable=False)
    __table_args__=(Index("uq_usuario_email_lower",db.func.lower(email),unique=True),)

class Genero(Publicacao,db.Model):
    __tablename__="genero"; nome=db.Column(db.String(80),nullable=False); descricao=db.Column(db.Text)
    __table_args__=(Index("uq_genero_nome_lower", db.func.lower(nome), unique=True),)
class Instrumento(Publicacao,db.Model):
    __tablename__="instrumento"; nome=db.Column(db.String(100),nullable=False,unique=True)
    familia=db.Column(db.Enum("cordas","sopro","percussao","teclas","eletronico",name="familia_instrumento"),nullable=False); descricao=db.Column(db.Text)
class Artista(Publicacao,db.Model):
    __tablename__="artista"; nome=db.Column(db.String(160),nullable=False); tipo=db.Column(db.Enum("solo","banda","grupo",name="tipo_artista"),nullable=False)
    pais=db.Column(db.String(100)); ano_inicio=db.Column(db.Integer); biografia=db.Column(db.Text); foto_url=db.Column(db.Text)
    __table_args__=(UniqueConstraint("nome","tipo",name="uq_artista_nome_tipo"),)
class Album(Publicacao,db.Model):
    __tablename__="album"; titulo=db.Column(db.String(180),nullable=False); artista_id=db.Column(db.Integer,db.ForeignKey("artista.id",ondelete="RESTRICT"),nullable=False)
    ano=db.Column(db.Integer); capa_url=db.Column(db.Text); descricao=db.Column(db.Text); artista=db.relationship("Artista")
    __table_args__=(UniqueConstraint("artista_id","titulo",name="uq_album_artista_titulo"),)
class Musica(Publicacao,db.Model):
    __tablename__="musica"; titulo=db.Column(db.String(180),nullable=False); genero_id=db.Column(db.Integer,db.ForeignKey("genero.id",ondelete="RESTRICT"),nullable=False)
    album_id=db.Column(db.Integer,db.ForeignKey("album.id",ondelete="RESTRICT")); duracao_seg=db.Column(db.Integer); ano=db.Column(db.Integer); link_externo=db.Column(db.Text)
    genero=db.relationship("Genero"); album=db.relationship("Album"); artistas=db.relationship("MusicaArtista",back_populates="musica",cascade="all, delete-orphan")
class MusicaArtista(db.Model):
    __tablename__="musica_artista"; musica_id=db.Column(db.Integer,db.ForeignKey("musica.id",ondelete="CASCADE"),primary_key=True); artista_id=db.Column(db.Integer,db.ForeignKey("artista.id",ondelete="RESTRICT"),primary_key=True)
    principal=db.Column(db.Boolean,nullable=False,default=False); artista=db.relationship("Artista"); musica=db.relationship("Musica",back_populates="artistas")
    __table_args__=(Index("uq_musica_artista_principal", "musica_id", unique=True, postgresql_where=text("principal = true"), sqlite_where=text("principal = 1")),)
class Letra(Publicacao,db.Model):
    __tablename__="letra"; musica_id=db.Column(db.Integer,db.ForeignKey("musica.id",ondelete="RESTRICT"),nullable=False); idioma=db.Column(db.String(8),nullable=False); texto=db.Column(db.Text,nullable=False); musica=db.relationship("Musica")
    __table_args__=(UniqueConstraint("musica_id","idioma",name="uq_letra_musica_idioma"),)
class Partitura(Publicacao,db.Model):
    __tablename__="partitura"; titulo=db.Column(db.String(180),nullable=False); musica_id=db.Column(db.Integer,db.ForeignKey("musica.id",ondelete="RESTRICT"),nullable=False)
    instrumento_id=db.Column(db.Integer,db.ForeignKey("instrumento.id",ondelete="RESTRICT"),nullable=False); dificuldade=db.Column(db.Enum("iniciante","intermediario","avancado",name="dificuldade_partitura"),nullable=False)
    arquivo_url=db.Column(db.Text,nullable=False); descricao=db.Column(db.Text); musica=db.relationship("Musica"); instrumento=db.relationship("Instrumento")
class Comentario(Publicacao,db.Model):
    __tablename__="comentario"; texto=db.Column(db.String(1000),nullable=False); editado_em=db.Column(db.DateTime(timezone=True))
    artista_id=db.Column(db.Integer,db.ForeignKey("artista.id",ondelete="CASCADE")); album_id=db.Column(db.Integer,db.ForeignKey("album.id",ondelete="CASCADE")); musica_id=db.Column(db.Integer,db.ForeignKey("musica.id",ondelete="CASCADE")); partitura_id=db.Column(db.Integer,db.ForeignKey("partitura.id",ondelete="CASCADE"))
    __table_args__=(CheckConstraint("length(texto) BETWEEN 1 AND 1000"),CheckConstraint("(CASE WHEN artista_id IS NOT NULL THEN 1 ELSE 0 END + CASE WHEN album_id IS NOT NULL THEN 1 ELSE 0 END + CASE WHEN musica_id IS NOT NULL THEN 1 ELSE 0 END + CASE WHEN partitura_id IS NOT NULL THEN 1 ELSE 0 END) = 1",name="ck_comentario_alvo_unico"),)
class Avaliacao(db.Model):
    __tablename__="avaliacao"; id=db.Column(db.Integer,primary_key=True); usuario_id=db.Column(db.Integer,db.ForeignKey("usuario.id",ondelete="CASCADE"),nullable=False)
    artista_id=db.Column(db.Integer,db.ForeignKey("artista.id",ondelete="CASCADE")); album_id=db.Column(db.Integer,db.ForeignKey("album.id",ondelete="CASCADE")); musica_id=db.Column(db.Integer,db.ForeignKey("musica.id",ondelete="CASCADE")); partitura_id=db.Column(db.Integer,db.ForeignKey("partitura.id",ondelete="CASCADE"))
    nota=db.Column(db.Integer,nullable=False); criado_em=db.Column(db.DateTime(timezone=True),default=agora,nullable=False); atualizado_em=db.Column(db.DateTime(timezone=True),default=agora,onupdate=agora,nullable=False)
    __table_args__=(CheckConstraint("nota BETWEEN 1 AND 5",name="ck_avaliacao_nota"),CheckConstraint("(CASE WHEN artista_id IS NOT NULL THEN 1 ELSE 0 END + CASE WHEN album_id IS NOT NULL THEN 1 ELSE 0 END + CASE WHEN musica_id IS NOT NULL THEN 1 ELSE 0 END + CASE WHEN partitura_id IS NOT NULL THEN 1 ELSE 0 END) = 1",name="ck_avaliacao_alvo_unico"),)

Index("uq_avaliacao_artista", Avaliacao.usuario_id, Avaliacao.artista_id, unique=True, postgresql_where=text("artista_id IS NOT NULL"))
Index("uq_avaliacao_album", Avaliacao.usuario_id, Avaliacao.album_id, unique=True, postgresql_where=text("album_id IS NOT NULL"))
Index("uq_avaliacao_musica", Avaliacao.usuario_id, Avaliacao.musica_id, unique=True, postgresql_where=text("musica_id IS NOT NULL"))
Index("uq_avaliacao_partitura", Avaliacao.usuario_id, Avaliacao.partitura_id, unique=True, postgresql_where=text("partitura_id IS NOT NULL"))
