# Descrição do minimundo

O **MusiCat** (nome sugerido) é um sistema web de divulgação musical. Pessoas interessadas em música publicam informações sobre **artistas, álbuns, músicas, letras, partituras, instrumentos e gêneros**, buscam esse conteúdo e o avaliam e comentam.

Existem dois papéis: **usuário comum** e **administrador (admin)**. Qualquer pessoa, mesmo sem login, pode consultar e buscar o conteúdo publicado. Para publicar, comentar ou avaliar, é preciso estar autenticado. O cadastro é livre, com nome, email e senha.

Tudo o que um usuário publica pertence a ele. O autor pode **editar, arquivar ou excluir** a própria publicação. Outros usuários não podem alterar nem excluir publicações alheias. Os comentários seguem a mesma lógica: só quem escreveu o comentário pode editá-lo ou excluí-lo. O autor da publicação comentada **não** pode excluir comentários de outras pessoas feitos nela. O admin tem permissão total: edita, arquiva e exclui qualquer publicação ou comentário, e pode promover outros usuários a admin.

As publicações se relacionam entre si. Uma música pertence a um gênero, pode fazer parte de um álbum (ou ser um single) e pode ter vários artistas. Uma música pode ter letras (por idioma) e partituras, e cada partitura é escrita para um instrumento. Artistas, álbuns, músicas e partituras podem receber comentários e avaliações com notas de 1 a 5 estrelas.

# Principais recursos

1) Cadastro e login com email e senha (autenticação por JWT)
2) Dois papéis (usuário e admin), com promoção de usuário a admin feita por um admin
3) Publicação de artistas, álbuns, músicas, letras, partituras, instrumentos e gêneros
4) Edição, arquivamento (e desarquivamento) e exclusão pelo autor ou por um admin
5) Busca com filtros (texto, gênero, artista, instrumento, ano, nota mínima) e ordenação por nota média
6) Comentários e avaliações (1 a 5) em artistas, álbuns, músicas e partituras
7) Página "Minhas publicações" (inclui os itens arquivados) e painel de administração de usuários
8) Dados de exemplo coerentes carregados por um comando de seed

# Descrição das entidades

## Conceito de "publicação"

Instrumento, Gênero, Artista, Álbum, Música, Letra, Partitura e Comentário são **publicações**. Toda publicação possui:

- um identificador único;
- o autor (usuário que a publicou);
- um status: `ativo` ou `arquivado`;
- a data de criação e a data da última atualização.

RN001: só o autor ou um admin pode editar, arquivar, desarquivar ou excluir uma publicação.

RN002: uma publicação arquivada não aparece nas listagens e buscas públicas. Ela continua visível para o autor (em "Minhas publicações") e para os admins, e pode ser desarquivada.

RN003: uma publicação arquivada não pode receber novos comentários nem novas avaliações. Os já existentes são mantidos.

RN004: a exclusão é definitiva (exclusão física no banco).

RN005: uma publicação não pode ser excluída enquanto outra publicação depender dela (HTTP 409). Quem tenta excluir deve arquivar o item ou excluir antes as dependências. As dependências são:
- artista: álbuns e músicas vinculados;
- álbum: músicas vinculadas;
- gênero: músicas vinculadas;
- instrumento: partituras vinculadas;
- música: letras e partituras vinculadas.

Esta regra vale também para admins.

RN006: ao excluir um artista, álbum, música ou partitura, seus comentários e avaliações são excluídos junto (em cascata).

RN007: a edição de uma publicação atualiza o campo `atualizado_em`.

## Um usuário possui:

- um identificador único
- um nome
- um email
- uma senha (armazenada apenas como hash)
- um papel: `usuario` ou `admin`
- a data de cadastro
- RELACIONAMENTO: as publicações que ele criou
- RELACIONAMENTO: as avaliações que ele fez

RN008: o email é único no sistema, sem diferenciar maiúsculas de minúsculas.

RN009: todo usuário se cadastra com o papel `usuario`.

RN010: somente um admin pode promover outro usuário a admin. A promoção não tem reversão nesta versão do sistema.

RN011: deve existir ao menos um admin. O primeiro admin é criado pelo seed.

RN012: os dados do usuário (email, hash da senha) nunca são exibidos junto com as publicações. Uma publicação exibe apenas o `id` e o `nome` do autor.

## Um gênero possui:

- nome (único, sem diferenciar maiúsculas de minúsculas); exemplos: MPB, Rock Nacional, Bossa Nova, Samba, Música Erudita
- descrição (opcional)
- as características de uma publicação

## Um instrumento possui:

- nome (único); exemplos: Violão, Piano, Violino, Flauta Transversal
- família: `cordas`, `sopro`, `percussao`, `teclas` ou `eletronico`
- descrição (opcional)
- as características de uma publicação

## Um artista possui:

- nome
- tipo: `solo`, `banda` ou `grupo`
- país de origem (opcional)
- ano de início de carreira (opcional)
- biografia (texto curto)
- URL da foto (opcional)
- as características de uma publicação
- RELACIONAMENTO: os álbuns dele
- RELACIONAMENTO: as músicas das quais participa

RN013: o par (nome, tipo) é único, para evitar artistas duplicados.

## Um álbum possui:

- título
- o artista principal (obrigatório)
- ano de lançamento
- URL da capa (opcional)
- descrição (opcional)
- as características de uma publicação
- RELACIONAMENTO: as músicas do álbum

RN014: o par (artista, título) é único.

## Uma música possui:

- título
- o gênero (obrigatório)
- o álbum (opcional; sem álbum, é um single)
- duração em segundos (opcional)
- ano de lançamento (opcional)
- URL de áudio ou vídeo externo (opcional; o sistema não armazena arquivos de áudio)
- RELACIONAMENTO: a lista de artistas, com no mínimo um, marcando qual é o principal
- as características de uma publicação

RN015: toda música tem ao menos um artista e exatamente um deles é o principal.

RN016: se a música pertence a um álbum e o ano de lançamento não for informado, ela herda o ano do álbum.

## Uma letra possui:

- a música à qual pertence (obrigatória)
- idioma (código curto, ex.: `pt`, `en`, `es`)
- texto da letra
- as características de uma publicação

RN017: uma música tem no máximo uma letra por idioma.

RN018: o sistema deve alertar, no formulário, que só devem ser publicadas letras de domínio público ou de autoria própria, por causa dos direitos autorais.

## Uma partitura possui:

- título
- a música à qual se refere (obrigatória)
- o instrumento para o qual foi escrita (obrigatório)
- dificuldade: `iniciante`, `intermediario` ou `avancado`
- URL do arquivo (PDF ou imagem hospedado externamente; não há upload de arquivo nesta versão)
- descrição (opcional)
- as características de uma publicação

## Um comentário possui:

- texto (1 a 1000 caracteres)
- o alvo comentado: exatamente um entre artista, álbum, música ou partitura
- a data de criação e a data da última edição
- as características de uma publicação (o autor é quem comentou)

RN019: o comentário só pode ser editado, arquivado ou excluído pelo seu autor ou por um admin.

RN020: o dono da publicação comentada **não** pode excluir, editar nem arquivar comentários de outros usuários.

RN021: o banco deve garantir (CHECK) que exatamente uma das chaves do alvo (`artista_id`, `album_id`, `musica_id`, `partitura_id`) esteja preenchida.

## Uma avaliação possui:

- o usuário que avaliou
- o alvo avaliado: exatamente um entre artista, álbum, música ou partitura
- nota inteira de 1 a 5
- a data de criação e a data da última alteração

RN022: cada usuário avalia cada alvo no máximo uma vez (restrição UNIQUE). Reavaliar altera a nota existente.

RN023: o usuário não pode avaliar uma publicação da qual é autor.

RN024: a avaliação só pode ser alterada ou removida por quem a fez. Um admin também pode removê-la.

RN025: a nota média e a quantidade de avaliações são calculadas pelo sistema a partir das avaliações (não são editadas manualmente) e exibidas junto ao artista, álbum, música e partitura.

RN026: o banco deve garantir (CHECK) que a nota esteja entre 1 e 5 e que exatamente uma chave de alvo esteja preenchida.

## Busca

RN027: a busca é pública e considera apenas publicações com status `ativo`.

RN028: a busca textual ignora maiúsculas e acentos sempre que possível e procura em nome ou título, e também no nome do artista para álbuns e músicas.

RN029: os filtros disponíveis são gênero, artista, instrumento (para partituras), ano e nota média mínima. Os resultados são paginados e podem ser ordenados por nome, data de criação ou nota média.

## Permissões (resumo)

| Ação | Visitante | Usuário comum | Admin |
|---|---|---|---|
| Consultar e buscar conteúdo ativo | sim | sim | sim |
| Publicar, comentar e avaliar | não | sim | sim |
| Editar, arquivar e excluir a própria publicação | não | sim | sim |
| Editar, arquivar e excluir publicação de outro usuário | não | não | sim |
| Excluir comentário de outro usuário | não | não | sim |
| Promover usuário a admin | não | não | sim |

# Exemplos de dados

O seed deve criar dados coerentes e realistas, em português do Brasil. Sugestão de volume:

- 1 admin e 5 usuários comuns (por exemplo: `admin@musicat.dev`, `ana@musicat.dev`)
- 8 gêneros (MPB, Bossa Nova, Samba, Rock Nacional, Tropicália, Choro, Música Erudita, Jazz)
- 12 instrumentos (Violão, Piano, Violino, Violoncelo, Flauta Transversal, Cavaquinho, Pandeiro, Bateria, Baixo Elétrico, Guitarra Elétrica, Saxofone, Acordeão)
- 12 artistas, incluindo brasileiros (Tom Jobim, Elis Regina, Chico Buarque, Caetano Veloso, Gilberto Gil, Legião Urbana, Milton Nascimento) e compositores clássicos de domínio público (Bach, Beethoven, Pachelbel, Satie)
- 8 álbuns, 25 músicas, 10 letras, 8 partituras, cerca de 20 comentários e 40 avaliações
- ao menos uma publicação arquivada, para demonstrar o recurso
- letras apenas de domínio público (cantigas populares como "Ciranda, Cirandinha" e "Atirei o Pau no Gato") ou textos fictícios criados para o exemplo
- partituras de obras de domínio público (por exemplo, "Für Elise", "Canon em Ré" e "Gymnopédie nº 1") com URLs de exemplo
