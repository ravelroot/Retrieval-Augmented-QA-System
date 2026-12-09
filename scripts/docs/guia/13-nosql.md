# Bancos de dados não relacionais (NoSQL)
> Teorema CAP, consistência eventual e os principais modelos: documentos (MongoDB), chave-valor (Redis, DynamoDB), colunar (Cassandra), grafos (Neo4j), séries temporais, busca (Elasticsearch) e bancos vetoriais.

## O que é NoSQL

NoSQL ("Not only SQL") é o nome dado a bancos de dados que não seguem o modelo relacional de tabelas com esquema fixo e junções. Eles ganharam força a partir de 2009 com a necessidade de escalar horizontalmente (adicionar servidores em vez de aumentar um único servidor), lidar com dados sem esquema rígido ou semiestruturados e atender volumes e latências de empresas como Google (Bigtable), Amazon (Dynamo) e Facebook (Cassandra). Bancos NoSQL normalmente trocam parte das garantias relacionais (junções, transações entre muitas entidades, consistência forte imediata) por escala, flexibilidade e desempenho em padrões de acesso específicos.

## Teoremas e modelos de consistência

### Teorema CAP

O teorema CAP, proposto por Eric Brewer (2000) e provado por Gilbert e Lynch (2002), diz que um sistema distribuído de dados não pode garantir ao mesmo tempo as três propriedades a seguir quando ocorre uma partição de rede:

- **Consistência (Consistency):** toda leitura recebe a escrita mais recente ou um erro.
- **Disponibilidade (Availability):** toda requisição recebe uma resposta, sem garantia de ser a mais recente.
- **Tolerância a partição (Partition tolerance):** o sistema continua funcionando mesmo com perda de comunicação entre nós.

Como partições de rede acontecem em sistemas distribuídos reais, a escolha prática é entre CP (preferir consistência e recusar requisições durante a partição: HBase, MongoDB com configurações padrão de escrita majoritária, etcd, ZooKeeper) e AP (preferir disponibilidade e aceitar dados temporariamente divergentes: Cassandra, DynamoDB em leituras eventualmente consistentes, CouchDB).

### PACELC

O teorema PACELC (Daniel Abadi) estende o CAP: se há partição (P), escolhe-se entre disponibilidade (A) e consistência (C); senão (E, else), escolhe-se entre latência (L) e consistência (C). Mesmo sem falhas, replicar de forma síncrona para garantir consistência aumenta a latência.

### ACID e BASE

Bancos relacionais seguem ACID. Muitos bancos NoSQL seguem BASE: Basically Available (basicamente disponível), Soft state (o estado pode mudar sem novas entradas, enquanto réplicas convergem) e Eventual consistency (consistência eventual: sem novas escritas, todas as réplicas acabam com o mesmo valor). Vários bancos NoSQL modernos oferecem transações ACID em escopos definidos (MongoDB com transações multidocumento, DynamoDB com `TransactWriteItems`).

### Níveis de consistência

- **Consistência forte (linearizável):** toda leitura vê a escrita mais recente.
- **Consistência eventual:** réplicas convergem com o tempo.
- **Read-your-writes:** o próprio cliente sempre vê o que escreveu.
- **Consistência causal:** operações relacionadas por causa e efeito são vistas na ordem correta.
- **Quórum:** com N réplicas, escrever em W e ler de R réplicas com R + W > N garante ler a versão mais recente (modelo do Dynamo e do Cassandra).

## Tipos de bancos NoSQL

| Modelo | Como guarda os dados | Exemplos | Casos de uso |
|---|---|---|---|
| Documento | Documentos JSON/BSON aninhados | MongoDB, Couchbase, Firestore, Cosmos DB, Amazon DocumentDB | Catálogos, perfis, conteúdo, aplicações com esquema flexível |
| Chave-valor | Valor opaco acessado por uma chave | Redis, Valkey, Memcached, DynamoDB, etcd | Cache, sessões, carrinhos, contadores, configurações |
| Colunar de famílias (wide-column) | Linhas com colunas dinâmicas agrupadas em famílias, particionadas | Apache Cassandra, ScyllaDB, HBase, Google Bigtable | Escritas massivas, IoT, mensageria, históricos |
| Grafo | Nós, arestas e propriedades | Neo4j, Amazon Neptune, ArangoDB, Memgraph | Redes sociais, recomendação, fraude, rotas |
| Séries temporais | Medições indexadas por tempo | InfluxDB, TimescaleDB, Prometheus, QuestDB | Métricas, sensores, finanças |
| Busca | Índice invertido de textos | Elasticsearch, OpenSearch, Solr, Meilisearch, Typesense | Busca textual, logs, e-commerce |
| Vetorial | Vetores de embeddings com busca por similaridade | pgvector, Qdrant, Pinecone, Weaviate, Milvus, Chroma | Busca semântica, RAG, recomendação |

## MongoDB (banco de documentos)

O MongoDB guarda documentos BSON (JSON binário com tipos extras como datas, `ObjectId` e decimais) em coleções, sem exigir que todos os documentos tenham os mesmos campos. Um documento pode conter arrays e subdocumentos, o que permite guardar junto o que é lido junto.

```mongodb
db.pedidos.insertOne({
  cliente: { id: 7, nome: "Ana" },
  itens: [
    { sku: "TEC-01", quantidade: 1, preco: 150 },
    { sku: "MOU-02", quantidade: 2, preco: 80 }
  ],
  status: "pago",
  criadoEm: new Date()
})

db.pedidos.find({ status: "pago", "itens.sku": "TEC-01" }, { cliente: 1, criadoEm: 1 }).sort({ criadoEm: -1 }).limit(20)

db.pedidos.updateOne({ _id: ObjectId("665f1c2a9b1e8a0012345678") }, { $set: { status: "enviado" }, $push: { historico: { em: new Date(), status: "enviado" } } })

db.pedidos.aggregate([
  { $match: { status: { $in: ["pago", "enviado"] } } },
  { $unwind: "$itens" },
  { $group: { _id: "$itens.sku", vendidos: { $sum: "$itens.quantidade" }, receita: { $sum: { $multiply: ["$itens.quantidade", "$itens.preco"] } } } },
  { $sort: { receita: -1 } },
  { $limit: 5 }
])

db.pedidos.createIndex({ status: 1, criadoEm: -1 })
```

Conceitos do MongoDB:

- **CRUD:** `insertOne`/`insertMany`, `find`/`findOne`, `updateOne`/`updateMany` (operadores `$set`, `$inc`, `$push`, `$pull`, `$unset`), `deleteOne`/`deleteMany`, `replaceOne`.
- **Operadores de consulta:** `$eq`, `$gt`, `$gte`, `$lt`, `$in`, `$nin`, `$and`, `$or`, `$exists`, `$regex`, `$elemMatch`.
- **Aggregation pipeline:** estágios encadeados `$match`, `$project`, `$group`, `$sort`, `$limit`, `$unwind`, `$lookup` (junção com outra coleção), `$facet`, `$addFields`.
- **Índices:** simples, compostos, multichave (arrays), textuais, geoespaciais (`2dsphere`), TTL (expiram documentos automaticamente), únicos, parciais e de busca vetorial (Atlas Vector Search).
- **Replica set:** um primário e secundários com eleição automática; write concern (`w: "majority"`) e read concern controlam consistência e durabilidade.
- **Sharding:** distribui coleções entre shards pela shard key; uma boa chave tem alta cardinalidade e distribui escritas sem criar pontos quentes.
- **Transações multidocumento** ACID desde a versão 4.0 (replica sets) e 4.2 (clusters com sharding).
- **Validação de esquema** com `$jsonSchema`.
- **Limite de documento:** 16 MB.
- **Ferramentas:** MongoDB Atlas (serviço gerenciado), Compass (interface gráfica), mongosh (shell), Mongoose (ODM para Node.js).

### Modelagem de documentos

A regra de ouro da modelagem de documentos é modelar a partir dos padrões de acesso. Incorpore (embed) dados que são lidos juntos e pertencem ao documento pai (itens do pedido, endereços do cliente) e referencie (guarde o id) quando os dados crescem sem limite, são compartilhados entre muitos documentos ou mudam com frequência de forma independente (produtos de um catálogo referenciados por pedidos). Padrões conhecidos: subset (guarda os últimos N itens no documento pai), bucket (agrupa medições por período), computed (guarda totais pré-calculados), extended reference (copia só os campos mais usados da entidade referenciada).

## Redis (chave-valor em memória)

Redis é um armazenamento de estruturas de dados em memória, extremamente rápido (submilissegundo), criado por Salvatore Sanfilippo em 2009. Em 2024 o Redis mudou para licenças não totalmente abertas, o que levou a Linux Foundation a criar o fork Valkey, adotado por provedores de nuvem; em 2025 o Redis 8 voltou a oferecer a opção de licença AGPLv3.

| Estrutura | Comandos | Uso |
|---|---|---|
| String | `SET`, `GET`, `INCR`, `SETEX`, `SET ... NX EX` | Cache, contadores, locks simples |
| Hash | `HSET`, `HGET`, `HGETALL`, `HINCRBY` | Objetos (perfil de usuário) |
| List | `LPUSH`, `RPUSH`, `LPOP`, `BRPOP`, `LRANGE` | Filas simples, últimos itens |
| Set | `SADD`, `SMEMBERS`, `SISMEMBER`, `SINTER` | Conjuntos únicos, tags |
| Sorted Set | `ZADD`, `ZRANGE`, `ZREVRANGE`, `ZINCRBY` | Rankings, filas por prioridade, janelas de tempo |
| Stream | `XADD`, `XREADGROUP`, `XACK` | Log de eventos com grupos de consumidores |
| Pub/Sub | `PUBLISH`, `SUBSCRIBE` | Notificações em tempo real (sem persistência) |
| Bitmap, HyperLogLog | `SETBIT`, `PFADD`, `PFCOUNT` | Presença, contagem aproximada de únicos |
| Geo | `GEOADD`, `GEOSEARCH` | Busca por proximidade |
| JSON e busca | `JSON.SET`, `FT.SEARCH` | Documentos e busca, inclusive vetorial |

```redis
SET sessao:8f2a "{\"usuario\":7}" EX 3600
GET sessao:8f2a
INCR acessos:pagina:home
ZINCRBY ranking:semana 10 jogador:42
ZREVRANGE ranking:semana 0 9 WITHSCORES
SET lock:pedido:42 worker-3 NX EX 30
```

Persistência no Redis: RDB (fotografias periódicas do conjunto de dados), AOF (Append Only File, registra cada escrita) ou os dois. Expiração com TTL (`EXPIRE`, `SETEX`) e políticas de despejo quando a memória enche (`maxmemory-policy`, como `allkeys-lru`). Alta disponibilidade com réplicas e Redis Sentinel; escala horizontal com Redis Cluster (16.384 slots de hash). Operações são atômicas porque o processamento de comandos é de uma única thread; transações com `MULTI`/`EXEC` e scripts Lua ou funções executam vários comandos atomicamente.

### Padrões de cache

- **Cache-aside (lazy loading):** a aplicação procura no cache; se não achar (miss), lê do banco e grava no cache com TTL. É o padrão mais comum.
- **Read-through:** o próprio cache busca no banco quando não encontra.
- **Write-through:** grava no cache e no banco na mesma operação.
- **Write-behind (write-back):** grava no cache e persiste no banco depois, de forma assíncrona.
- **Invalidação:** apagar ou atualizar a chave quando o dado muda. "Há só duas coisas difíceis em ciência da computação: invalidação de cache e dar nomes às coisas" (Phil Karlton).
- **Cache stampede (efeito manada):** muitas requisições recalculam o mesmo valor quando ele expira; mitigue com lock, expiração antecipada probabilística ou TTL com variação aleatória.

## Amazon DynamoDB (chave-valor e documentos)

O DynamoDB é o banco NoSQL serverless da AWS, inspirado no artigo do Dynamo (2007). Cada item é acessado por uma chave primária: só a chave de partição (partition key), ou chave de partição mais chave de ordenação (sort key). A chave de partição define em qual partição física o item fica; a de ordenação ordena itens dentro da partição e permite consultas por intervalo (`begins_with`, `between`).

- **Operações:** `GetItem`, `PutItem`, `UpdateItem`, `DeleteItem`, `Query` (por chave de partição, eficiente), `Scan` (lê a tabela inteira, caro), `BatchGetItem`, `TransactWriteItems`.
- **Índices secundários:** GSI (Global Secondary Index, chave diferente, consistência eventual) e LSI (Local Secondary Index, mesma partição, criado junto com a tabela).
- **Capacidade:** sob demanda (paga por requisição) ou provisionada (unidades de leitura e escrita, com auto scaling).
- **Leituras:** eventualmente consistentes por padrão; fortemente consistentes sob pedido (só na tabela e em LSI).
- **Recursos:** TTL, DynamoDB Streams (captura de mudanças para acionar Lambdas), Global Tables (multirregião ativo-ativo), backups e PITR, DAX (cache em memória).
- **Limite de item:** 400 KB.
- **Modelagem de tabela única (single-table design):** várias entidades na mesma tabela com chaves compostas como `PK = CLIENTE#7` e `SK = PEDIDO#2026-05-01#42`, para atender os padrões de acesso com `Query` sem junções. Partições quentes (muitas requisições na mesma chave) limitam o desempenho.

## Apache Cassandra (colunar de famílias)

Cassandra foi criado no Facebook (2008) e é mantido pela Apache. É um banco distribuído sem nó mestre (todos os nós são iguais, em um anel), com replicação configurável entre datacenters, otimizado para escritas massivas (estrutura LSM-tree: escrita no commit log e na memtable, depois gravada em SSTables imutáveis e compactadas). A linguagem CQL (Cassandra Query Language) lembra SQL, mas não tem junções e só permite consultas eficientes pela chave de partição.

```sql CQL (Cassandra)
CREATE TABLE leituras_por_sensor (
    sensor_id  text,
    dia        date,
    instante   timestamp,
    valor      double,
    PRIMARY KEY ((sensor_id, dia), instante)
) WITH CLUSTERING ORDER BY (instante DESC);

SELECT instante, valor FROM leituras_por_sensor WHERE sensor_id = 's-17' AND dia = '2026-12-01' LIMIT 100;
```

Princípios de modelagem no Cassandra: uma tabela por consulta (desnormalização deliberada), chave de partição que distribui bem os dados e limita o tamanho de cada partição, colunas de clustering para ordenação. O nível de consistência é escolhido por operação: `ONE`, `QUORUM`, `LOCAL_QUORUM`, `ALL`. ScyllaDB é uma reimplementação compatível em C++ com foco em desempenho.

## Bancos de grafos (Neo4j)

Bancos de grafos guardam nós (entidades), relacionamentos (arestas direcionadas e com tipo) e propriedades em ambos. Percorrer relacionamentos é barato porque cada nó aponta diretamente para os vizinhos (adjacência livre de índice), enquanto em SQL cada salto seria uma junção. O Neo4j usa a linguagem Cypher; o padrão ISO GQL (2024) foi baseado nela. Outros: Amazon Neptune (suporta Gremlin, openCypher e SPARQL), ArangoDB (multimodelo), Memgraph, JanusGraph.

```cypher
MATCH (eu:Pessoa {nome: "Ana"})-[:SEGUE]->(amigo:Pessoa)-[:SEGUE]->(sugestao:Pessoa)
WHERE NOT (eu)-[:SEGUE]->(sugestao) AND sugestao <> eu
RETURN sugestao.nome, count(*) AS em_comum
ORDER BY em_comum DESC
LIMIT 5;
```

Casos de uso de grafos: recomendações ("quem segue quem você segue"), detecção de fraude (contas ligadas por dispositivos, endereços e cartões), gestão de identidade e acesso, redes de TI e dependências, rotas e logística, grafos de conhecimento (inclusive GraphRAG em aplicações de IA).

## Séries temporais

Bancos de séries temporais são otimizados para inserir grandes volumes de medições com carimbo de tempo e consultar por intervalos, agregando por janelas (média por minuto, máximo por hora). Recursos típicos: compressão, retenção automática (apagar dados antigos), downsampling (rollups) e funções de tempo. InfluxDB, TimescaleDB (extensão do PostgreSQL com hypertables), Prometheus (métricas de monitoramento, consultadas com PromQL), QuestDB, ClickHouse (colunar analítico, muito usado para eventos e logs) e Amazon Timestream.

## Elasticsearch e OpenSearch (busca)

O Elasticsearch, construído sobre a biblioteca Apache Lucene, é um mecanismo de busca e análise distribuído. Os documentos JSON são analisados (tokenização, minúsculas, remoção de stopwords, stemming) e guardados em um índice invertido, que mapeia cada termo para os documentos onde ele aparece. A relevância é calculada por padrão com BM25. Um índice é dividido em shards primários e réplicas distribuídos entre os nós do cluster. Usos: busca em sites e e-commerce (com facetas, autocompletar e correção), análise de logs com a pilha ELK (Elasticsearch, Logstash, Kibana) ou com Beats e Fluent Bit, observabilidade e segurança (SIEM). O OpenSearch é o fork de código aberto mantido sob a OpenSearch Software Foundation (Linux Foundation), criado pela AWS em 2021 após a mudança de licença do Elasticsearch. Elasticsearch e OpenSearch também fazem busca vetorial (k-NN) e busca híbrida.

## Bancos vetoriais

Um banco vetorial guarda vetores de embeddings (listas de números que representam o significado de textos, imagens ou áudios, gerados por modelos de IA) e encontra os vetores mais próximos de um vetor de consulta. É a base da busca semântica e do RAG (Retrieval-Augmented Generation), em que trechos relevantes de documentos são recuperados e entregues a um modelo de linguagem para responder com base neles, como faz o Nexo.

- **Métricas de distância:** similaridade de cosseno (ângulo entre vetores, a mais comum para texto), produto interno (dot product) e distância euclidiana (L2).
- **Busca exata (força bruta):** compara com todos os vetores; precisa, mas lenta em grandes volumes.
- **Busca aproximada (ANN, Approximate Nearest Neighbor):** índices que trocam um pouco de precisão por velocidade. HNSW (Hierarchical Navigable Small World, grafo em camadas, o mais usado), IVF (Inverted File, agrupa vetores em clusters) e quantização (PQ, quantização escalar e binária, para reduzir memória).
- **Filtros por metadados:** restringir a busca por atributos (documento, data, permissão de acesso).
- **Busca híbrida:** combinar a busca vetorial com busca por palavras-chave (BM25) e fundir os resultados, por exemplo com Reciprocal Rank Fusion (RRF); um reranker (modelo cross-encoder) pode reordenar os melhores resultados.

| Opção | Tipo | Observação |
|---|---|---|
| pgvector | Extensão do PostgreSQL | Vetores junto dos dados relacionais, índices HNSW e IVFFlat |
| Qdrant | Banco vetorial dedicado (Rust) | Filtros ricos, código aberto e nuvem |
| Pinecone | Serviço gerenciado | Serverless, sem operar infraestrutura |
| Weaviate | Banco vetorial dedicado | Módulos de vetorização e busca híbrida |
| Milvus / Zilliz | Banco vetorial distribuído | Escala de bilhões de vetores |
| Chroma | Banco vetorial leve | Popular em protótipos e aplicações locais de RAG |
| FAISS | Biblioteca (Meta) | Índices em memória, não é um banco completo |
| Elasticsearch, OpenSearch, MongoDB Atlas, Redis | Bancos com busca vetorial | Busca vetorial integrada a bancos existentes |

## Quando usar relacional ou NoSQL

| Use relacional quando | Use NoSQL quando |
|---|---|
| Os dados são estruturados e com relações complexas | Os dados são semiestruturados ou o esquema muda muito |
| Precisa de transações ACID entre várias entidades | Precisa de escala horizontal massiva de escrita ou leitura |
| Consultas variadas e imprevisíveis (ad hoc, relatórios) | Os padrões de acesso são conhecidos e simples (por chave) |
| Integridade referencial é essencial (financeiro, ERP) | Latência muito baixa (cache, sessões) |
| A equipe domina SQL | O modelo é naturalmente de grafo, documento, série temporal ou vetor |

Persistência poliglota é usar o banco certo para cada necessidade no mesmo sistema: PostgreSQL para pedidos, Redis para cache e sessões, Elasticsearch para busca, um banco vetorial para busca semântica e S3 para arquivos. O custo é operar e sincronizar vários armazenamentos (normalmente com eventos ou CDC, Change Data Capture, como o Debezium).

## Perguntas frequentes sobre NoSQL

### NoSQL significa que não usa SQL?

Não necessariamente. NoSQL significa "não apenas SQL": bancos que não seguem o modelo relacional tradicional. Vários deles têm linguagens parecidas com SQL (CQL do Cassandra, N1QL/SQL++ do Couchbase, PartiQL do DynamoDB), e bancos relacionais como o PostgreSQL também guardam documentos JSON.

### O que diz o teorema CAP?

Que, durante uma partição de rede, um sistema distribuído precisa escolher entre consistência (todas as leituras veem o dado mais recente) e disponibilidade (todas as requisições recebem resposta). Como partições acontecem, a escolha real é entre sistemas CP e AP.

### Qual a diferença entre MongoDB e um banco relacional?

O MongoDB guarda documentos JSON flexíveis em coleções, com dados relacionados normalmente incorporados no mesmo documento e escala horizontal por sharding. O banco relacional guarda linhas em tabelas com esquema fixo, relaciona dados por chaves estrangeiras e junções e é forte em transações e consultas ad hoc.

### Redis é um banco de dados ou um cache?

Os dois. O Redis é muito usado como cache por guardar tudo em memória, mas tem persistência (RDB e AOF), replicação e estruturas de dados ricas, servindo também como banco para sessões, filas, rankings, contadores e locks distribuídos.

### O que é consistência eventual?

É a garantia de que, se não houver novas escritas, todas as réplicas acabarão com o mesmo valor, mas uma leitura logo após uma escrita pode retornar um valor antigo. É aceitável em feeds, contadores de curtidas e catálogos, e inadequada para saldos bancários.

### O que é um banco vetorial e para que serve no RAG?

É um banco que guarda embeddings (vetores que representam o significado de textos) e encontra rapidamente os mais parecidos com uma pergunta. No RAG, os documentos são divididos em trechos, cada trecho vira um vetor, e na hora da pergunta o sistema busca os trechos mais próximos e os envia ao modelo de linguagem como contexto para a resposta.
