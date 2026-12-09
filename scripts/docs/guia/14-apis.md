# APIs: HTTP, REST, RESTful, GraphQL, gRPC e ferramentas
> Como APIs funcionam e como projetá-las bem: o protocolo HTTP, os princípios REST, a diferença entre REST e RESTful, autenticação com OAuth 2.0 e JWT, documentação com OpenAPI e ferramentas como Insomnia, Postman e curl.

## O que é uma API

API (Application Programming Interface, Interface de Programação de Aplicações) é um contrato que define como um software pode usar os serviços de outro: quais operações existem, quais dados entram e quais saem. Em sentido amplo, a biblioteca padrão de uma linguagem é uma API. No dia a dia, "API" costuma significar uma API web: um serviço acessado pela rede, normalmente por HTTP, que troca dados em JSON.

Estilos de API web: REST (o mais comum), GraphQL, gRPC, SOAP, WebSockets, Server-Sent Events, webhooks e APIs assíncronas baseadas em mensageria (documentadas com AsyncAPI). Quanto ao público, APIs podem ser públicas (abertas a terceiros), de parceiros ou internas (entre serviços da mesma empresa).

## Protocolo HTTP

HTTP (Hypertext Transfer Protocol) é o protocolo de aplicação da web, baseado em requisição e resposta, sem estado (stateless): cada requisição é independente e carrega tudo de que o servidor precisa. HTTPS é o HTTP sobre TLS, que criptografa a comunicação e autentica o servidor por certificado.

### Estrutura de uma requisição e de uma resposta HTTP

```http
POST /api/v1/pedidos HTTP/1.1
Host: loja.exemplo.com
Content-Type: application/json
Accept: application/json
Authorization: Bearer eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9...
Idempotency-Key: 6f1c9a52-2a43-4c5e-9f0a-1b2c3d4e5f60

{"clienteId": 7, "itens": [{"sku": "TEC-01", "quantidade": 1}]}
```

```http
HTTP/1.1 201 Created
Content-Type: application/json
Location: /api/v1/pedidos/1042
ETag: "a1b2c3"

{"id": 1042, "status": "criado", "total": 150.00}
```

A requisição tem método, caminho (path) com query string opcional, versão, cabeçalhos (headers) e corpo (body). A resposta tem código de status, cabeçalhos e corpo.

### Métodos HTTP

| Método | Uso | Seguro | Idempotente | Corpo na requisição |
|---|---|---|---|---|
| GET | Ler um recurso ou uma coleção | Sim | Sim | Não |
| HEAD | Igual ao GET, só os cabeçalhos | Sim | Sim | Não |
| OPTIONS | Descobrir métodos permitidos (preflight do CORS) | Sim | Sim | Não |
| POST | Criar recurso ou executar uma ação | Não | Não | Sim |
| PUT | Substituir o recurso inteiro (ou criar em uma URI conhecida) | Não | Sim | Sim |
| PATCH | Alterar parte do recurso | Não | Não necessariamente | Sim |
| DELETE | Remover o recurso | Não | Sim | Normalmente não |

Um método seguro não altera o estado do servidor. Um método idempotente produz o mesmo efeito no servidor se repetido várias vezes: enviar o mesmo `PUT` dez vezes deixa o recurso no mesmo estado que enviar uma vez, e apagar algo já apagado não muda mais nada. A idempotência permite repetir requisições com segurança quando há falha de rede. `PATCH` pode ser idempotente (definir um campo) ou não (incrementar um contador). Formatos de `PATCH`: JSON Merge Patch (RFC 7396) e JSON Patch (RFC 6902, lista de operações `add`, `remove`, `replace`).

### Códigos de status HTTP

| Classe | Significado |
|---|---|
| 1xx | Informativo |
| 2xx | Sucesso |
| 3xx | Redirecionamento |
| 4xx | Erro do cliente |
| 5xx | Erro do servidor |

| Código | Nome | Quando usar |
|---|---|---|
| 200 | OK | Sucesso com corpo na resposta (GET, PUT, PATCH) |
| 201 | Created | Recurso criado; incluir cabeçalho `Location` |
| 202 | Accepted | Pedido aceito para processamento assíncrono |
| 204 | No Content | Sucesso sem corpo (DELETE, PUT sem retorno) |
| 301 / 308 | Moved Permanently / Permanent Redirect | Endereço mudou para sempre (308 mantém o método) |
| 302 / 307 | Found / Temporary Redirect | Redirecionamento temporário (307 mantém o método) |
| 304 | Not Modified | O recurso não mudou desde a versão em cache (ETag) |
| 400 | Bad Request | Requisição malformada (JSON inválido, parâmetro errado) |
| 401 | Unauthorized | Falta autenticação ou credencial inválida |
| 403 | Forbidden | Autenticado, mas sem permissão |
| 404 | Not Found | Recurso não existe (ou não deve ser revelado) |
| 405 | Method Not Allowed | Método não suportado no recurso |
| 406 | Not Acceptable | Formato pedido no `Accept` não disponível |
| 409 | Conflict | Conflito com o estado atual (duplicidade, versão) |
| 410 | Gone | O recurso existiu e foi removido de vez |
| 412 | Precondition Failed | `If-Match` não confere (controle de concorrência) |
| 413 | Content Too Large | Corpo grande demais |
| 415 | Unsupported Media Type | `Content-Type` não suportado |
| 422 | Unprocessable Content | Sintaxe correta, mas dados inválidos (validação) |
| 429 | Too Many Requests | Limite de requisições excedido; incluir `Retry-After` |
| 500 | Internal Server Error | Erro inesperado no servidor |
| 502 | Bad Gateway | Um proxy ou gateway recebeu resposta inválida do serviço de trás |
| 503 | Service Unavailable | Serviço sobrecarregado ou em manutenção |
| 504 | Gateway Timeout | O serviço de trás não respondeu a tempo |

### Cabeçalhos HTTP importantes

- `Content-Type`: formato do corpo enviado (`application/json`, `multipart/form-data`, `text/html; charset=utf-8`).
- `Accept`: formatos que o cliente aceita (negociação de conteúdo).
- `Authorization`: credenciais (`Bearer <token>`, `Basic <base64>`).
- `Cache-Control`, `ETag`, `Last-Modified`, `If-None-Match`, `If-Match`, `Expires`: cache e concorrência.
- `Location`: endereço do recurso criado ou do redirecionamento.
- `Set-Cookie` e `Cookie`: sessões no navegador (atributos `HttpOnly`, `Secure`, `SameSite`).
- `Access-Control-Allow-Origin` e demais cabeçalhos CORS.
- `Retry-After`, `RateLimit-*`: controle de taxa.
- `X-Request-ID` ou `traceparent` (W3C Trace Context): rastrear a requisição entre serviços.
- Cabeçalhos de segurança: `Strict-Transport-Security` (HSTS), `Content-Security-Policy`, `X-Content-Type-Options: nosniff`, `X-Frame-Options` ou `frame-ancestors`.

### Versões do HTTP

HTTP/1.1 (1997) usa conexões persistentes com texto e uma requisição por vez por conexão. HTTP/2 (2015) é binário, multiplexa várias requisições na mesma conexão TCP e comprime cabeçalhos (HPACK). HTTP/3 (2022) roda sobre QUIC (UDP), elimina o bloqueio de cabeça de fila do TCP e estabelece conexões mais rápido, o que ajuda em redes móveis.

## REST

### O que é REST

REST (Representational State Transfer, Transferência de Estado Representacional) é um estilo arquitetural descrito por Roy Fielding em sua tese de doutorado de 2000. Fielding também foi um dos autores da especificação do HTTP. Em REST, tudo é um recurso identificado por uma URI, e os clientes manipulam representações desses recursos (JSON, XML, HTML) usando uma interface uniforme, que na web é o próprio HTTP.

### As seis restrições do REST

1. **Cliente-servidor:** separa a interface do armazenamento, permitindo que evoluam de forma independente.
2. **Sem estado (stateless):** cada requisição contém toda a informação necessária; o servidor não guarda contexto da sessão do cliente entre requisições.
3. **Cache:** as respostas devem indicar se podem ser guardadas em cache, reduzindo interações.
4. **Interface uniforme:** identificação de recursos por URI, manipulação por representações, mensagens autodescritivas e hipermídia como motor do estado da aplicação (HATEOAS).
5. **Sistema em camadas:** o cliente não sabe se fala com o servidor final ou com intermediários (proxies, balanceadores, gateways, CDNs).
6. **Código sob demanda (opcional):** o servidor pode enviar código executável ao cliente, como JavaScript.

### Diferença entre REST e RESTful

REST é o estilo arquitetural, o conjunto de princípios e restrições definidos por Fielding. RESTful é o adjetivo para uma API ou serviço que implementa esses princípios. Na prática, "API REST" e "API RESTful" são usadas como sinônimos. A distinção que importa é o grau de aderência: muitas APIs chamadas de REST apenas trocam JSON por HTTP (às vezes com tudo em `POST`), sem seguir a interface uniforme; uma API realmente RESTful usa recursos com URIs, métodos HTTP com a semântica correta, códigos de status adequados, é stateless, aproveita cache e, no nível mais alto, inclui links de hipermídia (HATEOAS). O próprio Fielding afirma que uma API só é REST se for guiada por hipertexto.

### Modelo de maturidade de Richardson

Leonard Richardson propôs quatro níveis para avaliar quão RESTful é uma API:

| Nível | Nome | Característica |
|---|---|---|
| 0 | O pântano do POX | Um único endpoint e um único método (como RPC ou SOAP sobre HTTP) |
| 1 | Recursos | Vários endpoints, um por recurso, mas sem usar os métodos corretamente |
| 2 | Verbos HTTP | Recursos + métodos HTTP e códigos de status com a semântica correta |
| 3 | Controles de hipermídia (HATEOAS) | As respostas trazem links para as próximas ações possíveis |

A maior parte das APIs de mercado está no nível 2. No nível 3, uma resposta de pedido incluiria links como `"_links": {"self": {"href": "/pedidos/42"}, "pagar": {"href": "/pedidos/42/pagamento"}, "cancelar": {"href": "/pedidos/42", "method": "DELETE"}}`; formatos como HAL, JSON:API e Siren padronizam esses links.

## Boas práticas de design de APIs REST

### Nomes de recursos e URIs

- Use substantivos no plural para coleções: `/clientes`, `/pedidos`, `/produtos`.
- Identifique itens pelo id: `/clientes/7`.
- Represente relações com aninhamento curto: `/clientes/7/pedidos` (no máximo um ou dois níveis).
- Não use verbos na URI; o método HTTP é o verbo. Errado: `POST /criarCliente`; certo: `POST /clientes`.
- Para ações que não se encaixam em CRUD, modele um sub-recurso ou um recurso de ação: `POST /pedidos/42/cancelamento` ou `POST /pedidos/42:cancelar`.
- Use letras minúsculas e hífens (`/notas-fiscais`), evite extensões (`.json`) e barras no final.
- Filtros, ordenação e paginação vão na query string: `/pedidos?status=pago&ordenar=-criadoEm&limite=20`.

| Operação | Método e URI | Resposta de sucesso |
|---|---|---|
| Listar clientes | `GET /clientes` | 200 com lista paginada |
| Buscar um cliente | `GET /clientes/7` | 200, ou 404 |
| Criar cliente | `POST /clientes` | 201 com `Location: /clientes/7` |
| Substituir cliente | `PUT /clientes/7` | 200 ou 204 |
| Alterar parte do cliente | `PATCH /clientes/7` | 200 ou 204 |
| Remover cliente | `DELETE /clientes/7` | 204 |
| Pedidos de um cliente | `GET /clientes/7/pedidos` | 200 |

### Versionamento de APIs

Uma mudança incompatível (remover campo, mudar tipo, mudar significado) quebra clientes e exige nova versão. Estratégias: versão no caminho (`/api/v1/pedidos`, a mais comum e visível), no cabeçalho (`Accept: application/vnd.loja.v2+json` ou `Api-Version: 2`) ou na query string (`?api-version=2`, usada pelo Azure). Mudanças compatíveis (acrescentar campos opcionais e novos endpoints) não exigem nova versão; os clientes devem ignorar campos desconhecidos. Anuncie descontinuações com antecedência, com os cabeçalhos `Deprecation` e `Sunset`.

### Paginação

- **Por deslocamento (offset):** `?pagina=3&tamanho=20` ou `?offset=40&limit=20`. Simples e permite pular para qualquer página, mas fica lenta em deslocamentos grandes e pode repetir ou pular itens quando dados mudam.
- **Por cursor (keyset):** `?depois=eyJpZCI6MTA0Mn0&limite=20`, onde o cursor codifica a posição do último item (por exemplo, a data e o id). Eficiente e estável para feeds e grandes volumes, mas não permite pular páginas.
- Inclua metadados ou links para a próxima página (`next`), e o total apenas se for barato calcular.

### Respostas de erro padronizadas (Problem Details)

A RFC 9457 (que substituiu a RFC 7807) define o formato Problem Details para erros de APIs HTTP, com o tipo de mídia `application/problem+json`:

```json
{
  "type": "https://api.loja.exemplo.com/erros/estoque-insuficiente",
  "title": "Estoque insuficiente",
  "status": 409,
  "detail": "O produto TEC-01 tem 2 unidades e foram pedidas 5.",
  "instance": "/api/v1/pedidos/1042",
  "errors": [{ "campo": "itens[0].quantidade", "mensagem": "máximo disponível: 2" }]
}
```

Nunca devolva stack traces, mensagens internas do banco ou detalhes de infraestrutura em erros de produção; registre-os no log com um identificador de correlação e devolva esse identificador ao cliente.

### Idempotência em operações de criação

Como `POST` não é idempotente, uma falha de rede pode levar o cliente a repetir a criação e gerar cobranças ou pedidos duplicados. A solução adotada por APIs de pagamento é a chave de idempotência: o cliente gera um UUID e o envia no cabeçalho `Idempotency-Key`; o servidor guarda o resultado da primeira execução com essa chave e devolve o mesmo resultado nas repetições.

### Cache e concorrência otimista

O servidor envia `ETag` (impressão digital da versão do recurso) e `Cache-Control` (por exemplo, `max-age=60`, `no-store` para dados sensíveis, `private` para dados do usuário). O cliente revalida com `If-None-Match`; se nada mudou, recebe `304 Not Modified` sem corpo. Para evitar a atualização perdida, o cliente envia `If-Match: "<etag>"` no `PUT` ou `PATCH`; se outra pessoa alterou antes, o servidor responde `412 Precondition Failed`.

### Outras boas práticas

- Use JSON com nomes de campos consistentes (`camelCase` ou `snake_case`, um só padrão), datas em ISO 8601 com fuso (`2026-12-09T15:30:00Z`) e valores monetários como decimal em texto ou inteiros em centavos, com a moeda.
- Valide todas as entradas no servidor, com limites de tamanho.
- Ofereça filtros, ordenação e seleção de campos quando úteis.
- Operações longas: responda `202 Accepted` com um recurso de status para consultar depois (`/operacoes/abc`) ou notifique por webhook.
- Documente com OpenAPI e mantenha exemplos.
- Proteja com HTTPS, autenticação, autorização por recurso, rate limiting e logs.

## Autenticação e autorização em APIs

Autenticação responde "quem é você?"; autorização responde "o que você pode fazer?".

### Mecanismos de autenticação

| Mecanismo | Como funciona | Uso indicado |
|---|---|---|
| API key | Chave secreta enviada em cabeçalho (`X-API-Key`) | Integrações servidor a servidor simples, identificação de aplicações |
| HTTP Basic | Usuário e senha em Base64 no cabeçalho `Authorization` (sempre com HTTPS) | Ferramentas internas e legadas |
| Sessão com cookie | O servidor guarda a sessão e o navegador envia um cookie `HttpOnly` | Aplicações web tradicionais no mesmo domínio |
| Bearer token (JWT ou opaco) | Token de acesso no cabeçalho `Authorization: Bearer` | APIs, SPAs, aplicativos móveis, microsserviços |
| OAuth 2.0 | Delegação de acesso por um servidor de autorização | Acesso de aplicações a recursos de usuários e entre serviços |
| OpenID Connect | Camada de identidade sobre OAuth 2.0 | Login único (SSO), "Entrar com Google/Microsoft" |
| mTLS | Cliente e servidor apresentam certificados | Comunicação entre serviços, APIs bancárias e de open finance |
| HMAC de requisição | Assinatura da requisição com segredo compartilhado | Webhooks, APIs da AWS (Signature V4) |

### OAuth 2.0

OAuth 2.0 (RFC 6749) é um framework de autorização que permite a uma aplicação acessar recursos em nome de um usuário sem conhecer a senha dele. Papéis: dono do recurso (o usuário), cliente (a aplicação), servidor de autorização (emite tokens: Keycloak, Auth0, Okta, Microsoft Entra ID, Amazon Cognito, Google) e servidor de recursos (a API).

| Fluxo (grant) | Quando usar |
|---|---|
| Authorization Code com PKCE | Aplicações web, SPAs e aplicativos móveis com usuário; é o fluxo recomendado |
| Client Credentials | Comunicação entre serviços, sem usuário |
| Device Authorization | Dispositivos sem teclado (TVs, CLIs) |
| Refresh Token | Obter novo access token sem pedir login de novo |
| Implicit e Resource Owner Password | Obsoletos; não use (desaconselhados pelo OAuth 2.0 Security Best Current Practice e removidos no OAuth 2.1) |

No fluxo Authorization Code com PKCE: a aplicação redireciona o usuário ao servidor de autorização com um `code_challenge`; o usuário faz login e consente; o servidor devolve um código de autorização à aplicação; a aplicação troca o código (e o `code_verifier`) por um access token e, opcionalmente, um refresh token. Escopos (`scope=pedidos:ler pedidos:escrever`) limitam o que o token permite.

### OpenID Connect

OpenID Connect (OIDC) acrescenta autenticação ao OAuth 2.0: além do access token, o servidor emite um ID token (um JWT com informações do usuário, como `sub`, `email` e `name`) e oferece o endpoint `userinfo` e a descoberta automática de configuração (`/.well-known/openid-configuration`). É a base do login único (SSO) moderno.

### JWT (JSON Web Token)

Um JWT (RFC 7519) é um token compacto com três partes em Base64URL separadas por ponto: cabeçalho (algoritmo e tipo), payload (claims) e assinatura. Claims registradas: `iss` (emissor), `sub` (sujeito, o usuário), `aud` (audiência, a API destinatária), `exp` (expiração), `nbf` (não antes de), `iat` (emitido em) e `jti` (identificador único).

```text JWT decodificado
Cabeçalho: {"alg": "RS256", "typ": "JWT", "kid": "chave-2026-01"}
Payload:   {"iss": "https://auth.exemplo.com", "sub": "usuario-7", "aud": "api-pedidos",
            "scope": "pedidos:ler", "iat": 1796830000, "exp": 1796830900}
Assinatura: RSASSA-PKCS1-v1_5 com SHA-256 sobre cabeçalho.payload
```

Cuidados com JWT:

- O payload é apenas codificado, não criptografado: qualquer pessoa lê o conteúdo. Não coloque dados sensíveis.
- Sempre valide a assinatura, o algoritmo esperado (nunca aceite `alg: none`), `exp`, `iss` e `aud`.
- Prefira algoritmos assimétricos (RS256, ES256, EdDSA) quando quem valida é diferente de quem emite; as chaves públicas ficam em um endpoint JWKS.
- Use access tokens de vida curta (minutos) e refresh tokens com rotação.
- JWT não pode ser revogado antes de expirar sem estrutura extra (lista de bloqueio ou tokens opacos com introspecção).
- No navegador, guardar tokens em `localStorage` os expõe a XSS; uma alternativa é o padrão BFF (Backend for Frontend) com cookie `HttpOnly`, `Secure` e `SameSite`.

### Autorização

Modelos de autorização: RBAC (Role-Based Access Control, por papéis como admin, gerente, leitor), ABAC (Attribute-Based, por atributos do usuário, do recurso e do contexto), ReBAC (por relacionamentos, como no Google Zanzibar e no OpenFGA) e escopos OAuth. Verifique a autorização em todo acesso a recurso, inclusive se o objeto pertence ao usuário: a falha de autorização em nível de objeto (BOLA, acessar `/pedidos/43` sendo dono só do pedido 42) é o risco número 1 do OWASP API Security Top 10. Engines de política como Open Policy Agent (OPA) e Cedar centralizam regras.

### CORS

CORS (Cross-Origin Resource Sharing) é o mecanismo pelo qual um servidor autoriza páginas de outras origens (combinação de esquema, domínio e porta) a chamar sua API no navegador. Para requisições "não simples" (métodos como `PUT` e `DELETE`, cabeçalhos como `Authorization` ou `Content-Type: application/json`), o navegador envia antes uma requisição `OPTIONS` (preflight) e só prossegue se a resposta autorizar a origem, o método e os cabeçalhos. CORS é aplicado pelo navegador; não protege a API de chamadas feitas por servidores ou ferramentas como curl. Nunca combine `Access-Control-Allow-Origin: *` com credenciais; liste as origens permitidas.

### Rate limiting

Rate limiting limita quantas requisições um cliente pode fazer em um período, protegendo contra abuso, ataques de força bruta e sobrecarga. Algoritmos: janela fixa, janela deslizante, token bucket (um balde enche de fichas a uma taxa fixa e cada requisição consome uma, permitindo rajadas controladas) e leaky bucket. Responda `429 Too Many Requests` com `Retry-After`. Implementação em API gateways, proxies (NGINX), middlewares ou com Redis para contadores compartilhados.

## Documentação de APIs: OpenAPI e Swagger

A OpenAPI Specification (OAS), antes chamada Swagger, é o padrão para descrever APIs HTTP em YAML ou JSON: caminhos, métodos, parâmetros, corpos, respostas, esquemas (JSON Schema), exemplos e esquemas de segurança. As versões atuais são a 3.1 e a 3.2. Swagger hoje é o nome das ferramentas da SmartBear em torno da especificação: Swagger UI (documentação interativa), Swagger Editor e Swagger Codegen. Outras ferramentas: Redoc, Scalar, Stoplight, OpenAPI Generator (gera SDKs e stubs de servidor) e Spectral (linter de especificações).

```yaml
openapi: 3.1.0
info:
  title: API de Pedidos
  version: 1.0.0
paths:
  /pedidos/{id}:
    get:
      summary: Busca um pedido
      parameters:
        - name: id
          in: path
          required: true
          schema: { type: integer }
      responses:
        "200":
          description: Pedido encontrado
          content:
            application/json:
              schema: { $ref: "#/components/schemas/Pedido" }
        "404":
          description: Pedido não encontrado
      security:
        - bearerAuth: []
components:
  schemas:
    Pedido:
      type: object
      required: [id, status, total]
      properties:
        id: { type: integer }
        status: { type: string, enum: [criado, pago, enviado, entregue, cancelado] }
        total: { type: number, format: decimal }
  securitySchemes:
    bearerAuth: { type: http, scheme: bearer, bearerFormat: JWT }
```

Há duas abordagens: design-first (escrever a especificação antes e gerar código e mocks a partir dela) e code-first (gerar a especificação a partir do código, como fazem FastAPI, Springdoc, Swashbuckle e o `AddOpenApi` do ASP.NET Core, e NestJS).

## GraphQL

GraphQL é uma linguagem de consulta para APIs criada pelo Facebook (2012, aberta em 2015) e hoje mantida pela GraphQL Foundation. Em vez de vários endpoints, há um único endpoint (normalmente `POST /graphql`) e um esquema tipado; o cliente pede exatamente os campos de que precisa, evitando excesso (overfetching) e falta (underfetching) de dados.

```graphql
type Cliente {
  id: ID!
  nome: String!
  pedidos(ultimos: Int = 5): [Pedido!]!
}

type Pedido {
  id: ID!
  status: String!
  total: Float!
}

type Query {
  cliente(id: ID!): Cliente
}

type Mutation {
  criarPedido(clienteId: ID!, itens: [ItemInput!]!): Pedido!
}

input ItemInput {
  sku: String!
  quantidade: Int!
}

query PainelDoCliente {
  cliente(id: "7") {
    nome
    pedidos(ultimos: 3) {
      id
      status
      total
    }
  }
}
```

Conceitos de GraphQL: esquema (SDL), tipos, `Query` (leitura), `Mutation` (escrita), `Subscription` (eventos em tempo real, normalmente via WebSocket), resolvers (funções que buscam cada campo), variáveis, fragmentos, introspecção e diretivas. Desafios: o problema N+1 nos resolvers (resolvido com DataLoader, que agrupa e faz cache de buscas), cache HTTP mais difícil (tudo é `POST` no mesmo endpoint; usa-se persisted queries), proteção contra consultas muito caras (limite de profundidade e de complexidade) e autorização por campo. Ferramentas: Apollo Server e Client, GraphQL Yoga, Hot Chocolate (.NET), Spring for GraphQL, Strawberry e Graphene (Python), Relay, urql e Apollo Federation para compor vários serviços em um grafo único.

## gRPC

gRPC é um framework de RPC (Remote Procedure Call) de alto desempenho criado pelo Google (2015), mantido pela CNCF. Usa Protocol Buffers (protobuf) como linguagem de definição de interface e formato binário compacto, e HTTP/2 como transporte. A partir do arquivo `.proto`, o compilador `protoc` gera código cliente e servidor em várias linguagens.

```protobuf
syntax = "proto3";

package estoque.v1;

service EstoqueService {
  rpc ConsultarSaldo (SaldoRequest) returns (SaldoResponse);
  rpc AcompanharMovimentos (SaldoRequest) returns (stream Movimento);
}

message SaldoRequest {
  string sku = 1;
}

message SaldoResponse {
  string sku = 1;
  int32 quantidade = 2;
}

message Movimento {
  string sku = 1;
  int32 delta = 2;
  int64 instante_epoch_ms = 3;
}
```

Tipos de chamada gRPC: unária (uma requisição, uma resposta), streaming do servidor, streaming do cliente e streaming bidirecional. Vantagens: contrato forte, mensagens menores e mais rápidas que JSON, streaming nativo, prazos (deadlines) e cancelamento. Limitações: navegadores não falam gRPC diretamente (usa-se gRPC-Web ou Connect), as mensagens binárias não são legíveis sem ferramentas, e é preciso cuidado com a evolução dos números de campo (nunca reutilize números de campos removidos). É muito usado na comunicação interna entre microsserviços.

## WebSockets, SSE, webhooks e SOAP

- **WebSocket (RFC 6455):** conexão bidirecional e persistente iniciada por um upgrade HTTP (`101 Switching Protocols`), ideal para chat, jogos, colaboração em tempo real e cotações. Bibliotecas: Socket.IO, SignalR, ws, Phoenix Channels.
- **Server-Sent Events (SSE):** o servidor envia um fluxo de eventos de texto ao cliente por uma resposta HTTP longa (`Content-Type: text/event-stream`), com reconexão automática no navegador (`EventSource`). É unidirecional e simples; é como APIs de modelos de linguagem transmitem respostas token a token, e como o Nexo transmite as respostas.
- **Long polling:** o cliente faz uma requisição que o servidor segura até haver novidade; alternativa antiga ao WebSocket.
- **Webhook:** o servidor de origem faz uma requisição HTTP (normalmente `POST`) para uma URL cadastrada pelo cliente quando acontece um evento (pagamento aprovado, push no repositório). Boas práticas: assinar o corpo com HMAC (o receptor confere a assinatura com o segredo compartilhado), incluir carimbo de tempo para evitar replay, responder rápido com 2xx e processar de forma assíncrona, tratar repetições e duplicatas de forma idempotente.
- **SOAP:** protocolo baseado em XML com envelope, cabeçalho e corpo, contrato descrito em WSDL e padrões WS-* (WS-Security, WS-ReliableMessaging). Ainda comum em sistemas bancários, governamentais e corporativos legados, como alguns serviços de nota fiscal eletrônica.

### Comparação entre estilos de API

| Aspecto | REST | GraphQL | gRPC | WebSocket |
|---|---|---|---|---|
| Transporte | HTTP/1.1, 2 ou 3 | HTTP (normalmente um endpoint) | HTTP/2 | TCP após upgrade HTTP |
| Formato | JSON (normalmente) | JSON | Protobuf binário | Livre (JSON, binário) |
| Contrato | OpenAPI (opcional) | Esquema obrigatório | `.proto` obrigatório | Nenhum padrão |
| Cache HTTP | Natural | Difícil | Não | Não |
| Tempo real | Não (usar SSE ou webhooks) | Subscriptions | Streaming | Sim, bidirecional |
| Melhor para | APIs públicas, CRUD, web | Front-ends com necessidades variadas de dados | Comunicação interna de alto desempenho | Interação em tempo real |

## API gateway e gerenciamento de APIs

Um API gateway é o ponto de entrada único para as APIs: faz roteamento, autenticação e validação de tokens, rate limiting, transformação de requisições, terminação TLS, cache, logs e métricas. Exemplos: Amazon API Gateway, Azure API Management, Google Apigee, Kong (a mesma empresa do Insomnia), Tyk, KrakenD, Traefik, NGINX e Envoy. O padrão BFF (Backend for Frontend) cria um back-end específico para cada tipo de cliente (web, mobile) que agrega e adapta chamadas a serviços internos.

## Ferramentas para testar e explorar APIs

### Insomnia

Insomnia é um cliente de APIs multiplataforma de código aberto mantido pela Kong. Permite montar e enviar requisições REST, GraphQL, gRPC, WebSocket e SSE; organizar requisições em coleções e pastas; usar ambientes e variáveis (URL base, tokens) com encadeamento de respostas; configurar autenticações (Bearer, Basic, OAuth 2.0, API key, AWS IAM); desenhar e editar especificações OpenAPI com pré-visualização e linting; criar testes e scripts antes e depois das requisições; gerar código da requisição em várias linguagens (curl, Python, JavaScript); simular APIs com mocks; e rodar coleções e testes na linha de comando com a CLI Inso, útil em pipelines de CI. O Insomnia é distribuído sob licença MIT e oferece três formas de guardar projetos: Local Vault (tudo fica só no computador), Git Sync (coleções e especificações versionadas em qualquer repositório Git) e Cloud Sync (colaboração na nuvem da Kong, com criptografia de ponta a ponta opcional). O Scratch Pad permite usar o aplicativo sem conta, e ambientes privados mantêm variáveis sensíveis sempre no computador local.

### Postman

Postman é a plataforma de APIs mais difundida: coleções, ambientes, variáveis, scripts de pré-requisição e de testes em JavaScript (`pm.test`, `pm.expect`), runner de coleções, monitores agendados, servidores mock, documentação publicada, workspaces de equipe e a CLI Newman (e o Postman CLI) para executar coleções no CI. Suporta REST, GraphQL, gRPC, WebSocket, Socket.IO e MQTT.

### Outras ferramentas

- **curl:** cliente HTTP de linha de comando presente em quase todo sistema.
- **HTTPie:** cliente de linha de comando com sintaxe amigável e saída colorida (`http POST api.exemplo.com/itens nome=Teclado`).
- **Bruno:** cliente de APIs de código aberto que guarda as coleções como arquivos de texto no próprio repositório Git.
- **Hoppscotch:** cliente de APIs de código aberto que roda no navegador.
- **Thunder Client e REST Client:** extensões do VS Code; o REST Client executa arquivos `.http`, também suportados nativamente pelo IntelliJ e pelo Visual Studio.
- **Swagger UI e Scalar:** testar a API a partir da documentação OpenAPI.
- **k6, JMeter, Gatling, Locust:** testes de carga de APIs.
- **WireMock, Mockoon, Prism:** simulação (mock) de APIs.
- **Pact:** testes de contrato entre consumidor e provedor.
- **mitmproxy, Charles, Fiddler:** inspeção de tráfego HTTP(S).

```bash
curl -i https://api.exemplo.com/v1/pedidos?status=pago \
  -H "Authorization: Bearer $TOKEN" \
  -H "Accept: application/json"

curl -X POST https://api.exemplo.com/v1/pedidos \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Idempotency-Key: $(uuidgen)" \
  -d '{"clienteId": 7, "itens": [{"sku": "TEC-01", "quantidade": 1}]}' \
  --fail-with-body --max-time 10

curl -s https://api.exemplo.com/v1/pedidos/1042 -H "Authorization: Bearer $TOKEN" | jq '.status'
```

Opções úteis do curl: `-i` (mostra cabeçalhos da resposta), `-v` (modo detalhado), `-X` (método), `-H` (cabeçalho), `-d` ou `--data` (corpo), `--json` (envia JSON e ajusta cabeçalhos, nas versões recentes), `-F` (formulário multipart e upload), `-u usuario:senha` (Basic), `-o` (salva em arquivo), `-L` (segue redirecionamentos), `-s` (silencioso), `--fail` (código de saída de erro em respostas 4xx e 5xx), `--max-time` (tempo limite). No PowerShell, `curl` pode ser um apelido de `Invoke-WebRequest`; use `curl.exe` para chamar o curl real.

## Perguntas frequentes sobre APIs

### Qual a diferença entre API REST e API RESTful?

REST é o estilo arquitetural definido por Roy Fielding, com seis restrições (cliente-servidor, sem estado, cache, interface uniforme, sistema em camadas e código sob demanda opcional). RESTful é o adjetivo para a API que segue esses princípios na prática. No mercado os termos são usados como sinônimos; tecnicamente, uma API só é plenamente RESTful se respeitar todas as restrições, inclusive hipermídia (HATEOAS), o nível 3 de Richardson.

### Qual a diferença entre PUT e PATCH?

`PUT` substitui o recurso inteiro pela representação enviada e é idempotente. `PATCH` altera apenas os campos enviados. Se um `PUT` omitir um campo, esse campo deve ficar vazio ou com o valor padrão; em um `PATCH`, o campo omitido não muda.

### Qual a diferença entre 401 e 403?

`401 Unauthorized` significa que o cliente não se autenticou ou a credencial é inválida ou expirou: ele precisa se identificar. `403 Forbidden` significa que o cliente está autenticado, mas não tem permissão para aquela ação ou recurso.

### Qual a diferença entre 400 e 422?

`400 Bad Request` indica uma requisição malformada que o servidor nem consegue interpretar, como JSON com sintaxe inválida. `422 Unprocessable Content` indica que a requisição foi entendida, mas os dados violam regras de validação, como e-mail inválido ou quantidade negativa.

### O que é idempotência em APIs?

É a propriedade de uma operação produzir o mesmo efeito no servidor quando repetida várias vezes. `GET`, `PUT` e `DELETE` são idempotentes; `POST` não é. Para tornar a criação segura contra repetições, usa-se uma chave de idempotência enviada pelo cliente.

### JWT é seguro?

JWT é seguro quando usado corretamente: assinatura validada com algoritmo fixo e forte, verificação de expiração, emissor e audiência, vida curta, transporte só por HTTPS e nenhum dado sensível no payload, que pode ser lido por qualquer pessoa. Os problemas mais comuns são aceitar o algoritmo `none`, usar segredos fracos em HS256 e tokens de vida longa sem possibilidade de revogação.

### Quando usar GraphQL em vez de REST?

GraphQL compensa quando há muitos clientes com necessidades diferentes de dados (web, mobile, parceiros), telas que agregam dados de vários recursos e equipes de front-end que querem autonomia. REST é mais simples, aproveita o cache HTTP e é o padrão para APIs públicas e CRUD.

### Para que serve o Insomnia?

O Insomnia é um cliente de APIs usado para montar, enviar e depurar requisições REST, GraphQL, gRPC e WebSocket, organizar coleções com ambientes e variáveis, configurar autenticação, desenhar especificações OpenAPI, criar mocks e testes e executá-los no CI com a CLI Inso. É uma alternativa ao Postman.

### O que é OpenAPI e qual a diferença para Swagger?

OpenAPI é a especificação padrão para descrever APIs HTTP em YAML ou JSON. Swagger era o nome original da especificação até a versão 2.0 e hoje designa um conjunto de ferramentas que trabalham com OpenAPI, como o Swagger UI, que mostra a documentação interativa.
