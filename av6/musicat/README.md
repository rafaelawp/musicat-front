# MusiCat

Sistema web de divulgação musical para publicação, consulta, avaliação e comentários sobre artistas, álbuns, músicas, letras, partituras, instrumentos e gêneros.

## Requisitos
- Python 3.11+
- Node.js 20+
- Docker e Docker Compose
- PostgreSQL 14+ (ou serviço gerenciado)

## Execução local

1. Clone o repositório e entre na pasta `musicat`.
2. Inicie o banco: `docker compose up -d`.
3. Backend:
   ```bash
   cd backend
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   cp .env.example .env
   flask --app app:create_app db init
   flask --app app:create_app db migrate -m "estrutura inicial"
   flask --app app:create_app db upgrade
   flask --app app:create_app seed
   flask --app app:create_app run --debug
   ```
   Para executar os testes automatizados: `cd backend && pytest`.
   A API ficará em `http://localhost:5000/api`; documentação OpenAPI em `/api/docs`.
4. Em outro terminal, frontend:
   ```bash
   cd frontend
   cp .env.example .env.local
   npm install
   npm run dev
   ```
   Acesse `http://localhost:3000`.

O comando `db init` é executado apenas na primeira configuração. Migrations nunca são executadas automaticamente na inicialização da aplicação.

## Usuários de demonstração
- Admin: `admin@musicat.dev` / `senha123`
- Usuários: `ana@musicat.dev`, `bruno@musicat.dev`, `carla@musicat.dev`, `diego@musicat.dev`, `elisa@musicat.dev` / `senha123`

**Credenciais exclusivamente para testes.** Altere-as antes de qualquer uso público.

## Deploy na Vercel
Crie dois projetos apontando para o mesmo repositório:
- Backend: Root Directory `backend`; configure `DATABASE_URL`, `JWT_SECRET_KEY` e `FRONTEND_URL`.
- Frontend: Root Directory `frontend`; configure `API_URL` com a URL pública do backend.

Use PostgreSQL gerenciado (Neon ou Supabase) e a URL de conexão com pooling. Execute `flask db upgrade` como etapa de deploy/CI, nunca no cold start da função serverless. O seed deve ser executado uma vez, manualmente.

## Observações
Capas, fotos, áudio e partituras são referenciados por URLs externas. Não há upload de arquivos. Letras de demonstração são fictícias ou de domínio público. A API valida permissões no backend; os campos `pode_editar` e `pode_excluir` servem apenas para orientar a interface.
