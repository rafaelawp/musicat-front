from werkzeug.security import generate_password_hash
from .extensions import db
from .models import *

def carregar_seed():
 if Usuario.query.filter_by(email='admin@musicat.dev').first():return
 usuarios=[Usuario(nome='Administrador',email='admin@musicat.dev',senha_hash=generate_password_hash('senha123'),papel='admin')]
 for nome in ['Ana','Bruno','Carla','Diego','Elisa']:
  usuarios.append(Usuario(nome=nome,email=nome.lower()+'@musicat.dev',senha_hash=generate_password_hash('senha123'),papel='usuario'))
 db.session.add_all(usuarios);db.session.flush();admin=usuarios[0]
 generos=['MPB','Bossa Nova','Samba','Rock Nacional','Tropicália','Choro','Música Erudita','Jazz']
 gs=[Genero(nome=n,autor_id=admin.id) for n in generos];db.session.add_all(gs)
 instrumentos=[('Violão','cordas'),('Piano','teclas'),('Violino','cordas'),('Violoncelo','cordas'),('Flauta Transversal','sopro'),('Cavaquinho','cordas'),('Pandeiro','percussao'),('Bateria','percussao'),('Baixo Elétrico','eletronico'),('Guitarra Elétrica','eletronico'),('Saxofone','sopro'),('Acordeão','teclas')]
 ins=[Instrumento(nome=n,familia=f,autor_id=admin.id) for n,f in instrumentos];db.session.add_all(ins);db.session.flush()
 nomes=['Tom Jobim','Elis Regina','Chico Buarque','Caetano Veloso','Gilberto Gil','Legião Urbana','Milton Nascimento','Johann Sebastian Bach','Ludwig van Beethoven','Johann Pachelbel','Erik Satie','Pixinguinha']
 artistas=[Artista(nome=n,tipo='banda' if n=='Legião Urbana' else 'solo',pais='Brasil' if i<7 or i==11 else 'Alemanha',biografia='Biografia de demonstração.',autor_id=admin.id) for i,n in enumerate(nomes)];db.session.add_all(artistas);db.session.flush()
 albuns=[]
 for i in range(8):albuns.append(Album(titulo=['Wave','Elis & Tom','Construção','Transa','Refazenda','Dois','Clube da Esquina','Obras para Piano'][i],artista_id=artistas[i].id,ano=1970+i,autor_id=admin.id))
 db.session.add_all(albuns);db.session.flush()
 musicas=[];artistas_principais=[]
 for i in range(25):
  album=albuns[i%8] if i<16 else None
  artista_principal=artistas[i%len(artistas)] if album is None else artistas[i%8]
  m=Musica(titulo=['Canção de Exemplo '+str(i+1),'Ciranda Instrumental '+str(i+1)][i%2],genero_id=gs[i%len(gs)].id,album_id=album.id if album else None,ano=1970+i,autor_id=usuarios[(i%5)+1].id)
  musicas.append(m);artistas_principais.append(artista_principal)
 db.session.add_all(musicas);db.session.flush()
 for i,m in enumerate(musicas):db.session.add(MusicaArtista(musica_id=m.id,artista_id=artistas_principais[i].id,principal=True))
 for i in range(10):db.session.add(Letra(musica_id=musicas[i].id,idioma='pt',texto='Texto fictício de demonstração, criado especialmente para o MusiCat.',autor_id=admin.id))
 for i in range(8):db.session.add(Partitura(titulo=['Für Elise','Canon em Ré','Gymnopédie nº 1'][i%3],musica_id=musicas[i].id,instrumento_id=ins[i%len(ins)].id,dificuldade=['iniciante','intermediario','avancado'][i%3],arquivo_url='https://example.com/partitura.pdf',autor_id=admin.id))
 db.session.flush()
 for i in range(20):db.session.add(Comentario(autor_id=usuarios[(i%5)+1].id,texto='Comentário de demonstração sobre esta publicação.',musica_id=musicas[i].id))
 total=0
 for musica in musicas:
  for usuario in usuarios[1:]:
   if usuario.id == musica.autor_id:
    continue
   db.session.add(Avaliacao(usuario_id=usuario.id,musica_id=musica.id,nota=(total%5)+1))
   total += 1
   if total == 40:
    break
  if total == 40:
   break
 gs[0].status='arquivado';db.session.commit()
