# Arquitetura do sistema

Sistema web de divulgação musical (veja `miniworld.md`). Dois projetos no mesmo repositório (monorepo): `backend/` (API REST em Flask) e `frontend/` (Next.js). Os dois serão hospedados na Vercel, e o banco PostgreSQL será hospedado em um serviço gerenciado (por exemplo, Neon ou Supabase).

## Diretrizes de código

1) O código deve ser legível
- nomes claros e funções curtas, com uma única responsabilidade
- comentários curtos apenas onde a regra de negócio não é óbvia
- nomes de classes, tabelas, rotas e campos em português (ex.: `Musica`, `/musicas`), para refletir o minimundo; termos técnicos (service, token) podem ficar em inglês
2) Frameworks usados atualmente no mercado: React com Next, Flask, SQLAlchemy, Tailwind
3) Não implementar nada além do que o minimundo descreve

## Visão geral

```plantuml
@startuml
actor Visitante
actor "Usuário / Admin" as U
node "Vercel" {
  [Frontend Next.js\n(Server Components + Route Handlers)] as FE
  [Backend Flask\n(Serverless Function)] as BE
}
database "PostgreSQL\n(Neon / Supabase)" as DB

Visitante --> FE : HTTPS
U --> FE : HTTPS
FE --> BE : HTTP/JSON\n(JWT no header Authorization)
BE --> DB : SQLAlchemy
@enduml
```

O navegador nunca chama o Flask diretamente. Todas as chamadas à API partem do servidor Next (Server Components, Server Actions e Route Handlers). O JWT é guardado em um **cookie httpOnly** definido pelo Next, e o servidor Next o repassa ao Flask no header `Authorization: Bearer`.

## Frontend

- tecnologia: React com Next.js (App Router) e TypeScript
  - Server Components para páginas públicas (listagem, detalhe e busca), com renderização no servidor
  - Client Components apenas onde há interação (formulários, estrelas de avaliação, comentários)
  - Server Actions ou Route Handlers para login, cadastro e mutações; eles leem o cookie e chamam o Flask
  - Tailwind CSS para todos os estilos (sem outras bibliotecas de CSS)
- variáveis de ambiente: `API_URL` (endereço do Flask, usado só no servidor)
- páginas:

| Rota | Descrição | Acesso |
|---|---|---|
| `/` | destaques: músicas e artistas mais bem avaliados, publicações recentes | público |
| `/buscar` | busca com filtros e paginação | público |
| `/artistas`, `/artistas/[id]` | lista e detalhe (álbuns, músicas, nota, comentários) | público |
| `/albuns`, `/albuns/[id]` | lista e detalhe | público |
| `/musicas`, `/musicas/[id]` | detalhe com artistas, letras, partituras, nota e comentários | público |
| `/partituras`, `/partituras/[id]` | lista e detalhe | público |
| `/generos`, `/instrumentos` | listas | público |
| `/login`, `/cadastro` | autenticação | público |
| `/publicar/[tipo]` | formulário de criação (`tipo` entre artista, album, musica, letra, partitura, instrumento e genero) | logado |
| `/editar/[tipo]/[id]` | formulário de edição | autor ou admin |
| `/minhas-publicacoes` | publicações do usuário, inclusive arquivadas, com ações | logado |
| `/admin/usuarios` | lista de usuários e botão "promover a admin" | admin |

- componentes principais: `Navbar`, `CartaoPublicacao`, `Estrelas` (exibe e envia a nota), `ListaComentarios`, `FormularioComentario`, `FiltrosBusca`, `Paginacao`, `BotoesAcao` (editar, arquivar, excluir)
- a API devolve em cada item os campos `pode_editar` e `pode_excluir`, calculados para o usuário atual. A interface usa esses campos para mostrar ou esconder botões, mas **a regra é sempre validada no backend**
- mostrar mensagens de erro vindas da API (409, 403, 422) de forma amigável

## Backend

- tecnologia: Python com Flask
- 3 camadas de código:
  - **models**: classes SQLAlchemy (ORM), com constraints e CHECKs do banco
  - **services**: regras de negócio, permissões e transações (sem código de HTTP)
  - **routes**: blueprints do flask-smorest, que validam entrada e saída com schemas Marshmallow e chamam os services (sem regra de negócio)
- bibliotecas: Flask, Flask-SQLAlchemy, Flask-Migrate (Alembic), flask-smorest (OpenAPI/Swagger em `/api/docs`), marshmallow, flask-jwt-extended (JWT), Flask-CORS, psycopg (driver PostgreSQL), python-dotenv, pytest
- senha: `werkzeug.security.generate_password_hash` e `check_password_hash`
- JWT: expira em 2 horas; sem refresh token nesta versão
- uso desde o começo: SQLAlchemy, JWT e migrations
- banco: **PostgreSQL**. Em desenvolvimento, usar Docker Compose com Postgres local; em produção, usar `DATABASE_URL` do serviço gerenciado

### Estrutura de pastas

```
musicat/
├── README.md
├── .gitignore
├── docker-compose.yml          # Postgres local
├── backend/
│   ├── api/index.py            # ponto de entrada da Vercel (expõe `app`)
│   ├── vercel.json
│   ├── requirements.txt
│   ├── .env.example
│   ├── migrations/             # gerado pelo Flask-Migrate
│   ├── seed/dados.py           # dados de exemplo
│   ├── tests/
│   └── app/
│       ├── __init__.py         # create_app()
│       ├── config.py
│       ├── extensions.py       # db, migrate, jwt, api (smorest)
│       ├── cli.py              # comando `flask seed`
│       ├── models/             # usuario.py, genero.py, instrumento.py, artista.py,
│       │                       # album.py, musica.py, letra.py, partitura.py,
│       │                       # comentario.py, avaliacao.py, base.py
│       ├── services/           # auth_service.py, permissoes.py, publicacao_service.py,
│       │                       # artista_service.py, album_service.py, musica_service.py,
│       │                       # comentario_service.py, avaliacao_service.py,
│       │                       # busca_service.py, usuario_service.py ...
│       ├── routes/             # auth.py, artistas.py, albuns.py, musicas.py, letras.py,
│       │                       # partituras.py, generos.py, instrumentos.py,
│       │                       # comentarios.py, avaliacoes.py, busca.py, usuarios.py
│       └── schemas/            # schemas Marshmallow usados pelas routes
└── frontend/
    ├── package.json
    ├── tailwind.config.ts
    ├── .env.example
    └── src/
        ├── app/                # páginas (App Router)
        ├── components/
        └── lib/                # api.ts (cliente do Flask), auth.ts (cookie), tipos.ts
```

### Modelo de dados

```plantuml
@startuml
hide circle
class Usuario { id; nome; email (único); senha_hash; papel; criado_em }
abstract class Publicacao { id; autor_id; status; criado_em; atualizado_em }
class Genero { nome (único); descricao }
class Instrumento { nome (único); familia; descricao }
class Artista { nome; tipo; pais; ano_inicio; biografia; foto_url }
class Album { titulo; artista_id; ano; capa_url; descricao }
class Musica { titulo; genero_id; album_id (opc.); duracao_seg; ano; link_externo }
class MusicaArtista { musica_id; artista_id; principal }
class Letra { musica_id; idioma; texto }
class Partitura { titulo; musica_id; instrumento_id; dificuldade; arquivo_url; descricao }
class Comentario { texto; artista_id|album_id|musica_id|partitura_id; editado_em }
class Avaliacao { usuario_id; artista_id|album_id|musica_id|partitura_id; nota; criado_em; atualizado_em }

Publicacao <|-- Genero
Publicacao <|-- Instrumento
Publicacao <|-- Artista
Publicacao <|-- Album
Publicacao <|-- Musica
Publicacao <|-- Letra
Publicacao <|-- Partitura
Publicacao <|-- Comentario
Usuario "1" -- "*" Publicacao : autor
Usuario "1" -- "*" Avaliacao
Artista "1" -- "*" Album
Album "0..1" -- "*" Musica
Genero "1" -- "*" Musica
Musica "*" -- "*" Artista : via MusicaArtista
Musica "1" -- "*" Letra
Musica "1" -- "*" Partitura
Instrumento "1" -- "*" Partitura
@enduml
```

Observações de implementação:
- `Publicacao` é uma **classe base abstrata** (mixin) com `autor_id`, `status`, `criado_em` e `atualizado_em`. **Não** é uma tabela própria: cada entidade tem sua tabela com essas colunas.
- `status` é um Enum (`ativo`, `arquivado`), com valor padrão `ativo`.
- `papel` é um Enum (`usuario`, `admin`).
- constraints no banco:
  - `UNIQUE`: `usuario.email` (índice em `lower(email)`), `genero.nome`, `instrumento.nome`, `(artista.nome, artista.tipo)`, `(album.artista_id, album.titulo)`, `(letra.musica_id, letra.idioma)`, `(avaliacao.usuario_id, alvo)` e `(musica_id, artista_id)` em `MusicaArtista`
  - `CHECK`: nota entre 1 e 5; exatamente uma chave de alvo preenchida em `comentario` e em `avaliacao`; tamanho do texto do comentário entre 1 e 1000
  - chaves estrangeiras com `ON DELETE RESTRICT` para dependências de publicações (RN005 do minimundo); `ON DELETE CASCADE` de `comentario` e `avaliacao` para o alvo
- a regra "exatamente um artista principal por música" é garantida no service (e, se possível, por índice único parcial em `MusicaArtista(musica_id) WHERE principal`)

### Permissões

Toda a regra de permissão fica em **um único lugar**: `services/permissoes.py`, com funções como:

```python
def pode_modificar(usuario, publicacao) -> bool:
    return usuario.papel == "admin" or publicacao.autor_id == usuario.id
```

- editar, arquivar, desarquivar e excluir usam `pode_modificar` (inclusive para comentários)
- o dono de uma publicação **não** ganha poder sobre os comentários de outras pessoas nela
- promover usuário: apenas admin (decorator `@admin_required` nas routes e checagem no service)
- avaliar: bloqueado se `avaliacao.alvo.autor_id == usuario.id`
- erros: 401 (sem token), 403 (sem permissão), 404 (não encontrado), 409 (conflito ou dependência), 422 (validação)

### Endpoints da API (prefixo `/api`)

| Método e rota | Descrição | Acesso |
|---|---|---|
| `POST /auth/cadastro` | cria usuário com papel `usuario` | público |
| `POST /auth/login` | devolve o JWT | público |
| `GET /auth/eu` | dados do usuário logado | logado |
| `GET /usuarios` | lista usuários | admin |
| `PATCH /usuarios/{id}/promover` | promove a admin | admin |
| `GET /busca?q=&tipo=&genero_id=&artista_id=&instrumento_id=&ano=&nota_min=&ordem=&pagina=` | busca unificada ou por tipo | público |
| `GET /{recurso}` e `GET /{recurso}/{id}` | listar e detalhar | público (autenticação opcional) |
| `POST /{recurso}` | criar | logado |
| `PUT /{recurso}/{id}` | editar | autor ou admin |
| `PATCH /{recurso}/{id}/arquivar` e `/desarquivar` | mudar status | autor ou admin |
| `DELETE /{recurso}/{id}` | excluir | autor ou admin |
| `GET /{alvo}/{id}/comentarios` | comentários do alvo | público |
| `POST /{alvo}/{id}/comentarios` | comentar | logado |
| `PUT /comentarios/{id}`, `PATCH /comentarios/{id}/arquivar`, `DELETE /comentarios/{id}` | gerenciar comentário | autor do comentário ou admin |
| `PUT /{alvo}/{id}/avaliacao` | cria ou altera a nota do usuário (corpo: `{"nota": 1..5}`) | logado |
| `DELETE /{alvo}/{id}/avaliacao` | remove a avaliação do usuário | logado |
| `GET /minhas-publicacoes` | publicações do usuário, inclusive arquivadas | logado |

Onde `{recurso}` é um entre `artistas`, `albuns`, `musicas`, `letras`, `partituras`, `generos` e `instrumentos`, e `{alvo}` é um entre `artistas`, `albuns`, `musicas` e `partituras`.

- listagens: paginadas (`pagina`, `por_pagina`, máximo de 50) e só com itens `ativo`; o autor e o admin podem pedir `?incluir_arquivados=true`
- detalhes de artista, álbum, música e partitura incluem `nota_media` e `total_avaliacoes` (consulta agregada) e, para usuário logado, `minha_nota`
- as respostas nunca incluem email nem hash de senha (o autor aparece apenas como `{id, nome}`)

### Transações e migrations

- cada operação de escrita nos services roda em uma transação; em caso de erro, `rollback`
- criar e alterar o vínculo música-artistas acontece na mesma transação da música
- migrations: `flask db migrate` e `flask db upgrade`, executados manualmente (ou em CI), **nunca na inicialização da função serverless**
- como a Vercel é serverless, configurar o engine do SQLAlchemy com `pool_pre_ping=True` e usar a URL de conexão com pooling do provedor do banco

## Dados de exemplo (seed)

- comando `flask seed` (arquivo `seed/dados.py`), idempotente: roda mais de uma vez sem duplicar dados
- cria os dados descritos na seção "Exemplos de dados" do `miniworld.md`, com todos os relacionamentos consistentes (músicas dentro de álbuns do artista certo, partituras com instrumento coerente, etc.)
- o admin e os usuários de exemplo têm senha de desenvolvimento documentada no README (ex.: `senha123`), e isso deve ser avisado como "somente para testes"
- letras apenas de domínio público ou fictícias; partituras com URLs de exemplo (não inventar links reais)

## Hospedagem (Vercel)

- **dois projetos Vercel** a partir do mesmo repositório, um com Root Directory `backend` e outro com `frontend`
- backend: Flask como Serverless Function (`api/index.py` importa e expõe `app`), com `vercel.json` redirecionando todas as rotas `/(.*)` para `api/index.py`
- variáveis de ambiente do backend: `DATABASE_URL`, `JWT_SECRET_KEY`, `FRONTEND_URL` (usada no CORS)
- variáveis de ambiente do frontend: `API_URL` (URL pública do backend)
- banco: PostgreSQL gerenciado e acessível pela Vercel (Neon ou Supabase), com `DATABASE_URL` configurada no projeto do backend
- como o sistema de arquivos da Vercel não é persistente, **não há upload de arquivos**: capas, fotos e partituras são URLs externas

## Entregáveis

1) código completo em `backend/` e `frontend/`, conforme a estrutura acima
2) `README.md` na raiz explicando:
   - o que é o sistema e as principais funcionalidades
   - como clonar e rodar localmente (subir o Postgres com Docker Compose, criar o `.env`, instalar dependências, `flask db upgrade`, `flask seed`, rodar backend e frontend)
   - usuários de exemplo
   - como fazer o deploy na Vercel (dois projetos e variáveis de ambiente)
3) `.gitignore` com o devido conteúdo (`.env`, `venv/`, `__pycache__/`, `node_modules/`, `.next/`, etc.) e `.env.example` em cada projeto
4) testes com pytest para as regras principais: permissões (autor, outro usuário e admin), comentário não excluível pelo dono da publicação, bloqueio de exclusão com dependências (409), avaliação única por usuário e arquivamento
