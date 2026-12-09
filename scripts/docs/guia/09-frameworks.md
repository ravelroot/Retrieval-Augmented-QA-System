# Frameworks e bibliotecas
> Node.js, React, Next.js, Angular, Vue, Spring Boot, ASP.NET Core, Django, FastAPI, Laravel, Flutter e as ferramentas que os acompanham: ORMs, bundlers, gerenciamento de estado e estilos.

## Biblioteca, framework e runtime

Uma biblioteca é um conjunto de funções que o seu código chama quando precisa (React, Lodash, requests). Um framework define a estrutura da aplicação e chama o seu código nos pontos certos, princípio chamado inversão de controle ("não nos chame, nós chamamos você"): Spring Boot, Django, Angular, ASP.NET Core. Um runtime é o ambiente que executa o código: Node.js, Deno e Bun executam JavaScript fora do navegador; a JVM executa bytecode Java; o CLR executa .NET.

### Diferença entre linguagem de programação, framework e biblioteca

Uma linguagem de programação é a forma de escrever o programa: define a sintaxe, os tipos, as regras e o que cada instrução significa (Java, Python, JavaScript, C#). Um framework é um conjunto de código pronto, escrito em uma linguagem, que dá a estrutura de um tipo de aplicação e já resolve tarefas repetitivas como rotas, acesso a banco, autenticação e testes: Spring Boot é um framework escrito em Java, Django e FastAPI são frameworks escritos em Python, Angular e Next.js são frameworks escritos em TypeScript e JavaScript. Uma biblioteca também é código pronto, mas resolve um problema específico e é chamada pelo seu código quando você precisa (React, NumPy, Lodash). Em resumo: a linguagem é o idioma, a biblioteca é uma ferramenta que você usa quando quer, e o framework é a estrutura da casa, que define onde cada parte do seu código entra.

| Aspecto | Linguagem de programação | Framework | Biblioteca |
|---|---|---|---|
| O que é | Regras de escrita e significado de um programa | Estrutura pronta para um tipo de aplicação | Conjunto de funções para um problema específico |
| Quem controla o fluxo | O seu código | O framework chama o seu código (inversão de controle) | O seu código chama a biblioteca |
| Exemplos | Java, Python, C#, JavaScript, Go | Spring Boot, Django, Angular, ASP.NET Core, Laravel | React, NumPy, requests, Lodash |
| Dá para usar sem a outra? | Sim | Não: todo framework é escrito em uma linguagem | Não: toda biblioteca é escrita em uma linguagem |
| Troca | Mudar de linguagem é reescrever o sistema | Mudar de framework exige reorganizar boa parte do código | Trocar uma biblioteca costuma afetar só onde ela é usada |

## Node.js

### O que é o Node.js

Node.js é um runtime de JavaScript fora do navegador, criado por Ryan Dahl em 2009, construído sobre o motor V8 do Google e a biblioteca libuv (event loop e I/O assíncrono). O modelo do Node.js é uma thread principal com I/O não bloqueante: enquanto uma requisição espera o banco de dados, a mesma thread atende outras. Isso torna o Node.js eficiente para APIs, servidores de tempo real, proxies e ferramentas de linha de comando, e menos indicado para processamento pesado de CPU na thread principal (para isso há `worker_threads` ou serviços separados).

Versões pares do Node.js entram em LTS (Long-Term Support) em outubro e recebem suporte por cerca de 30 meses; versões ímpares são de curta duração. Em produção, use sempre uma versão LTS ativa.

### Módulos nativos do Node.js

`node:fs` e `node:fs/promises` (arquivos), `node:path`, `node:http` e `node:https`, `node:events` (EventEmitter), `node:stream` (fluxos de dados com backpressure), `node:crypto`, `node:child_process`, `node:worker_threads`, `node:cluster` (vários processos compartilhando a mesma porta), `node:os`, `node:url`, `node:test` (test runner nativo) e `node:util`. O Node.js moderno também tem `fetch`, `WebSocket` cliente, `AbortController`, carregamento de `.env` com `--env-file` e modo de observação com `--watch`.

### Express

Express é o framework web minimalista mais conhecido do Node.js. Ele organiza a aplicação em rotas e middlewares: funções `(req, res, next)` executadas em sequência para cada requisição.

```javascript
import express from "express";

const app = express();
app.use(express.json());

const tarefas = new Map();
let proximoId = 1;

app.get("/tarefas", (req, res) => {
  res.json([...tarefas.values()]);
});

app.post("/tarefas", (req, res) => {
  const { titulo } = req.body ?? {};
  if (typeof titulo !== "string" || !titulo.trim()) {
    return res.status(422).json({ erro: "titulo é obrigatório" });
  }
  const tarefa = { id: proximoId++, titulo: titulo.trim(), feita: false };
  tarefas.set(tarefa.id, tarefa);
  res.status(201).location(`/tarefas/${tarefa.id}`).json(tarefa);
});

app.use((err, req, res, next) => {
  console.error(err);
  res.status(500).json({ erro: "erro interno" });
});

app.listen(3000, () => console.log("API em http://localhost:3000"));
```

Middlewares comuns no Express: `helmet` (cabeçalhos de segurança), `cors`, `express-rate-limit`, `morgan` ou `pino-http` (logs), `compression`, `cookie-parser`. O Express 5 trata automaticamente rejeições de Promises em handlers assíncronos.

### NestJS

NestJS é um framework para Node.js em TypeScript inspirado na arquitetura do Angular e do Spring: módulos (`@Module`), controladores (`@Controller`, `@Get`, `@Post`), provedores e serviços (`@Injectable`) com injeção de dependência, pipes (validação e transformação, com class-validator), guards (autorização), interceptors (logs, cache, transformação de respostas) e filtros de exceção. Integra-se com TypeORM, Prisma, Mongoose, GraphQL, WebSockets, microsserviços (Kafka, RabbitMQ, gRPC, NATS) e gera documentação Swagger. É indicado para back-ends grandes com equipes que querem estrutura padronizada.

### Fastify, Hono e outros

Fastify é um framework focado em desempenho, com validação e serialização por JSON Schema, sistema de plugins encapsulados e logs com Pino. Hono é um framework leve baseado nos padrões Web (Request e Response) que roda em Node.js, Deno, Bun, Cloudflare Workers e funções de borda. Koa, criado pela equipe original do Express, usa middlewares baseados em `async/await`.

### Deno e Bun

Deno (também de Ryan Dahl) é um runtime seguro por padrão (sem acesso a rede, arquivos ou variáveis de ambiente sem permissão explícita), com suporte nativo a TypeScript, formatador, linter e test runner embutidos e compatibilidade com pacotes npm. Bun é um runtime escrito em Zig, sobre o JavaScriptCore, que reúne runtime, gerenciador de pacotes, bundler e test runner com foco em velocidade e compatibilidade com Node.js.

## React

### O que é o React

React é uma biblioteca JavaScript para construir interfaces de usuário, criada no Facebook (Meta) e lançada como código aberto em 2013. Ela é declarativa (você descreve como a interface deve ser para cada estado e o React atualiza a tela) e baseada em componentes (funções que recebem props e retornam elementos JSX). O React cuida só da camada de visualização; roteamento, busca de dados e estado global vêm de outras bibliotecas ou de frameworks como Next.js e React Router. O React Native usa o mesmo modelo para aplicativos móveis nativos.

### Componentes, JSX e props

```tsx
import { useEffect, useMemo, useState } from "react";

type Produto = { id: number; nome: string; preco: number };

function ItemProduto({ produto, onAdicionar }: { produto: Produto; onAdicionar: (p: Produto) => void }) {
  return (
    <li>
      {produto.nome} — R$ {produto.preco.toFixed(2)}
      <button onClick={() => onAdicionar(produto)}>Adicionar</button>
    </li>
  );
}

export function Catalogo() {
  const [produtos, setProdutos] = useState<Produto[]>([]);
  const [carrinho, setCarrinho] = useState<Produto[]>([]);
  const [busca, setBusca] = useState("");
  const [erro, setErro] = useState<string | null>(null);

  useEffect(() => {
    const controle = new AbortController();
    fetch("/api/produtos", { signal: controle.signal })
      .then((r) => (r.ok ? r.json() : Promise.reject(new Error(`HTTP ${r.status}`))))
      .then(setProdutos)
      .catch((e) => e.name !== "AbortError" && setErro(e.message));
    return () => controle.abort();
  }, []);

  const filtrados = useMemo(
    () => produtos.filter((p) => p.nome.toLowerCase().includes(busca.toLowerCase())),
    [produtos, busca],
  );
  const total = carrinho.reduce((s, p) => s + p.preco, 0);

  if (erro) return <p role="alert">Não foi possível carregar: {erro}</p>;
  return (
    <section>
      <input value={busca} onChange={(e) => setBusca(e.target.value)} placeholder="Buscar" />
      <ul>
        {filtrados.map((p) => (
          <ItemProduto key={p.id} produto={p} onAdicionar={(item) => setCarrinho((c) => [...c, item])} />
        ))}
      </ul>
      <p>
        {carrinho.length} itens, total R$ {total.toFixed(2)}
      </p>
    </section>
  );
}
```

JSX é uma extensão de sintaxe que mistura marcação e JavaScript; é transformado em chamadas de função pelo compilador. Regras do JSX: um elemento raiz por retorno (ou um fragmento `<>...</>`), `className` em vez de `class`, `htmlFor` em vez de `for`, expressões entre chaves `{}`, eventos em camelCase (`onClick`). Props são os parâmetros do componente e são somente leitura. A prop `key` em listas deve ser estável e única entre irmãos (use o id, não o índice), para o React identificar quais itens mudaram.

### Hooks do React

| Hook | Para que serve |
|---|---|
| `useState` | Estado local do componente; a atualização provoca nova renderização |
| `useEffect` | Sincronizar com sistemas externos (assinaturas, timers, APIs do navegador); executa após a renderização; a função retornada faz a limpeza |
| `useContext` | Ler um contexto (dados compartilhados sem passar props manualmente) |
| `useReducer` | Estado com lógica complexa, no estilo Redux |
| `useRef` | Valor mutável que não causa renderização; acesso a elementos do DOM |
| `useMemo` | Memorizar o resultado de um cálculo caro |
| `useCallback` | Memorizar uma função entre renderizações |
| `useId` | Gerar ids estáveis para acessibilidade |
| `useTransition` e `useDeferredValue` | Marcar atualizações como não urgentes |
| `use` (React 19) | Ler Promises e contextos, integrado ao Suspense |
| `useActionState`, `useOptimistic`, `useFormStatus` (React 19) | Formulários, ações e atualizações otimistas |

Regras dos hooks: chame hooks somente no nível superior do componente (nunca dentro de condições ou laços) e somente em componentes ou em hooks personalizados (funções cujo nome começa com `use`). O plugin `eslint-plugin-react-hooks` verifica essas regras e as dependências do `useEffect`.

### Renderização e reconciliação

Quando o estado muda, o React chama o componente de novo e compara a nova árvore de elementos com a anterior (reconciliação) para aplicar no DOM apenas as diferenças. O "Virtual DOM" é essa representação em memória da interface. Um componente renderiza de novo quando seu estado muda, quando o componente pai renderiza ou quando um contexto que ele usa muda. O React Compiler (versão estável lançada em 2025) aplica memorização automaticamente durante o build, reduzindo a necessidade de `useMemo`, `useCallback` e `React.memo`. O Strict Mode, em desenvolvimento, executa efeitos duas vezes para revelar efeitos sem limpeza adequada.

### Estado, dados do servidor e formulários

- Estado local: `useState` e `useReducer`.
- Estado compartilhado simples: Context API (cuidado: toda mudança renderiza os consumidores).
- Estado global de cliente: Zustand, Redux Toolkit, Jotai, MobX.
- Estado do servidor (dados de APIs, com cache, revalidação e retentativas): TanStack Query (React Query), SWR, RTK Query.
- Formulários: React Hook Form com validação por Zod; ações de formulário do React 19.
- Roteamento: React Router, TanStack Router.
- Interface: componentes do shadcn/ui (sobre Radix UI), MUI, Chakra UI, Ant Design, Mantine.

### React Server Components

React Server Components (RSC) são componentes que rodam apenas no servidor: podem acessar banco de dados e arquivos diretamente e não enviam seu código JavaScript para o navegador. Componentes interativos são marcados com a diretiva `"use client"`. Server Actions (`"use server"`) são funções do servidor chamadas a partir do cliente, normalmente por formulários. RSC é usado principalmente por meio de frameworks como o Next.js (App Router).

### Como criar um projeto React

O Create React App foi descontinuado em 2025. A documentação oficial do React recomenda começar com um framework (Next.js, React Router no modo framework, Expo para mobile) ou, para aplicações só de cliente, com Vite: `npm create vite@latest meu-app -- --template react-ts`.

## Next.js

Next.js é o framework React da Vercel para aplicações completas. Recursos principais:

- **App Router (pasta `app/`):** roteamento por pastas, com `page.tsx` (página), `layout.tsx` (layout compartilhado), `loading.tsx` (estado de carregamento com Suspense), `error.tsx` (limite de erro), `not-found.tsx` e `route.ts` (endpoints de API, os Route Handlers).
- **Estratégias de renderização:** renderização no servidor por requisição (SSR, dinâmica), geração estática no build (SSG), regeneração estática incremental (ISR, revalidação por tempo ou sob demanda), renderização no cliente (CSR) e streaming.
- **Server Components por padrão**, Server Actions para mutações, cache de dados e de rotas.
- **Middleware** (executado antes das rotas, para redirecionamentos e autenticação), otimização de imagens (`next/image`), fontes (`next/font`) e metadados para SEO.
- **Rotas dinâmicas:** pastas com colchetes (`app/produtos/[id]/page.tsx`).
- **Turbopack:** bundler em Rust usado no desenvolvimento e no build das versões recentes.
- **Deploy:** Vercel, ou qualquer ambiente Node.js e container com `output: "standalone"`.

| Sigla | Significado | Quando o HTML é gerado | Uso |
|---|---|---|---|
| CSR | Client-Side Rendering | No navegador, pelo JavaScript | Painéis internos, áreas logadas |
| SSR | Server-Side Rendering | No servidor, a cada requisição | Conteúdo personalizado ou que muda sempre |
| SSG | Static Site Generation | No build | Blogs, documentação, páginas institucionais |
| ISR | Incremental Static Regeneration | No build e regenerado depois | Catálogos e conteúdo que muda de vez em quando |

Hidratação (hydration) é o processo em que o JavaScript no navegador assume o HTML gerado no servidor, ligando os eventos. Um erro de hidratação acontece quando o HTML do servidor difere do que o cliente renderiza (por exemplo, usando data/hora ou `Math.random` na renderização).

## Vue.js e Nuxt

Vue.js foi criado por Evan You (2014) e é um framework progressivo: pode ser adotado em parte de uma página ou em uma aplicação inteira. Usa componentes de arquivo único (`.vue`) com blocos `<template>`, `<script setup>` e `<style scoped>`. Reatividade com `ref` e `reactive`, valores computados com `computed`, efeitos com `watch` e `watchEffect`. A Composition API (`<script setup>`) é a forma recomendada; a Options API (`data`, `methods`, `computed`) continua suportada. Diretivas: `v-if`, `v-for`, `v-bind` (`:`), `v-on` (`@`), `v-model` (ligação bidirecional). Ecossistema: Vue Router, Pinia (estado global, sucessor do Vuex), Vite (criado pelo mesmo autor), Vitest. Nuxt é o meta-framework do Vue, equivalente ao Next.js, com SSR, SSG, rotas por arquivos e rotas de servidor (Nitro).

```vue
<script setup lang="ts">
import { computed, ref } from "vue";

const itens = ref<string[]>([]);
const novo = ref("");
const total = computed(() => itens.value.length);

function adicionar() {
  if (novo.value.trim()) {
    itens.value.push(novo.value.trim());
    novo.value = "";
  }
}
</script>

<template>
  <form @submit.prevent="adicionar">
    <input v-model="novo" placeholder="Nova tarefa" />
    <button type="submit">Adicionar</button>
  </form>
  <p>{{ total }} tarefas</p>
  <ul>
    <li v-for="(item, i) in itens" :key="i">{{ item }}</li>
  </ul>
</template>
```

## Angular

Angular é o framework completo do Google para aplicações web em TypeScript (reescrita total do antigo AngularJS a partir de 2016). Traz tudo integrado: roteamento, formulários (template-driven e reativos), cliente HTTP, injeção de dependência hierárquica, testes, internacionalização e a CLI (`ng new`, `ng generate component`, `ng serve`, `ng build`, `ng test`). Componentes standalone (sem NgModules) são o padrão nas versões recentes. Signals (`signal`, `computed`, `effect`) são o modelo de reatividade moderno e permitem aplicações sem Zone.js (zoneless). A nova sintaxe de controle de fluxo nos templates usa `@if`, `@for` (com `track`), `@switch` e `@defer` (carregamento adiado). RxJS (Observables) continua usado para fluxos assíncronos e no `HttpClient`. Angular é popular em sistemas corporativos grandes por sua estrutura opinativa. O Google lança uma versão principal a cada seis meses.

## Svelte, SolidJS e outros

Svelte compila os componentes para JavaScript que atualiza o DOM diretamente, sem Virtual DOM; o Svelte 5 introduziu as runes (`$state`, `$derived`, `$effect`) para reatividade. SvelteKit é o seu meta-framework. SolidJS usa reatividade fina com signals e sintaxe JSX. Astro gera sites focados em conteúdo com arquitetura de ilhas (só as partes interativas carregam JavaScript) e aceita componentes de React, Vue e Svelte. Qwik usa resumabilidade para evitar a hidratação. htmx adiciona interatividade com atributos HTML que fazem requisições e trocam trechos da página, retornando HTML do servidor.

## Spring Boot

Spring Boot é o framework mais usado para back-ends em Java e Kotlin. Ele é construído sobre o Spring Framework (injeção de dependência e inversão de controle) e acrescenta autoconfiguração, servidor embutido (Tomcat, Jetty ou Undertow), starters (dependências agrupadas, como `spring-boot-starter-web`, `spring-boot-starter-data-jpa`, `spring-boot-starter-security`) e o Actuator (endpoints de saúde, métricas e informações). O projeto é gerado no Spring Initializr (start.spring.io). O Spring Boot 3 exige Java 17+ e usa Jakarta EE (`jakarta.*` no lugar de `javax.*`); o Spring Boot 4 foi lançado em novembro de 2025 sobre o Spring Framework 7.

```java
@RestController
@RequestMapping("/api/clientes")
class ClienteController {

    private final ClienteService service;

    ClienteController(ClienteService service) {
        this.service = service;
    }

    @GetMapping("/{id}")
    ResponseEntity<ClienteDto> buscar(@PathVariable Long id) {
        return service.buscar(id).map(ResponseEntity::ok).orElse(ResponseEntity.notFound().build());
    }

    @PostMapping
    ResponseEntity<ClienteDto> criar(@Valid @RequestBody NovoCliente dados, UriComponentsBuilder uri) {
        ClienteDto criado = service.criar(dados);
        return ResponseEntity.created(uri.path("/api/clientes/{id}").build(criado.id())).body(criado);
    }
}

@Entity
class Cliente {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY)
    Long id;
    @Column(nullable = false) String nome;
    @Column(nullable = false, unique = true) String email;
}

interface ClienteRepository extends JpaRepository<Cliente, Long> {
    Optional<Cliente> findByEmail(String email);
}
```

Componentes do ecossistema Spring: Spring MVC (web síncrona) e Spring WebFlux (reativa, com Reactor), Spring Data JPA (repositórios gerados a partir de interfaces e nomes de métodos), Spring Security (autenticação e autorização, OAuth2 e JWT), Spring Cloud (configuração distribuída, gateway, descoberta de serviços, circuit breaker com Resilience4j), Spring Batch (processamento em lote), Spring Kafka e Spring AMQP, Spring AI (integração com modelos de linguagem). Anotações estereotipadas: `@Component`, `@Service`, `@Repository`, `@Controller`, `@RestController`, `@Configuration` e `@Bean`. Configuração em `application.properties` ou `application.yml`, com perfis (`spring.profiles.active=prod`). `@Transactional` define limites de transação.

Alternativas na JVM: Quarkus (Red Hat, focado em containers e compilação nativa com GraalVM), Micronaut (injeção de dependência em tempo de compilação), Jakarta EE e Helidon.

## ASP.NET Core

ASP.NET Core é o framework web multiplataforma do .NET. Oferece Minimal APIs (rotas declaradas diretamente no `Program.cs`), controladores MVC, Razor Pages, Blazor (componentes em C# no servidor ou em WebAssembly), SignalR (tempo real) e gRPC. Recursos integrados: injeção de dependência nativa (tempos de vida `Singleton`, `Scoped` e `Transient`), pipeline de middlewares, configuração por `appsettings.json`, variáveis de ambiente e secrets, logging, autenticação e autorização (JWT Bearer, cookies, OpenID Connect, políticas), validação, rate limiting, health checks, cache de saída, OpenAPI e o servidor Kestrel.

```csharp
var builder = WebApplication.CreateBuilder(args);
builder.Services.AddDbContext<LojaDb>(o => o.UseNpgsql(builder.Configuration.GetConnectionString("Loja")));
builder.Services.AddOpenApi();
var app = builder.Build();

app.MapGet("/produtos/{id:int}", async (int id, LojaDb db) =>
    await db.Produtos.FindAsync(id) is { } produto ? Results.Ok(produto) : Results.NotFound());

app.MapPost("/produtos", async (Produto produto, LojaDb db) =>
{
    db.Produtos.Add(produto);
    await db.SaveChangesAsync();
    return Results.Created($"/produtos/{produto.Id}", produto);
});

app.MapOpenApi();
app.Run();
```

## Django

Django é o framework web completo do Python ("baterias incluídas"), criado em 2005. Segue o padrão MTV (Model, Template, View): models definem tabelas com o ORM do Django, views recebem requisições e devolvem respostas, templates geram HTML. Recursos: painel administrativo automático (Django Admin), migrations (`makemigrations` e `migrate`), autenticação e permissões, formulários com validação, sistema de URLs, internacionalização, cache, sinais e proteção embutida contra CSRF, XSS, SQL injection e clickjacking. O Django REST Framework (DRF) é a biblioteca padrão para APIs REST (serializers, viewsets, routers, autenticação e paginação); Django Ninja oferece uma abordagem no estilo FastAPI. Comandos: `django-admin startproject`, `python manage.py startapp`, `runserver`, `createsuperuser`, `shell`, `test`. Em produção roda com Gunicorn ou Uvicorn (ASGI) atrás de um proxy como NGINX.

## FastAPI

FastAPI é um framework moderno para APIs em Python, criado por Sebastián Ramírez em 2018. Usa type hints e Pydantic para validar entradas e serializar saídas, gera a documentação OpenAPI automaticamente (Swagger UI em `/docs` e ReDoc em `/redoc`), suporta `async def` nativamente (roda sobre Starlette, com servidor ASGI como Uvicorn) e tem um sistema de injeção de dependências com `Depends`.

```python
from fastapi import Depends, FastAPI, HTTPException, status
from pydantic import BaseModel, EmailStr, Field

app = FastAPI(title="Cadastro")


class NovoUsuario(BaseModel):
    nome: str = Field(min_length=2, max_length=80)
    email: EmailStr
    idade: int = Field(ge=0, le=130)


class Usuario(NovoUsuario):
    id: int


banco: dict[int, Usuario] = {}


def repositorio() -> dict[int, Usuario]:
    return banco


@app.post("/usuarios", response_model=Usuario, status_code=status.HTTP_201_CREATED)
async def criar(dados: NovoUsuario, repo: dict[int, Usuario] = Depends(repositorio)) -> Usuario:
    if any(u.email == dados.email for u in repo.values()):
        raise HTTPException(status.HTTP_409_CONFLICT, "e-mail já cadastrado")
    usuario = Usuario(id=len(repo) + 1, **dados.model_dump())
    repo[usuario.id] = usuario
    return usuario


@app.get("/usuarios/{usuario_id}", response_model=Usuario)
async def buscar(usuario_id: int, repo: dict[int, Usuario] = Depends(repositorio)) -> Usuario:
    if usuario_id not in repo:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "usuário não encontrado")
    return repo[usuario_id]
```

Para rodar: `uvicorn main:app --reload` (desenvolvimento) ou `fastapi run`. Uma requisição com dados inválidos recebe automaticamente o status 422 com a lista de erros de validação. Em produção, FastAPI é usado com SQLAlchemy ou SQLModel, Alembic, autenticação OAuth2 com JWT e workers do Uvicorn ou Gunicorn.

## Flask

Flask é um microframework Python (2010) baseado em Werkzeug (WSGI) e Jinja2 (templates). Oferece rotas com decoradores (`@app.route`), blueprints para modularizar, contexto de requisição e aplicação, e uma grande coleção de extensões (Flask-SQLAlchemy, Flask-Login, Flask-WTF, Flask-Migrate). É indicado para aplicações pequenas e médias, protótipos e serviços simples.

## Laravel e Ruby on Rails

Laravel é o framework PHP mais popular: ORM Eloquent (Active Record), migrations, templates Blade, filas, agendador de tarefas, eventos, autenticação (Breeze, Jetstream, Sanctum para tokens de API), Artisan (CLI) e integração com Livewire e Inertia para interfaces. Ruby on Rails popularizou convenção sobre configuração e o padrão MVC com Active Record; versões recentes trazem Hotwire (Turbo e Stimulus) para interfaces reativas com pouco JavaScript e ferramentas de deploy como Kamal.

## Desenvolvimento móvel e multiplataforma

| Tecnologia | Linguagem | Abordagem |
|---|---|---|
| Android nativo | Kotlin (Jetpack Compose) | Nativo Android |
| iOS nativo | Swift (SwiftUI) | Nativo Apple |
| Flutter | Dart | Motor de renderização próprio, uma base para Android, iOS, web e desktop |
| React Native | JavaScript/TypeScript | Componentes nativos controlados por React; Expo simplifica build e publicação |
| Kotlin Multiplatform | Kotlin | Lógica compartilhada; interface nativa ou Compose Multiplatform |
| .NET MAUI | C# | Interface multiplataforma do .NET |
| Ionic com Capacitor | Web (Angular, React, Vue) | WebView com acesso a recursos nativos por plugins |
| Electron e Tauri | Web + Node.js / Web + Rust | Aplicativos desktop com tecnologias web |

## ORMs e acesso a dados

ORM (Object-Relational Mapping) mapeia classes da aplicação para tabelas do banco, traduz operações em objetos para SQL e controla transações e mudanças.

| Linguagem | ORMs e bibliotecas |
|---|---|
| Java/Kotlin | Hibernate (implementação JPA), Spring Data JPA, jOOQ, MyBatis, Exposed |
| C# | Entity Framework Core, Dapper (micro-ORM) |
| Python | SQLAlchemy (Core e ORM), Django ORM, SQLModel, Tortoise, Peewee |
| JavaScript/TypeScript | Prisma, Drizzle, TypeORM, Sequelize, MikroORM, Kysely (query builder), Mongoose (MongoDB) |
| Go | GORM, sqlc (gera código a partir de SQL), sqlx, Ent |
| Rust | Diesel, SeaORM, sqlx |
| PHP | Eloquent, Doctrine |
| Ruby | Active Record |

Os padrões de projeto mais comuns em ORMs são Active Record (o objeto sabe se salvar: Eloquent, Rails, Django) e Data Mapper (um mapeador separado persiste objetos de domínio sem que eles conheçam o banco: Hibernate, Doctrine, SQLAlchemy). Problemas típicos com ORMs: consultas N+1 (resolva com carregamento antecipado, como `JOIN FETCH`, `Include`, `select_related`/`prefetch_related`, `joinedload`), carregar colunas e linhas demais, transações longas e SQL ineficiente escondido. Sempre ative o log de SQL em desenvolvimento.

## Ferramentas de build e estilos no front-end

- **Vite:** servidor de desenvolvimento instantâneo com ES Modules nativos e build de produção otimizado; padrão para React, Vue, Svelte e Solid sem meta-framework.
- **webpack:** bundler configurável e histórico, ainda presente em muitos projetos.
- **esbuild, SWC, Rollup e Rolldown:** compiladores e bundlers rápidos usados por outras ferramentas.
- **Tailwind CSS:** framework de CSS utilitário (classes como `flex`, `p-4`, `text-sm`) que gera apenas o CSS usado.
- **Sass/SCSS:** pré-processador de CSS com variáveis, aninhamento e mixins (hoje o CSS nativo também tem variáveis e aninhamento).
- **CSS Modules, styled-components e CSS-in-JS:** escopo de estilos por componente.
- **Bootstrap:** framework de componentes CSS clássico.
- **Storybook:** desenvolvimento e documentação de componentes isolados.

## Perguntas frequentes sobre frameworks

### Qual a diferença entre uma linguagem de programação e um framework?

A linguagem de programação é o idioma em que o código é escrito, com sintaxe, tipos e regras próprias (Java, Python, JavaScript). O framework é um conjunto de código pronto, escrito em uma linguagem, que dá a estrutura de um tipo de aplicação e chama o seu código nos pontos certos. Spring Boot é um framework da linguagem Java, Django e FastAPI são frameworks da linguagem Python, e Angular é um framework da linguagem TypeScript. Você escolhe primeiro a linguagem e depois o framework que trabalha com ela.

### React é framework ou biblioteca?

Oficialmente o React é uma biblioteca de interfaces: cuida só da renderização de componentes. Para uma aplicação completa, ele é combinado com roteamento, busca de dados e build, ou usado por meio de um framework como o Next.js.

### Qual a diferença entre React, Angular e Vue?

Angular é um framework completo e opinativo em TypeScript, com tudo integrado, preferido em ambientes corporativos. React é uma biblioteca flexível com o maior ecossistema, que exige escolher as peças complementares. Vue fica no meio: é progressivo, fácil de aprender e tem soluções oficiais para roteamento e estado.

### Qual a diferença entre Node.js e Express?

Node.js é o runtime que executa JavaScript no servidor. Express é um framework que roda sobre o Node.js e facilita criar servidores HTTP com rotas e middlewares.

### O que é SSR e quando usar?

SSR (Server-Side Rendering) gera o HTML no servidor a cada requisição, o que melhora o tempo até o primeiro conteúdo e o SEO. Use para páginas públicas com conteúdo dinâmico ou personalizado. Para conteúdo que muda pouco, prefira geração estática (SSG ou ISR); para áreas logadas muito interativas, renderização no cliente pode bastar.

### O que é injeção de dependência nos frameworks?

É o mecanismo em que o framework cria os objetos e entrega a cada classe as dependências de que ela precisa (por construtor, normalmente), em vez de a classe criá-las. Spring, ASP.NET Core, NestJS, Angular e FastAPI (com `Depends`) usam esse modelo, que facilita testes e troca de implementações.

### Qual framework Python escolher para uma API?

Para APIs novas, FastAPI oferece validação automática, documentação OpenAPI e suporte assíncrono. Para sistemas com painel administrativo, muitas regras de negócio e banco relacional, Django com Django REST Framework entrega mais pronto. Flask atende serviços pequenos e simples.

### O que é o problema N+1?

É quando a aplicação faz uma consulta para buscar uma lista e depois uma consulta adicional para cada item da lista (por exemplo, buscar 100 pedidos e depois o cliente de cada um, gerando 101 consultas). Resolve-se carregando os dados relacionados de uma vez, com JOIN ou carregamento antecipado do ORM.
