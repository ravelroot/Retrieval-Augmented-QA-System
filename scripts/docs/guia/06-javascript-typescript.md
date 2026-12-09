# JavaScript e TypeScript
> A linguagem da web, presente em todo navegador, no servidor com Node.js e em aplicativos móveis e desktop; e o TypeScript, que adiciona tipos estáticos a ela.

## Linguagem JavaScript

### Origem e características do JavaScript

O JavaScript foi criado por Brendan Eich na Netscape em 1995, em cerca de dez dias. Apesar do nome, não tem relação com Java. A especificação oficial chama-se ECMAScript e é mantida pelo comitê TC39 da Ecma International, com uma edição nova por ano desde 2015 (ES2015, também chamado ES6, foi a grande modernização). JavaScript é uma linguagem de alto nível, interpretada e compilada por JIT, com tipagem dinâmica e fraca, funções de primeira classe, herança baseada em protótipos e modelo de concorrência com event loop. Roda em navegadores (motores V8 no Chrome e Edge, SpiderMonkey no Firefox, JavaScriptCore no Safari) e fora deles com Node.js, Deno e Bun.

### Variáveis: var, let e const

- `var`: escopo de função, sofre hoisting (a declaração é elevada ao topo da função com valor `undefined`) e permite redeclaração. Evite em código novo.
- `let`: escopo de bloco, pode ser reatribuída.
- `const`: escopo de bloco, não pode ser reatribuída. O objeto referenciado ainda pode ser alterado; para congelar use `Object.freeze`.

`let` e `const` também sofrem hoisting, mas ficam na zona morta temporal (TDZ) até a linha da declaração: acessar antes gera `ReferenceError`. A regra prática é usar `const` por padrão e `let` quando precisar reatribuir.

### Tipos do JavaScript

Tipos primitivos: `string`, `number` (sempre ponto flutuante de 64 bits), `bigint` (inteiros arbitrários, como `10n`), `boolean`, `undefined`, `null` e `symbol`. Todo o resto é `object`, incluindo arrays, funções, datas, `Map`, `Set`. `typeof null` retorna `"object"` por um erro histórico. `NaN` não é igual a si mesmo; use `Number.isNaN`.

### Igualdade e coerção

O operador `==` converte tipos antes de comparar (`"5" == 5` é `true`, `null == undefined` é `true`, `0 == ""` é `true`). O operador `===` compara sem conversão. Use sempre `===` e `!==`. Valores falsy em JavaScript: `false`, `0`, `-0`, `0n`, `""`, `null`, `undefined` e `NaN`. O operador `??` (nullish coalescing) usa o valor da direita só quando o da esquerda é `null` ou `undefined`, diferente de `||`, que também troca `0` e `""`. O encadeamento opcional `?.` evita erros ao acessar propriedades de valores nulos: `usuario?.endereco?.cidade`.

### Funções, closures e this

```javascript
function criarContador(inicial = 0) {
  let valor = inicial;
  return {
    incrementar: () => ++valor,
    atual: () => valor,
  };
}

const contador = criarContador(10);
contador.incrementar();
console.log(contador.atual());
```

Uma closure é uma função que lembra as variáveis do escopo onde foi criada, mesmo depois que esse escopo terminou, como `valor` no exemplo. O valor de `this` depende de como a função é chamada: em um método, é o objeto; em uma função solta, é `undefined` no modo estrito; com `new`, é o objeto criado; com `call`, `apply` e `bind`, é o valor passado. Arrow functions (`() => {}`) não têm `this` próprio: herdam o do escopo externo, o que as torna ideais para callbacks.

### Objetos, protótipos e classes

Todo objeto JavaScript tem um protótipo, de onde herda propriedades. A sintaxe `class` (ES2015) é uma forma mais clara de usar protótipos, com `constructor`, `extends`, `super`, métodos estáticos, getters e setters, e campos privados com `#` (`#saldo`). Recursos de objetos e arrays muito usados: desestruturação (`const { nome, idade } = pessoa`), operador spread (`{ ...pessoa, idade: 31 }`, `[...a, ...b]`), parâmetros rest (`function soma(...nums)`), propriedades abreviadas e chaves computadas.

### Métodos de array

`map` (transforma), `filter` (filtra), `reduce` (acumula), `find` e `findIndex` (primeiro que atende), `some` e `every` (algum/todos), `includes`, `flat` e `flatMap`, `sort` (ordena no próprio array; sem função de comparação, ordena como texto, por isso `[10, 9, 1].sort()` resulta em `[1, 10, 9]`), `toSorted`, `toReversed` e `with` (versões que não alteram o original, ES2023), `Object.groupBy` (ES2024).

### Programação assíncrona: callbacks, Promises e async/await

O JavaScript executa o código em uma única thread com um event loop. Operações demoradas (rede, timers, disco) são delegadas ao ambiente (navegador ou libuv no Node.js) e o resultado volta como callback.

```javascript
async function carregarPedidos(clienteId) {
  const controle = new AbortController();
  const limite = setTimeout(() => controle.abort(), 5000);
  try {
    const resposta = await fetch(`/api/clientes/${clienteId}/pedidos`, { signal: controle.signal });
    if (!resposta.ok) {
      throw new Error(`HTTP ${resposta.status}`);
    }
    return await resposta.json();
  } finally {
    clearTimeout(limite);
  }
}

const [pedidos, perfil] = await Promise.all([carregarPedidos(7), fetch("/api/perfil").then((r) => r.json())]);
```

Uma Promise representa um valor futuro e tem três estados: pendente, cumprida (fulfilled) ou rejeitada (rejected). `then` encadeia, `catch` trata erros, `finally` executa sempre. `Promise.all` espera todas (e falha na primeira rejeição), `Promise.allSettled` espera todas e informa cada resultado, `Promise.race` pega a primeira a terminar e `Promise.any` pega a primeira a ser cumprida. `async/await` é açúcar sintático sobre Promises e permite tratar erros com `try/catch`.

### Event loop em detalhes

A ordem de execução é: o código síncrono na pilha de chamadas; depois todas as microtarefas (callbacks de Promises e `queueMicrotask`); depois uma tarefa da fila de macrotarefas (timers, eventos de I/O, eventos de interface), e o ciclo se repete. Por isso um `Promise.resolve().then(...)` roda antes de um `setTimeout(..., 0)`. No navegador, a renderização acontece entre tarefas, então laços longos travam a tela. Web Workers (navegador) e `worker_threads` (Node.js) executam código pesado em outra thread.

### Módulos: ES Modules e CommonJS

ES Modules (ESM) são o padrão oficial: `import { funcao } from "./modulo.js"` e `export`. CommonJS (CJS) é o sistema histórico do Node.js: `require()` e `module.exports`. No Node.js, arquivos `.mjs` ou um `package.json` com `"type": "module"` usam ESM; `.cjs` usa CommonJS. ESM é carregado de forma assíncrona e permite tree shaking (remoção de código não usado no bundle).

### JavaScript no navegador

No navegador, o JavaScript manipula o DOM (Document Object Model), a árvore de elementos da página: `document.querySelector`, `addEventListener`, `classList`, `textContent`. APIs importantes: `fetch`, `localStorage` e `sessionStorage`, IndexedDB, Web Workers, Service Workers (base dos PWAs), WebSocket, Canvas e WebGL, WebAssembly, Intersection Observer. Por segurança, o navegador aplica a política de mesma origem (same-origin policy), relaxada de forma controlada por CORS.

## Linguagem TypeScript

### O que é TypeScript

TypeScript é um superconjunto do JavaScript criado pela Microsoft (Anders Hejlsberg, o mesmo criador do C#) e lançado em 2012. Todo JavaScript válido é TypeScript válido. O TypeScript acrescenta um sistema de tipos estático e estrutural que é verificado pelo compilador `tsc` e depois apagado: o resultado é JavaScript puro. Os tipos não existem em tempo de execução, por isso dados externos (respostas de API, formulários) precisam de validação em runtime com bibliotecas como Zod, Valibot ou io-ts. A Microsoft está reescrevendo o compilador do TypeScript em Go (projeto apresentado como TypeScript 7) para torná-lo muito mais rápido.

### Tipos básicos do TypeScript

```typescript
type Status = "pendente" | "pago" | "cancelado";

interface Pedido {
  readonly id: number;
  cliente: string;
  itens: Item[];
  status: Status;
  cupom?: string;
}

interface Item {
  produto: string;
  quantidade: number;
  preco: number;
}

function total(pedido: Pedido): number {
  return pedido.itens.reduce((soma, item) => soma + item.quantidade * item.preco, 0);
}

function descrever(status: Status): string {
  switch (status) {
    case "pendente":
      return "Aguardando pagamento";
    case "pago":
      return "Pagamento confirmado";
    case "cancelado":
      return "Pedido cancelado";
  }
}
```

Tipos fundamentais: `string`, `number`, `boolean`, `bigint`, `symbol`, `null`, `undefined`, arrays (`number[]` ou `Array<number>`), tuplas (`[string, number]`), `object`, `unknown` (tipo seguro para valores desconhecidos, exige verificação antes do uso), `any` (desliga a verificação, evite), `never` (valor que nunca ocorre, útil para verificação exaustiva) e `void`.

### Interface versus type

`interface` declara a forma de um objeto e pode ser estendida (`extends`) e reaberta (declaration merging). `type` cria um apelido para qualquer tipo, inclusive uniões, interseções, tuplas e tipos condicionais. Para formas de objetos as duas funcionam; use `type` para uniões e composições e `interface` para contratos públicos que podem ser estendidos.

### Uniões, interseções e narrowing

Uma união (`string | number`) aceita qualquer um dos tipos. Uma interseção (`A & B`) exige os dois. Narrowing é o estreitamento do tipo dentro de um bloco após uma verificação: `typeof x === "string"`, `instanceof`, `"campo" in obj`, comparação com literal e funções de guarda de tipo (`function ehPedido(x: unknown): x is Pedido`). Uniões discriminadas usam um campo literal comum (`tipo: "circulo" | "quadrado"`) para o compilador saber qual variante está em uso.

### Genéricos e tipos utilitários

Genéricos parametrizam tipos: `function primeiro<T>(lista: T[]): T | undefined`. Restrições usam `extends`: `function chave<T, K extends keyof T>(obj: T, k: K): T[K]`. Tipos utilitários prontos: `Partial<T>` (tudo opcional), `Required<T>`, `Readonly<T>`, `Pick<T, K>`, `Omit<T, K>`, `Record<K, V>`, `Exclude`, `Extract`, `NonNullable`, `ReturnType<F>`, `Parameters<F>`, `Awaited<T>`. Tipos mapeados (`{ [K in keyof T]: ... }`), tipos condicionais (`T extends U ? X : Y`) e template literal types (`` `on${Capitalize<string>}` ``) permitem construir tipos avançados.

### Configuração do TypeScript (tsconfig.json)

Opções importantes do `tsconfig.json`: `strict: true` (liga todas as verificações rigorosas, sempre recomendado), `target` (versão do JavaScript gerado), `module` e `moduleResolution` (sistema de módulos, como `NodeNext` ou `Bundler`), `outDir`, `rootDir`, `noUncheckedIndexedAccess` (acesso por índice pode ser `undefined`), `esModuleInterop`, `skipLibCheck`, `paths` (apelidos de importação) e `noEmit` (só verifica, quando outro programa gera o JavaScript). Tipos de bibliotecas JavaScript vêm de pacotes `@types/nome` (DefinitelyTyped) ou do próprio pacote.

### Execução de TypeScript

O TypeScript pode ser executado de várias formas: compilando com `tsc` e rodando o JavaScript; com executores como `tsx`; nativamente no Deno e no Bun; e no Node.js moderno, que remove anotações de tipo de arquivos `.ts` de forma nativa (type stripping) nas versões recentes. Em projetos front-end, o bundler (Vite, esbuild, SWC) remove os tipos e o `tsc --noEmit` faz só a verificação.

## Ferramentas do ecossistema JavaScript

| Categoria | Ferramentas |
|---|---|
| Runtimes | Node.js, Deno, Bun |
| Gerenciadores de pacotes | npm, pnpm, Yarn, Bun |
| Bundlers e build | Vite, esbuild, Rollup, Rolldown, webpack, Turbopack, Parcel |
| Transpiladores | TypeScript (`tsc`), Babel, SWC |
| Linters e formatadores | ESLint, Prettier, Biome, oxlint |
| Testes | Vitest, Jest, Node test runner, Playwright, Cypress, Testing Library |
| Monorepos | Turborepo, Nx, workspaces do pnpm |

O arquivo `package.json` descreve o projeto: nome, versão, scripts (`npm run build`), dependências (`dependencies` para produção e `devDependencies` para desenvolvimento) e configurações. O lock file (`package-lock.json`, `pnpm-lock.yaml`, `yarn.lock`) trava as versões exatas. `npm ci` instala exatamente o que está no lock file e é o comando indicado para CI. Versões usam SemVer: `^1.2.3` aceita atualizações menores e de correção, `~1.2.3` só de correção.

## Perguntas frequentes sobre JavaScript e TypeScript

### Qual a diferença entre JavaScript e TypeScript?

TypeScript é JavaScript com tipos estáticos opcionais. O código TypeScript é verificado em tempo de compilação e convertido em JavaScript. O TypeScript encontra erros antes da execução, melhora o autocompletar e facilita refatorações; o JavaScript roda diretamente, sem etapa de compilação.

### Qual a diferença entre == e === em JavaScript?

`==` converte os tipos antes de comparar (`"1" == 1` é verdadeiro) e `===` compara valor e tipo sem conversão (`"1" === 1` é falso). Use sempre `===`.

### O que é uma Promise?

É um objeto que representa o resultado futuro de uma operação assíncrona. Ela começa pendente e termina cumprida, com um valor, ou rejeitada, com um erro. Com `await` é possível esperar o resultado como se o código fosse síncrono.

### Por que o this se perde em callbacks?

Porque `this` em funções comuns depende de como a função é chamada. Ao passar `objeto.metodo` como callback, a função é chamada sem o objeto, e `this` fica `undefined`. As soluções são usar arrow functions, `metodo.bind(objeto)` ou campos de classe com arrow functions.

### Quando usar any e unknown no TypeScript?

Evite `any`, porque ele desliga a verificação de tipos e se espalha pelo código. Use `unknown` para valores de origem desconhecida (JSON, entradas de usuário, `catch (e)`): o compilador obriga a verificar o tipo antes de usar.

### O que é o npm?

npm é o gerenciador de pacotes que acompanha o Node.js e também o maior registro público de pacotes de software do mundo. Ele instala dependências listadas no `package.json`, executa scripts e publica pacotes.

### Quais são os principais frameworks JavaScript e TypeScript?

- **Front-end:** React (biblioteca de interfaces, a mais usada), Angular (framework completo em TypeScript), Vue e Svelte.
- **Meta-frameworks (renderização no servidor, rotas e build):** Next.js (React), Nuxt (Vue), SvelteKit, Astro e React Router (antigo Remix).
- **Back-end:** Express (minimalista), NestJS (estruturado, com módulos e injeção de dependência, inspirado no Angular), Fastify (alto desempenho) e Hono (leve, roda também em edge).
- **Runtimes:** Node.js, Deno e Bun executam JavaScript e TypeScript fora do navegador.
- **Mobile:** React Native (normalmente com Expo) e Ionic com Capacitor.
- **Desktop:** Electron e Tauri (este com núcleo em Rust).
- **Acesso a banco de dados:** Prisma, Drizzle e TypeORM.
- **Testes:** Vitest, Jest, Playwright e Cypress.
