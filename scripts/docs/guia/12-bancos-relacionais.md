# Bancos de dados relacionais e SQL
> Modelo relacional, normalização, SQL completo, índices, transações, isolamento, desempenho e os principais SGBDs: PostgreSQL, MySQL, SQL Server, Oracle e SQLite.

## Modelo relacional

O modelo relacional foi proposto por Edgar F. Codd, da IBM, em 1970. Os dados ficam em relações (tabelas), formadas por tuplas (linhas) e atributos (colunas), cada atributo com um domínio (tipo de dado). Um SGBD relacional (Sistema Gerenciador de Banco de Dados, em inglês RDBMS) armazena as tabelas, garante integridade, controla transações e concorrência e responde a consultas em SQL.

### Chaves

- **Chave primária (primary key, PK):** coluna ou conjunto de colunas que identifica cada linha de forma única e não aceita nulos.
- **Chave candidata:** qualquer conjunto mínimo de colunas que poderia ser chave primária.
- **Chave natural:** chave com significado no negócio (CPF, ISBN, e-mail).
- **Chave substituta (surrogate key):** identificador artificial sem significado (inteiro autoincremento, UUID). É a escolha mais comum, porque chaves naturais podem mudar.
- **Chave estrangeira (foreign key, FK):** coluna que referencia a chave primária de outra tabela e garante a integridade referencial.
- **Chave composta:** chave formada por mais de uma coluna, comum em tabelas associativas.
- **Chave única (unique):** restrição que impede valores repetidos, mas, ao contrário da PK, pode aceitar nulos conforme o banco.

### Integridade e restrições

Integridade de entidade (toda tabela tem PK não nula), integridade referencial (FK sempre aponta para um registro existente) e integridade de domínio (valores respeitam tipo e regras). Restrições (constraints): `PRIMARY KEY`, `FOREIGN KEY`, `UNIQUE`, `NOT NULL`, `CHECK` (condição, como `preco >= 0`) e `DEFAULT`. Ações referenciais definem o que acontece com as linhas filhas quando a linha pai é apagada ou alterada: `CASCADE` (propaga), `SET NULL`, `SET DEFAULT`, `RESTRICT` e `NO ACTION` (impedem).

### Cardinalidade dos relacionamentos

- **Um para um (1:1):** usuário e perfil; implementado com FK única.
- **Um para muitos (1:N):** cliente e pedidos; a FK fica na tabela do lado "muitos".
- **Muitos para muitos (N:N):** alunos e turmas; implementado com uma tabela associativa (matrícula) com duas FKs.

### Modelagem conceitual, lógica e física

A modelagem de dados passa por três níveis: o modelo conceitual (entidades e relacionamentos do negócio, normalmente no Diagrama Entidade-Relacionamento, o DER, de Peter Chen), o modelo lógico (tabelas, colunas, chaves, já no modelo relacional) e o modelo físico (tipos específicos do SGBD, índices, partições, tablespaces).

## Normalização

Normalização é o processo de organizar tabelas para reduzir redundância e evitar anomalias de inserção, atualização e exclusão. Cada forma normal inclui as anteriores.

| Forma normal | Regra |
|---|---|
| 1FN (primeira forma normal) | Valores atômicos: sem colunas multivaloradas nem grupos repetidos; cada linha é única |
| 2FN | Estar na 1FN e todo atributo não chave depender da chave primária inteira (sem dependência parcial de chave composta) |
| 3FN | Estar na 2FN e não haver dependência transitiva (atributo não chave dependendo de outro atributo não chave) |
| FNBC (Boyce-Codd) | Todo determinante é uma chave candidata |
| 4FN | Sem dependências multivaloradas independentes |
| 5FN | Sem dependências de junção que não decorram das chaves |

Exemplo: uma tabela `Pedido(id, cliente_nome, cliente_telefone, produto1, produto2)` viola a 1FN (grupos repetidos de produto) e a 3FN (telefone depende do cliente, não do pedido). Normalizada, vira `Cliente(id, nome, telefone)`, `Pedido(id, cliente_id, data)`, `Produto(id, nome, preco)` e `ItemPedido(pedido_id, produto_id, quantidade, preco_unitario)`. Repare que o preço unitário fica no item, porque o preço do produto pode mudar depois da venda: isso é um fato histórico, não redundância.

### Desnormalização

Desnormalizar é introduzir redundância de propósito para ganhar desempenho de leitura, por exemplo guardar o total do pedido em vez de somar os itens a cada consulta. É comum em data warehouses (modelo estrela com tabela fato e tabelas dimensão, de Ralph Kimball), relatórios e caches. O custo é manter a cópia consistente (triggers, rotinas de atualização ou visões materializadas).

## Linguagem SQL

SQL (Structured Query Language) foi criada na IBM nos anos 1970 (como SEQUEL) e é padronizada pela ANSI e ISO (SQL-92, SQL:1999, SQL:2003, SQL:2011, SQL:2016, SQL:2023). Cada SGBD tem seu dialeto: T-SQL (SQL Server), PL/pgSQL (PostgreSQL), PL/SQL (Oracle), além de diferenças em funções e tipos.

| Subconjunto | Significado | Comandos |
|---|---|---|
| DDL | Data Definition Language | `CREATE`, `ALTER`, `DROP`, `TRUNCATE`, `RENAME` |
| DML | Data Manipulation Language | `INSERT`, `UPDATE`, `DELETE`, `MERGE` |
| DQL | Data Query Language | `SELECT` |
| DCL | Data Control Language | `GRANT`, `REVOKE` |
| TCL | Transaction Control Language | `BEGIN`, `COMMIT`, `ROLLBACK`, `SAVEPOINT` |

### Criando tabelas (DDL)

```sql
CREATE TABLE cliente (
    id          BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nome        VARCHAR(120) NOT NULL,
    email       VARCHAR(254) NOT NULL UNIQUE,
    criado_em   TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE produto (
    id      BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    sku     VARCHAR(40) NOT NULL UNIQUE,
    nome    VARCHAR(200) NOT NULL,
    preco   NUMERIC(12, 2) NOT NULL CHECK (preco >= 0),
    ativo   BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE pedido (
    id          BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    cliente_id  BIGINT NOT NULL REFERENCES cliente (id),
    status      VARCHAR(20) NOT NULL DEFAULT 'criado'
                CHECK (status IN ('criado', 'pago', 'enviado', 'entregue', 'cancelado')),
    criado_em   TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE item_pedido (
    pedido_id       BIGINT NOT NULL REFERENCES pedido (id) ON DELETE CASCADE,
    produto_id      BIGINT NOT NULL REFERENCES produto (id),
    quantidade      INTEGER NOT NULL CHECK (quantidade > 0),
    preco_unitario  NUMERIC(12, 2) NOT NULL,
    PRIMARY KEY (pedido_id, produto_id)
);

CREATE INDEX ix_pedido_cliente_data ON pedido (cliente_id, criado_em DESC);
ALTER TABLE cliente ADD COLUMN telefone VARCHAR(20);
```

### Tipos de dados comuns

| Categoria | PostgreSQL | MySQL | SQL Server |
|---|---|---|---|
| Inteiros | `smallint`, `integer`, `bigint` | `TINYINT`, `INT`, `BIGINT` | `tinyint`, `int`, `bigint` |
| Decimal exato | `numeric(p,s)` | `DECIMAL(p,s)` | `decimal(p,s)`, `money` |
| Ponto flutuante | `real`, `double precision` | `FLOAT`, `DOUBLE` | `real`, `float` |
| Texto | `varchar(n)`, `text` | `VARCHAR(n)`, `TEXT` | `nvarchar(n)`, `nvarchar(max)` |
| Data e hora | `date`, `timestamp`, `timestamptz`, `interval` | `DATE`, `DATETIME`, `TIMESTAMP` | `date`, `datetime2`, `datetimeoffset` |
| Booleano | `boolean` | `BOOLEAN` (apelido de `TINYINT(1)`) | `bit` |
| Identificador único | `uuid` | `BINARY(16)` ou `CHAR(36)` | `uniqueidentifier` |
| JSON | `json`, `jsonb` | `JSON` | `nvarchar` com funções JSON (e tipo `json` nas versões novas) |
| Binário | `bytea` | `BLOB` | `varbinary(max)` |

Guarde datas e horas com fuso horário (`timestamptz` no PostgreSQL, `datetimeoffset` no SQL Server) ou sempre em UTC. Para dinheiro use `numeric`/`decimal`, nunca `float`.

### Inserir, atualizar e excluir (DML)

```sql
INSERT INTO cliente (nome, email) VALUES ('Ana Souza', 'ana@exemplo.com'), ('Bruno Lima', 'bruno@exemplo.com');

UPDATE produto SET preco = preco * 1.10 WHERE ativo AND preco < 100;

DELETE FROM pedido WHERE status = 'cancelado' AND criado_em < now() - INTERVAL '2 years';

INSERT INTO produto (sku, nome, preco) VALUES ('TEC-01', 'Teclado', 150.00)
ON CONFLICT (sku) DO UPDATE SET preco = EXCLUDED.preco, nome = EXCLUDED.nome;
```

O último comando é um upsert: insere ou atualiza se a chave já existir. No PostgreSQL usa-se `ON CONFLICT`; no MySQL, `ON DUPLICATE KEY UPDATE`; no SQL Server e no Oracle, `MERGE` (que o PostgreSQL também suporta desde a versão 15). `TRUNCATE` apaga todas as linhas de uma vez, sem registrar cada linha, e reinicia a identidade; `DELETE` sem `WHERE` apaga linha a linha e dispara triggers. Sempre confira o `WHERE` antes de `UPDATE` e `DELETE`; uma boa prática é rodar o `SELECT` equivalente antes e executar dentro de uma transação.

### Consultas com SELECT

A ordem lógica de execução de uma consulta é diferente da ordem de escrita: `FROM` e `JOIN` → `WHERE` → `GROUP BY` → `HAVING` → `SELECT` → `DISTINCT` → `ORDER BY` → `LIMIT`/`OFFSET`. Por isso um apelido criado no `SELECT` não pode ser usado no `WHERE`, mas pode no `ORDER BY`.

```sql
SELECT c.nome,
       COUNT(DISTINCT p.id)                       AS pedidos,
       SUM(i.quantidade * i.preco_unitario)        AS faturamento,
       ROUND(AVG(i.quantidade * i.preco_unitario), 2) AS ticket_medio_item
FROM cliente c
JOIN pedido p       ON p.cliente_id = c.id
JOIN item_pedido i  ON i.pedido_id = p.id
WHERE p.status IN ('pago', 'enviado', 'entregue')
  AND p.criado_em >= DATE '2026-01-01'
GROUP BY c.id, c.nome
HAVING SUM(i.quantidade * i.preco_unitario) > 1000
ORDER BY faturamento DESC
LIMIT 10;
```

`WHERE` filtra linhas antes do agrupamento; `HAVING` filtra grupos depois do agrupamento. Funções de agregação: `COUNT`, `SUM`, `AVG`, `MIN`, `MAX`, `STRING_AGG` (PostgreSQL e SQL Server) ou `GROUP_CONCAT` (MySQL). `COUNT(*)` conta linhas; `COUNT(coluna)` ignora nulos.

### Tipos de JOIN

| JOIN | Resultado |
|---|---|
| `INNER JOIN` | Somente linhas com correspondência nas duas tabelas |
| `LEFT JOIN` (LEFT OUTER) | Todas as linhas da esquerda e as correspondentes da direita (nulo quando não há) |
| `RIGHT JOIN` | Todas as linhas da direita e as correspondentes da esquerda |
| `FULL OUTER JOIN` | Todas as linhas das duas tabelas, com nulos onde não há correspondência |
| `CROSS JOIN` | Produto cartesiano: cada linha com todas as linhas da outra |
| Self join | Tabela unida a ela mesma (funcionário e gerente na mesma tabela) |
| Semi join / anti join | `EXISTS` e `NOT EXISTS`: linhas que têm ou não têm correspondência |

Para encontrar clientes sem pedidos: `SELECT c.* FROM cliente c LEFT JOIN pedido p ON p.cliente_id = c.id WHERE p.id IS NULL;` ou, de forma mais clara, `WHERE NOT EXISTS (SELECT 1 FROM pedido p WHERE p.cliente_id = c.id)`. Cuidado com `NOT IN` quando a subconsulta pode retornar nulo: o resultado fica vazio.

### Subconsultas, CTEs e operações de conjunto

Subconsultas podem aparecer no `WHERE` (`IN`, `EXISTS`, comparação com valor escalar), no `FROM` (tabela derivada) e no `SELECT` (subconsulta escalar, correlacionada ou não). CTEs (Common Table Expressions), com `WITH`, dão nome a consultas intermediárias e deixam consultas longas legíveis. CTEs recursivas percorrem hierarquias como organogramas e categorias.

```sql
WITH RECURSIVE hierarquia AS (
    SELECT id, nome, gerente_id, 1 AS nivel
    FROM funcionario
    WHERE gerente_id IS NULL
    UNION ALL
    SELECT f.id, f.nome, f.gerente_id, h.nivel + 1
    FROM funcionario f
    JOIN hierarquia h ON f.gerente_id = h.id
)
SELECT * FROM hierarquia ORDER BY nivel, nome;
```

Operações de conjunto: `UNION` (une e remove duplicatas), `UNION ALL` (une mantendo duplicatas, mais rápido), `INTERSECT` (linhas comuns) e `EXCEPT` (`MINUS` no Oracle, linhas da primeira que não estão na segunda).

### Funções de janela (window functions)

Funções de janela calculam valores sobre um conjunto de linhas relacionadas à linha atual sem agrupá-las, com `OVER (PARTITION BY ... ORDER BY ...)`.

```sql
SELECT cliente_id,
       id AS pedido_id,
       total,
       ROW_NUMBER() OVER (PARTITION BY cliente_id ORDER BY criado_em) AS ordem_do_pedido,
       SUM(total)   OVER (PARTITION BY cliente_id ORDER BY criado_em
                          ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS acumulado,
       LAG(total)   OVER (PARTITION BY cliente_id ORDER BY criado_em) AS pedido_anterior,
       RANK()       OVER (ORDER BY total DESC) AS posicao_geral
FROM pedido_resumo;
```

Funções de janela comuns: `ROW_NUMBER` (numeração sem empates), `RANK` (empates com saltos), `DENSE_RANK` (empates sem saltos), `NTILE(n)` (divide em faixas), `LAG` e `LEAD` (linha anterior e seguinte), `FIRST_VALUE`, `LAST_VALUE`, e agregações (`SUM`, `AVG`, `COUNT`) com janela. Um uso clássico é pegar o último registro de cada grupo filtrando `ROW_NUMBER() = 1`.

### Outras construções úteis

- `CASE WHEN ... THEN ... ELSE ... END`: condicional dentro da consulta.
- `COALESCE(a, b, c)`: primeiro valor não nulo.
- `NULLIF(a, b)`: retorna nulo se `a = b` (evita divisão por zero: `x / NULLIF(y, 0)`).
- `CAST(valor AS tipo)` ou `valor::tipo` (PostgreSQL).
- `LIKE 'abc%'`, `ILIKE` (PostgreSQL, sem diferenciar maiúsculas), expressões regulares.
- Funções de data: `EXTRACT`, `DATE_TRUNC` (PostgreSQL), `DATEADD` e `DATEDIFF` (SQL Server).
- Paginação: `LIMIT n OFFSET m` (PostgreSQL, MySQL, SQLite), `OFFSET m ROWS FETCH NEXT n ROWS ONLY` (padrão SQL, SQL Server, Oracle).
- Qualquer comparação com `NULL` usando `=` resulta em desconhecido; use `IS NULL` e `IS NOT NULL`.

### Views, procedures, funções e triggers

- **View:** consulta salva com nome, usada como tabela virtual. Simplifica consultas e restringe colunas visíveis.
- **View materializada:** guarda o resultado fisicamente e precisa ser atualizada (`REFRESH MATERIALIZED VIEW` no PostgreSQL); ótima para relatórios pesados.
- **Stored procedure:** rotina armazenada no banco, executada com `CALL` ou `EXEC`, que pode controlar transações.
- **Função (user-defined function):** retorna um valor ou uma tabela e pode ser usada em consultas.
- **Trigger:** rotina executada automaticamente antes ou depois de `INSERT`, `UPDATE` ou `DELETE`, usada para auditoria, regras e campos calculados. Triggers em excesso escondem lógica e dificultam a manutenção.

### Controle de acesso (DCL)

```sql
CREATE ROLE leitura_relatorios NOLOGIN;
GRANT SELECT ON ALL TABLES IN SCHEMA vendas TO leitura_relatorios;
CREATE ROLE app_api LOGIN PASSWORD 'defina-por-variavel-de-ambiente';
GRANT SELECT, INSERT, UPDATE ON pedido, item_pedido TO app_api;
REVOKE DELETE ON pedido FROM app_api;
```

Aplique o princípio do menor privilégio: a aplicação não deve usar o usuário administrador do banco; crie papéis (roles) com apenas as permissões necessárias e separe usuários de migração, de aplicação e de leitura. Recursos como Row-Level Security (PostgreSQL, SQL Server) restringem linhas por usuário, úteis em sistemas multi-inquilino.

## Índices

Um índice é uma estrutura auxiliar que acelera a busca de linhas, como o índice remissivo de um livro. Sem índice, o banco faz uma varredura completa da tabela (full table scan ou sequential scan). Índices aceleram leituras, mas ocupam espaço e deixam escritas mais lentas, porque cada `INSERT`, `UPDATE` e `DELETE` também atualiza os índices.

| Tipo de índice | Estrutura | Melhor para |
|---|---|---|
| B-tree (B+tree) | Árvore balanceada ordenada | Igualdade, intervalos, ordenação, prefixos; padrão em quase todos os bancos |
| Hash | Tabela hash | Somente igualdade |
| GIN (PostgreSQL) | Índice invertido | Arrays, `jsonb`, busca textual (full-text) |
| GiST e SP-GiST (PostgreSQL) | Árvores generalizadas | Dados geométricos (PostGIS), intervalos, vizinhos mais próximos |
| BRIN (PostgreSQL) | Resumo por bloco | Tabelas enormes com dados naturalmente ordenados, como séries temporais |
| Bitmap (Oracle, data warehouses) | Mapas de bits | Colunas de baixa cardinalidade em consultas analíticas |
| Columnstore (SQL Server) | Armazenamento colunar | Consultas analíticas sobre grandes volumes |
| Full-text | Índice invertido | Busca por palavras em textos |

### Índice clusterizado e não clusterizado

Um índice clusterizado define a ordem física de armazenamento das linhas; só pode haver um por tabela. No SQL Server, a chave primária cria por padrão um índice clusterizado; no MySQL com InnoDB, a tabela é sempre organizada pela chave primária. Índices não clusterizados (secundários) guardam a chave do índice e um ponteiro para a linha (ou a chave primária, no InnoDB). No PostgreSQL as tabelas são heaps sem ordem, e o comando `CLUSTER` reordena uma vez, sem manter.

### Índices compostos, cobertura e seletividade

Um índice composto em `(cliente_id, criado_em)` atende consultas que filtram por `cliente_id` e por `cliente_id` e `criado_em`, mas não consultas que filtram só por `criado_em`: vale a regra do prefixo mais à esquerda. Coloque primeiro as colunas usadas com igualdade e depois as de intervalo e ordenação. Um índice de cobertura contém todas as colunas que a consulta precisa (`INCLUDE (total)` no PostgreSQL e no SQL Server), permitindo uma varredura só do índice (index-only scan). Índices parciais (`WHERE ativo = true`) e índices de expressão (`ON cliente (lower(email))`) atendem casos específicos.

Seletividade é a proporção de valores distintos de uma coluna. Índices em colunas muito seletivas (e-mail, CPF) são eficientes; em colunas com poucos valores (sexo, booleano) quase nunca são usados, exceto como índices parciais.

### Por que um índice não é usado

Um índice pode ser ignorado quando: a consulta aplica uma função sobre a coluna (`WHERE lower(email) = ...` sem índice de expressão, `WHERE YEAR(data) = 2026`), há conversão implícita de tipo, o `LIKE` começa com curinga (`'%abc'`), a consulta retorna grande parte da tabela (a varredura sai mais barata), as estatísticas estão desatualizadas, ou a ordem das colunas no índice composto não combina com o filtro. Para intervalos de data, prefira `WHERE data >= '2026-01-01' AND data < '2027-01-01'`.

## Plano de execução e otimização de consultas

O otimizador do banco escolhe o plano de execução com base em estatísticas da distribuição dos dados. `EXPLAIN` mostra o plano estimado; `EXPLAIN ANALYZE` (PostgreSQL, MySQL 8) executa a consulta e mostra tempos e linhas reais. No SQL Server usa-se o plano de execução real no SSMS ou `SET STATISTICS IO, TIME ON`. Operações a observar: varredura sequencial em tabela grande, estimativa de linhas muito diferente da real, `Nested Loop` com muitas iterações, `Sort` em disco, `Hash Join` com muita memória.

Checklist de otimização:

1. Meça antes: identifique as consultas mais lentas e mais frequentes (`pg_stat_statements`, slow query log do MySQL, Query Store do SQL Server).
2. Leia o plano com `EXPLAIN ANALYZE`.
3. Crie ou ajuste índices para os filtros, junções e ordenações mais usados.
4. Selecione apenas as colunas necessárias, evitando `SELECT *`.
5. Evite N+1 na aplicação: busque dados relacionados com JOIN ou em lote.
6. Use paginação por chave (keyset) em vez de `OFFSET` alto.
7. Mantenha estatísticas atualizadas (`ANALYZE`) e, no PostgreSQL, o autovacuum funcionando.
8. Use connection pooling e prepared statements.
9. Considere desnormalização, views materializadas ou cache para leituras pesadas.

## Transações e ACID

Uma transação é uma unidade de trabalho que deve ser executada por inteiro ou não ser executada. As garantias ACID são:

- **Atomicidade:** tudo ou nada; se uma parte falha, todas as alterações são desfeitas (rollback).
- **Consistência:** a transação leva o banco de um estado válido a outro, respeitando restrições.
- **Isolamento:** transações simultâneas não interferem umas nas outras além do permitido pelo nível de isolamento.
- **Durabilidade:** depois do commit, os dados sobrevivem a falhas, graças ao log de escrita antecipada (WAL, Write-Ahead Log, ou redo log).

```sql
BEGIN;
UPDATE conta SET saldo = saldo - 500 WHERE id = 1 AND saldo >= 500;
UPDATE conta SET saldo = saldo + 500 WHERE id = 2;
INSERT INTO movimentacao (origem, destino, valor) VALUES (1, 2, 500);
COMMIT;
```

Na aplicação, verifique se o primeiro `UPDATE` afetou uma linha; se não, execute `ROLLBACK`. `SAVEPOINT` permite desfazer só parte de uma transação.

### Níveis de isolamento e anomalias

| Nível | Leitura suja | Leitura não repetível | Leitura fantasma |
|---|---|---|---|
| Read Uncommitted | Possível | Possível | Possível |
| Read Committed | Evitada | Possível | Possível |
| Repeatable Read | Evitada | Evitada | Possível no padrão (evitada no PostgreSQL e no InnoDB na maioria dos casos) |
| Serializable | Evitada | Evitada | Evitada |

- **Leitura suja (dirty read):** ler dados de outra transação ainda não confirmada.
- **Leitura não repetível:** ler a mesma linha duas vezes e obter valores diferentes porque outra transação a alterou.
- **Leitura fantasma (phantom read):** repetir uma consulta e aparecerem ou sumirem linhas.
- **Atualização perdida (lost update):** duas transações leem e gravam o mesmo valor e uma sobrescreve a outra.
- **Write skew:** duas transações leem dados que se sobrepõem e fazem alterações que, juntas, violam uma regra.

O padrão do PostgreSQL, do SQL Server e do Oracle é Read Committed; o do MySQL InnoDB é Repeatable Read.

### MVCC e bloqueios

MVCC (Multi-Version Concurrency Control) mantém várias versões de cada linha, para que leitores não bloqueiem escritores e escritores não bloqueiem leitores; cada transação enxerga uma fotografia consistente dos dados. PostgreSQL, Oracle, MySQL InnoDB e o SQL Server (com snapshot isolation) usam MVCC. No PostgreSQL, versões antigas são limpas pelo `VACUUM`.

Bloqueios (locks) continuam existindo para escritas: locks de linha, de tabela, compartilhados e exclusivos. `SELECT ... FOR UPDATE` bloqueia as linhas lidas até o fim da transação (bloqueio pessimista). `FOR UPDATE SKIP LOCKED` permite que vários workers peguem tarefas diferentes de uma tabela-fila. O bloqueio otimista usa uma coluna de versão (`UPDATE ... SET versao = versao + 1 WHERE id = ? AND versao = ?`) e detecta conflitos sem travar. Deadlocks entre transações são detectados pelo banco, que aborta uma delas; a aplicação deve repetir a transação e, para reduzir deadlocks, acessar tabelas e linhas sempre na mesma ordem e manter transações curtas.

## Escalabilidade, alta disponibilidade e operação

- **Replicação:** cópias do banco em outros servidores. Na replicação primário-réplica, as escritas vão ao primário e as leituras podem ir às réplicas. Replicação síncrona garante que a réplica confirmou antes do commit; assíncrona é mais rápida, mas pode perder as últimas transações em falha.
- **Failover:** promoção automática de uma réplica quando o primário cai (Patroni no PostgreSQL, Always On Availability Groups no SQL Server, Multi-AZ no Amazon RDS).
- **Particionamento:** dividir uma tabela grande em partes por intervalo (data), lista (região) ou hash, dentro do mesmo banco; facilita apagar dados antigos e acelera consultas que filtram pela chave de partição.
- **Sharding:** distribuir os dados entre vários bancos independentes por uma chave (cliente, região). Escala escritas, mas complica junções e transações entre shards. Ferramentas: Citus (PostgreSQL), Vitess (MySQL).
- **Connection pooling:** reutilizar conexões, que são caras de abrir. Pools na aplicação (HikariCP, pool do SQLAlchemy, Npgsql) e externos (PgBouncer, ProxySQL, RDS Proxy).
- **Backup e recuperação:** backups lógicos (`pg_dump`, `mysqldump`), físicos e incrementais, e recuperação a um ponto no tempo (PITR) com arquivamento do WAL ou binlog. Um backup só vale se a restauração for testada periodicamente.
- **Migrações de esquema:** versionar alterações do banco com Flyway, Liquibase, Alembic, Entity Framework Migrations, Prisma Migrate ou Django migrations. Em produção, prefira mudanças compatíveis em etapas (expandir e depois contrair): adicionar coluna nula, preencher, passar a usar, só então remover a antiga.

## Principais SGBDs relacionais

| SGBD | Licença | Destaques |
|---|---|---|
| PostgreSQL | Código aberto (licença PostgreSQL) | Muito completo e extensível: `jsonb`, tipos ricos, CTEs, window functions, full-text, extensões (PostGIS, pgvector, TimescaleDB, Citus), MVCC, replicação lógica |
| MySQL | Código aberto (GPL) e edição comercial (Oracle) | Popular na web (LAMP), motor InnoDB transacional, replicação simples, Group Replication |
| MariaDB | Código aberto | Fork do MySQL pelos criadores originais, compatível na maior parte |
| SQL Server | Comercial (Microsoft), edição Express gratuita | T-SQL, integração com o ecossistema Microsoft, SSMS, Always On, columnstore, roda em Linux |
| Oracle Database | Comercial | Recursos corporativos avançados, PL/SQL, RAC (cluster), forte em grandes empresas |
| SQLite | Domínio público | Banco embutido em um único arquivo, sem servidor; presente em celulares, navegadores e aplicativos desktop |
| IBM Db2 | Comercial | Mainframes e grandes corporações |
| CockroachDB, YugabyteDB, Google Spanner, TiDB | Distribuídos (NewSQL) | SQL com escala horizontal e consistência forte entre regiões |

Versões gerenciadas na nuvem: Amazon RDS e Aurora, Azure SQL Database e Azure Database for PostgreSQL/MySQL, Google Cloud SQL e AlloyDB.

## Perguntas frequentes sobre bancos relacionais

### Qual a diferença entre chave primária e chave estrangeira?

A chave primária identifica de forma única cada linha da própria tabela e não aceita nulos. A chave estrangeira é uma coluna que aponta para a chave primária de outra tabela e garante que a referência exista (integridade referencial).

### Qual a diferença entre WHERE e HAVING?

`WHERE` filtra linhas antes do agrupamento e não pode usar funções de agregação. `HAVING` filtra os grupos depois do `GROUP BY` e pode usar agregações, como `HAVING COUNT(*) > 5`.

### Qual a diferença entre INNER JOIN e LEFT JOIN?

`INNER JOIN` retorna só as linhas que têm correspondência nas duas tabelas. `LEFT JOIN` retorna todas as linhas da tabela da esquerda e, quando não há correspondência na direita, preenche as colunas da direita com nulo.

### O que é normalização e até onde normalizar?

Normalização é organizar as tabelas para eliminar redundância e anomalias, seguindo as formas normais. Em sistemas transacionais, normalizar até a terceira forma normal (3FN) é o equilíbrio comum. Desnormalize de forma consciente quando houver necessidade comprovada de desempenho de leitura.

### O que é ACID?

São as quatro garantias de uma transação: Atomicidade (tudo ou nada), Consistência (respeita as regras), Isolamento (transações simultâneas não se atrapalham) e Durabilidade (o que foi confirmado não se perde).

### Quando criar um índice?

Crie índices para colunas usadas com frequência em filtros (`WHERE`), junções (`JOIN`) e ordenações (`ORDER BY`) de tabelas grandes, priorizando colunas seletivas. Chaves estrangeiras quase sempre merecem índice. Evite índices em excesso em tabelas com muitas escritas e confira o efeito com `EXPLAIN ANALYZE`.

### O que é SQL injection e como evitar?

É um ataque em que o invasor insere trechos de SQL em entradas da aplicação que são concatenadas na consulta. Evite sempre com consultas parametrizadas (prepared statements) ou ORMs, nunca montando SQL por concatenação de texto, e use um usuário de banco com permissões mínimas.

### PostgreSQL ou MySQL?

Os dois são excelentes e gratuitos. O PostgreSQL oferece mais recursos avançados (tipos ricos, `jsonb`, extensões como PostGIS e pgvector, SQL mais completo) e é a escolha comum em projetos novos. O MySQL é muito difundido em hospedagens e aplicações web clássicas e é simples de operar. Na nuvem, ambos têm versões gerenciadas.
