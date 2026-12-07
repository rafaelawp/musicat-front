from flask import request,jsonify
from flask_smorest import Blueprint
from flask_jwt_extended import create_access_token,jwt_required,verify_jwt_in_request,get_jwt_identity
from sqlalchemy import or_,func
from sqlalchemy.exc import IntegrityError
from marshmallow import ValidationError
from ..schemas import CadastroSchema, LoginSchema, ComentarioSchema, AvaliacaoSchema
from ..extensions import db
from ..models import *
from ..services.permissoes import usuario_atual,pode_modificar
from ..services.serializacao import serializar
from ..services.publicacao_service import excluir_publicacao, alterar_status as alterar_status_publicacao, DependenciaExistente
from ..services.avaliacao_service import salvar_avaliacao, remover_avaliacao as remover_avaliacao_service
from ..services.comentario_service import criar_comentario as criar_comentario_service, editar_comentario, alterar_status as alterar_status_comentario, excluir_comentario
from ..services.auth_service import cadastrar_usuario, autenticar, EmailExistente
from ..services.usuario_service import promover_usuario, UsuarioNaoEncontrado
bp=Blueprint("api",__name__,url_prefix="/api",description="Recursos do catálogo musical")
RECURSOS={"artistas":Artista,"albuns":Album,"musicas":Musica,"letras":Letra,"partituras":Partitura,"generos":Genero,"instrumentos":Instrumento}
ALVOS={"artistas":("artista_id",Artista),"albuns":("album_id",Album),"musicas":("musica_id",Musica),"partituras":("partitura_id",Partitura)}
def atual():
 try: verify_jwt_in_request(optional=True)
 except Exception: pass
 return usuario_atual()
def erro(msg,codigo): return jsonify(erro=msg),codigo
@bp.post('/auth/cadastro')
def cadastro():
 try:d=CadastroSchema().load(request.get_json() or {})
 except ValidationError as e:return jsonify(erro='Dados inválidos.',detalhes=e.messages),422
 nome=d['nome'].strip(); email=d['email'].strip().lower(); senha=d['senha']
 if not nome or '@' not in email or len(senha)<6: return erro('Informe nome, email válido e senha com ao menos 6 caracteres.',422)
 try:u=cadastrar_usuario(nome,email,senha)
 except EmailExistente:return erro('Este email já está cadastrado.',409)
 except IntegrityError:db.session.rollback();return erro('Este email já está cadastrado.',409)
 return jsonify(id=u.id,nome=u.nome),201
@bp.post('/auth/login')
def login():
 try:d=LoginSchema().load(request.get_json() or {})
 except ValidationError:return erro('Informe email e senha válidos.',422)
 u=autenticar(d['email'],d['senha'])
 if not u:return erro('Email ou senha inválidos.',401)
 return jsonify(token=create_access_token(identity=str(u.id)),usuario={"id":u.id,"nome":u.nome,"papel":u.papel})
@bp.get('/auth/eu')
@jwt_required()
def eu():
 u=usuario_atual(); return jsonify(id=u.id,nome=u.nome,email=u.email,papel=u.papel)
@bp.route('/<recurso>',methods=['GET','POST'])
def colecao(recurso):
 if recurso not in RECURSOS:return erro('Recurso não encontrado.',404)
 cls=RECURSOS[recurso]; u=atual()
 if request.method=='GET':
  q=cls.query
  incluir=request.args.get('incluir_arquivados')=='true'
  if not incluir:q=q.filter_by(status='ativo')
  elif not u:return erro('Autenticação necessária.',401)
  elif u.papel!='admin':q=q.filter_by(autor_id=u.id)
  pagina=max(1,request.args.get('pagina',1,type=int)); por=min(50,max(1,request.args.get('por_pagina',20,type=int)))
  total=q.count(); itens=q.order_by(cls.criado_em.desc()).offset((pagina-1)*por).limit(por).all()
  return jsonify(itens=[serializar(x,u) for x in itens],pagina=pagina,por_pagina=por,total=total)
 if not u:return erro('Autenticação necessária.',401)
 d=request.get_json() or {}; campos={c.name for c in cls.__table__.columns}; dados={k:v for k,v in d.items() if k in campos and k not in ('id','autor_id','status','criado_em','atualizado_em')}
 if cls is Musica:
  artistas=d.pop('artistas',[]); dados={k:v for k,v in d.items() if k in campos and k not in ('id','autor_id','status','criado_em','atualizado_em')}
  if dados.get('album_id') and not dados.get('ano'):
   album=db.session.get(Album,dados['album_id']); dados['ano']=album.ano if album else None
 else: artistas=[]
 obj=cls(autor_id=u.id,**dados); db.session.add(obj)
 try: db.session.flush()
 except IntegrityError: db.session.rollback(); return erro('Conflito de dados ou publicação duplicada.',409)
 except Exception: db.session.rollback(); return erro('Dados inválidos ou relacionamento inexistente.',422)
 if cls is Musica:
  if not artistas or sum(1 for a in artistas if a.get('principal'))!=1:db.session.rollback();return erro('A música deve ter ao menos um artista e exatamente um principal.',422)
  for a in artistas: db.session.add(MusicaArtista(musica_id=obj.id,artista_id=a['artista_id'],principal=bool(a.get('principal'))))
 try: db.session.commit()
 except Exception as e: db.session.rollback();return erro('Conflito de dados ou relacionamento inválido.',409)
 return jsonify(serializar(obj,u)),201
@bp.route('/<recurso>/<int:item_id>',methods=['GET','PUT','DELETE'])
def item(recurso,item_id):
 if recurso not in RECURSOS:return erro('Recurso não encontrado.',404)
 cls=RECURSOS[recurso]; obj=db.session.get(cls,item_id); u=atual()
 if not obj or (obj.status=='arquivado' and (not u or (u.papel!='admin' and obj.autor_id!=u.id))):return erro('Publicação não encontrada.',404)
 if request.method=='GET':return jsonify(serializar(obj,u))
 if not u:return erro('Autenticação necessária.',401)
 if not pode_modificar(u,obj):return erro('Você não tem permissão para modificar esta publicação.',403)
 if request.method=='PUT':
  d=request.get_json() or {}; campos={c.name for c in cls.__table__.columns}
  artistas_novos=d.pop('artistas',None) if cls is Musica else None
  if cls is Musica and artistas_novos is not None:
   if not artistas_novos or sum(1 for a in artistas_novos if a.get('principal'))!=1:
    return erro('A música deve ter ao menos um artista e exatamente um principal.',422)
  for k,v in d.items():
   if k in campos and k not in ('id','autor_id','status','criado_em','atualizado_em'):setattr(obj,k,v)
  if cls is Musica and obj.album_id and not obj.ano:
   album=db.session.get(Album,obj.album_id);obj.ano=album.ano if album else None
  if cls is Musica and artistas_novos is not None:
   obj.artistas.clear()
   for artista in artistas_novos:obj.artistas.append(MusicaArtista(artista_id=artista['artista_id'],principal=bool(artista.get('principal'))))
  try:db.session.commit()
  except Exception:db.session.rollback();return erro('Conflito ou dados inválidos.',409)
  return jsonify(serializar(obj,u))
 try:
  excluir_publicacao(obj)
 except DependenciaExistente as e:
  return erro(str(e) + ' Arquive ou exclua as dependências primeiro.',409)
 except Exception:
  db.session.rollback();return erro('Não foi possível excluir por causa de dependências.',409)
 return '',204
@bp.patch('/<recurso>/<int:item_id>/<acao>')
@jwt_required()
def status_publicacao(recurso,item_id,acao):
 if recurso not in RECURSOS or acao not in ('arquivar','desarquivar'):return erro('Rota inválida.',404)
 obj=db.session.get(RECURSOS[recurso],item_id);u=usuario_atual()
 if not obj:return erro('Publicação não encontrada.',404)
 if not pode_modificar(u,obj):return erro('Sem permissão.',403)
 alterar_status_publicacao(obj, 'arquivado' if acao=='arquivar' else 'ativo');return jsonify(serializar(obj,u))
@bp.get('/<alvo>/<int:item_id>/comentarios')
def comentarios(alvo,item_id):
 if alvo not in ALVOS:return erro('Alvo inválido.',404)
 campo,cls=ALVOS[alvo];u=atual();alvo_obj=db.session.get(cls,item_id)
 if not alvo_obj or (alvo_obj.status=='arquivado' and not pode_modificar(u,alvo_obj)):return erro('Publicação não encontrada.',404)
 itens=Comentario.query.filter_by(**{campo:item_id},status='ativo').order_by(Comentario.criado_em.desc()).all();return jsonify([serializar(x,u) for x in itens])
@bp.post('/<alvo>/<int:item_id>/comentarios')
@jwt_required()
def criar_comentario(alvo,item_id):
 if alvo not in ALVOS:return erro('Alvo inválido.',404)
 campo,cls=ALVOS[alvo]; alvo_obj=db.session.get(cls,item_id);u=usuario_atual();d=request.get_json() or {}
 try:texto=ComentarioSchema().load(d)['texto'].strip()
 except ValidationError:return erro('O comentário deve ter entre 1 e 1000 caracteres.',422)
 if not alvo_obj or alvo_obj.status!='ativo':return erro('Alvo indisponível.',404)
 if not 1<=len(texto)<=1000:return erro('O comentário deve ter entre 1 e 1000 caracteres.',422)
 obj=criar_comentario_service(u, campo, item_id, texto);return jsonify(serializar(obj,u)),201
@bp.patch('/comentarios/<int:comentario_id>/<acao>')
@jwt_required()
def status_comentario(comentario_id, acao):
    if acao not in ('arquivar', 'desarquivar'):
        return erro('Ação inválida.', 404)
    obj = db.session.get(Comentario, comentario_id)
    u = usuario_atual()
    if not obj:
        return erro('Comentário não encontrado.', 404)
    if not pode_modificar(u, obj):
        return erro('Somente o autor do comentário ou um admin pode alterar seu status.', 403)
    alterar_status_comentario(obj, 'arquivado' if acao == 'arquivar' else 'ativo')
    return jsonify(serializar(obj, u))

@bp.route('/comentarios/<int:comentario_id>',methods=['GET','PUT','DELETE'])
@jwt_required()
def gerenciar_comentario(comentario_id):
 obj=db.session.get(Comentario,comentario_id);u=usuario_atual()
 if not obj:return erro('Comentário não encontrado.',404)
 if request.method=='GET':
  if obj.status=='arquivado' and not pode_modificar(u,obj):return erro('Comentário não encontrado.',404)
  return jsonify(serializar(obj,u))
 if not pode_modificar(u,obj):return erro('Somente o autor do comentário ou um admin pode alterá-lo.',403)
 if request.method=='DELETE':excluir_comentario(obj);return '',204
 try:texto=ComentarioSchema().load(request.get_json() or {})['texto'].strip()
 except ValidationError:return erro('O comentário deve ter entre 1 e 1000 caracteres.',422)
 editar_comentario(obj, texto);return jsonify(serializar(obj,u))
@bp.put('/<alvo>/<int:item_id>/avaliacao')
@jwt_required()
def avaliar(alvo,item_id):
 if alvo not in ALVOS:return erro('Alvo inválido.',404)
 campo,cls=ALVOS[alvo];obj=db.session.get(cls,item_id);u=usuario_atual()
 try:nota=AvaliacaoSchema().load(request.get_json() or {})['nota']
 except ValidationError:return erro('A nota deve ser um inteiro entre 1 e 5.',422)
 if not obj or obj.status!='ativo':return erro('Publicação indisponível.',404)
 if obj.autor_id==u.id:return erro('Você não pode avaliar sua própria publicação.',403)
 try:av=salvar_avaliacao(u, campo, item_id, nota)
 except IntegrityError:db.session.rollback();return erro('Esta avaliação já existe.',409)
 return jsonify(id=av.id,nota=av.nota)
@bp.delete('/<alvo>/<int:item_id>/avaliacao')
@jwt_required()
def remover_avaliacao(alvo,item_id):
 if alvo not in ALVOS:return erro('Alvo inválido.',404)
 campo,_=ALVOS[alvo];u=usuario_atual();dono=u.id
 if u.papel=='admin' and request.args.get('usuario_id',type=int):dono=request.args.get('usuario_id',type=int)
 remover_avaliacao_service(dono, campo, item_id)
 return '',204
@bp.get('/busca')
def busca():
 u=atual();tipo=request.args.get('tipo');classes={tipo:RECURSOS[tipo]} if tipo in RECURSOS else RECURSOS
 resultados=[];qtexto=request.args.get('q','').strip().casefold();genero=request.args.get('genero_id',type=int);artista=request.args.get('artista_id',type=int);instrumento=request.args.get('instrumento_id',type=int);ano=request.args.get('ano',type=int)
 for nome,cls in classes.items():
  q=cls.query.filter_by(status='ativo')
  campo='nome' if hasattr(cls,'nome') else 'titulo' if hasattr(cls,'titulo') else None
  if qtexto and cls is Album:
   q=q.join(Artista, Album.artista_id==Artista.id).filter(or_(func.lower(Album.titulo).ilike('%'+qtexto+'%'),func.lower(Artista.nome).ilike('%'+qtexto+'%')))
  elif qtexto and cls is Musica:
   q=q.join(MusicaArtista, Musica.id==MusicaArtista.musica_id).join(Artista, Artista.id==MusicaArtista.artista_id).filter(or_(func.lower(Musica.titulo).ilike('%'+qtexto+'%'),func.lower(Artista.nome).ilike('%'+qtexto+'%')))
  elif qtexto and campo:q=q.filter(func.lower(getattr(cls,campo)).ilike('%'+qtexto+'%'))
  if cls is Musica and genero:q=q.filter(Musica.genero_id==genero)
  if cls is Partitura and instrumento:q=q.filter(Partitura.instrumento_id==instrumento)
  if cls is Album and artista:q=q.filter(Album.artista_id==artista)
  if cls is Musica and artista:q=q.filter(Musica.id.in_(db.session.query(MusicaArtista.musica_id).filter_by(artista_id=artista)))
  if ano and hasattr(cls,'ano'):q=q.filter(getattr(cls,'ano')==ano)
  resultados += [{"tipo":nome,**serializar(x,u)} for x in q.limit(100).all()]
 nota_min=request.args.get('nota_min',type=float)
 if nota_min is not None:resultados=[x for x in resultados if (x.get('nota_media') or 0)>=nota_min]
 ordem=request.args.get('ordem','data');resultados.sort(key=lambda x: (x.get('nota_media') or 0) if ordem=='nota' else str(x.get('nome') or x.get('titulo') or '') if ordem=='nome' else str(x.get('criado_em') or ''),reverse=ordem!='nome')
 pagina=max(1,request.args.get('pagina',1,type=int));por=min(50,max(1,request.args.get('por_pagina',20,type=int)));total=len(resultados)
 return jsonify(itens=resultados[(pagina-1)*por:pagina*por],pagina=pagina,por_pagina=por,total=total)
@bp.get('/minhas-publicacoes')
@jwt_required()
def minhas():
 u=usuario_atual();saida=[]
 for nome,cls in RECURSOS.items():
  saida += [{"tipo":nome,**serializar(x,u)} for x in cls.query.filter_by(autor_id=u.id).all()]
 saida += [{"tipo":"comentarios",**serializar(x,u)} for x in Comentario.query.filter_by(autor_id=u.id).all()]
 return jsonify(sorted(saida,key=lambda x:str(x.get('criado_em')),reverse=True))
@bp.get('/usuarios')
@jwt_required()
def usuarios():
 if usuario_atual().papel!='admin':return erro('Apenas administradores.',403)
 return jsonify([{"id":u.id,"nome":u.nome,"papel":u.papel,"criado_em":u.criado_em} for u in Usuario.query.order_by(Usuario.nome).all()])
@bp.patch('/usuarios/<int:user_id>/promover')
@jwt_required()
def promover(user_id):
 if usuario_atual().papel!='admin':return erro('Apenas administradores.',403)
 try:u=promover_usuario(user_id)
 except UsuarioNaoEncontrado:return erro('Usuário não encontrado.',404)
 return jsonify(id=u.id,nome=u.nome,papel=u.papel)
