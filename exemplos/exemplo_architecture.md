# Arquitetura do sistema

Diagramas PlantText/PlantUML da arquitetura implementada: [visão geral](./architecture.puml) e [fluxo isolado de login](./login-subsystem.puml). Abra cada arquivo separadamente no PlantText.

## Diretrizes de código:
1) O código deve ser legível
- isso leva a um melhor entendimento/compreensão
- deve ser um código legível
2) frameworks usados atualmente no mercado; por exemplo, Vue é mais fácil do que React; mas React é bem mais usado no mercado do que Vue no ano de 2025;
 
## Frontend
- tecnologia: React com Next
  - o servidor Next permite o uso de recursos modernos:
    - hidratação de páginas (atualização com base em atualização de dados)
    - carregamento do front-end no cliente de uma só vez
    - utilizar tailwind na construção dos estilos

1) Backend
- 3 camadas de código
  - models: classes usando ORM (object relational mapping)
  - services
  - routes
- tecnologia: python com flask
  - usar desde o começo: sqlalchemy, JWT, migration
  - considerar uso de bibliotecas que facilitam a integração: flask-login, flask-smorest

Observação: O sistema deve permitir a exportação de dados (reservas) conforme o ano, para manter apenas dados do ano corrente (mover dados histórios para outro banco)
