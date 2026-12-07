from app.extensions import db
from app.models import Artista,Genero,Musica,Comentario,Avaliacao

def token(client,email):
 r=client.post('/api/auth/login',json={'email':email,'senha':'senha123'});return {'Authorization':'Bearer '+r.json['token']}
def test_publicacao_autor_e_permissoes(client):
 h=token(client,'a@a.com');r=client.post('/api/artistas',headers=h,json={'nome':'Artista X','tipo':'solo'});assert r.status_code==201
 assert client.put('/api/artistas/1',headers=token(client,'b@b.com'),json={'nome':'Alterado'}).status_code==403
 assert client.put('/api/artistas/1',headers=token(client,'c@c.com'),json={'nome':'Alterado'}).status_code==200
def test_dono_nao_gerencia_comentario_alheio(client):
 autor=token(client,'a@a.com');outro=token(client,'b@b.com')
 client.post('/api/artistas',headers=autor,json={'nome':'Artista X','tipo':'solo'})
 c=client.post('/api/artistas/1/comentarios',headers=outro,json={'texto':'Comentário'});cid=c.json['id']
 assert client.delete(f'/api/comentarios/{cid}',headers=autor).status_code==403
def test_avaliacao_propria_bloqueada_e_unica(client, app):
 h=token(client,'a@a.com');client.post('/api/artistas',headers=h,json={'nome':'Artista X','tipo':'solo'})
 assert client.put('/api/artistas/1/avaliacao',headers=h,json={'nota':5}).status_code==403
 h2=token(client,'b@b.com');assert client.put('/api/artistas/1/avaliacao',headers=h2,json={'nota':4}).status_code==200
 assert client.put('/api/artistas/1/avaliacao',headers=h2,json={'nota':3}).status_code==200
 with app.app_context():
  assert Avaliacao.query.count()==1
def test_arquivamento_oculta_listagem_publica(client):
 h=token(client,'a@a.com');client.post('/api/artistas',headers=h,json={'nome':'Artista X','tipo':'solo'})
 assert client.patch('/api/artistas/1/arquivar',headers=h).status_code==200
 assert client.get('/api/artistas').json['total']==0


def test_exclusao_bloqueada_por_dependencia(client):
 h=token(client,'a@a.com')
 client.post('/api/artistas',headers=h,json={'nome':'Artista X','tipo':'solo'})
 client.post('/api/albuns',headers=h,json={'titulo':'Álbum X','artista_id':1})
 resposta=client.delete('/api/artistas/1',headers=h)
 assert resposta.status_code==409
