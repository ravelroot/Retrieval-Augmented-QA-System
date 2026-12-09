# Fundamentos da programação
> O que toda linguagem tem em comum: como o código vira execução, como os dados ficam na memória, como os tipos funcionam e quais estruturas e algoritmos aparecem em qualquer projeto.

## O que é uma linguagem de programação

Uma linguagem de programação é um conjunto de regras de escrita (sintaxe) e de significado (semântica) usado para descrever o que um computador deve fazer. O processador só entende código de máquina, uma sequência de instruções binárias específicas da arquitetura (x86-64, ARM64, RISC-V). As linguagens de programação existem para que pessoas escrevam essas instruções em uma forma legível, que depois é traduzida para código de máquina por um compilador, por um interpretador ou por uma combinação dos dois.

Toda linguagem de programação define pelo menos: como declarar e guardar dados (variáveis e tipos), como tomar decisões (condicionais como `if` e `switch`), como repetir trabalho (laços como `for` e `while`), como agrupar código reutilizável (funções, métodos, procedimentos) e como organizar o programa em partes maiores (módulos, pacotes, namespaces, classes).

### Sintaxe, semântica e biblioteca padrão

A sintaxe de uma linguagem é a forma: onde vão as chaves, os pontos e vírgulas, a indentação. A semântica é o significado: o que acontece quando uma linha executa. A biblioteca padrão é o conjunto de funções e tipos que já vem com a linguagem, como coleções, leitura de arquivos, rede, datas e expressões regulares. Duas linguagens com sintaxe parecida (Java e C#, por exemplo) podem ter semânticas diferentes em pontos importantes, como passagem de parâmetros, genéricos e tratamento de erros.

### Níveis de abstração das linguagens

Linguagens de baixo nível ficam perto do hardware. O Assembly é uma representação textual do código de máquina, com uma instrução por linha. A linguagem C é considerada de nível médio: oferece estruturas de controle e funções, mas permite manipular endereços de memória diretamente. Linguagens de alto nível, como Python, Java, C#, JavaScript e Go, escondem detalhes como alocação de registradores e gerenciamento manual de memória, o que aumenta a produtividade em troca de algum controle.

| Nível | Exemplos | Característica principal |
|---|---|---|
| Código de máquina | Binário do processador | Executado diretamente pela CPU |
| Baixo nível | Assembly x86-64, ARM | Uma instrução textual por instrução de máquina |
| Nível médio / sistemas | C, C++, Rust, Zig | Controle de memória e desempenho com abstrações |
| Alto nível | Java, C#, Go, Swift, Kotlin | Gerenciamento automático de memória e bibliotecas ricas |
| Muito alto nível / script | Python, JavaScript, Ruby, Bash | Foco em produtividade, tipagem dinâmica e automação |

### Linguagens de propósito geral e de domínio específico

Linguagens de propósito geral (Python, Java, C#, Go) servem para quase qualquer tipo de programa. Linguagens de domínio específico, ou DSLs (Domain-Specific Languages), resolvem um problema estreito: SQL consulta bancos de dados, HTML descreve a estrutura de páginas, CSS descreve a aparência, HCL descreve infraestrutura no Terraform, YAML descreve configurações no Kubernetes, expressões regulares descrevem padrões de texto. Uma DSL normalmente não é Turing-completa ou não é usada como se fosse.

## Compilação, interpretação e JIT

### Compilador

Um compilador lê o código-fonte inteiro e o traduz antes da execução para outra forma, normalmente código de máquina nativo. C, C++, Rust, Go e Swift são compiladas para executáveis nativos. As etapas clássicas de um compilador são: análise léxica (quebra o texto em tokens), análise sintática (monta a árvore sintática, a AST), análise semântica (verifica tipos e escopos), geração de código intermediário, otimização e geração de código final. A vantagem da compilação antecipada (AOT, Ahead-of-Time) é desempenho e distribuição de um binário pronto; a desvantagem é ter de compilar para cada plataforma alvo.

### Interpretador

Um interpretador executa o programa lendo o código (ou uma representação intermediária dele) durante a execução. Bash, as primeiras versões de JavaScript e o CPython (a implementação padrão do Python) são interpretados. Na prática, o CPython compila o código para bytecode (arquivos `.pyc`) e uma máquina virtual interpreta esse bytecode. A vantagem da interpretação é a portabilidade e o ciclo rápido de testar e alterar; a desvantagem é o desempenho menor.

### Bytecode e máquinas virtuais

Java, Kotlin, Scala e C# são compiladas para um bytecode independente de plataforma. O bytecode do Java roda na JVM (Java Virtual Machine) e o código C# é compilado para IL (Intermediate Language), que roda no CLR (Common Language Runtime) do .NET. A máquina virtual cuida de carregar o código, verificar a segurança, gerenciar memória com coletor de lixo e transformar o bytecode em código nativo.

### JIT (Just-in-Time)

A compilação JIT transforma bytecode ou código interpretado em código de máquina durante a execução, focando nos trechos mais usados (hot paths). A JVM HotSpot, o CLR do .NET e o motor V8 do JavaScript (usado no Chrome e no Node.js) usam JIT. O JIT consegue otimizações que um compilador AOT não consegue, porque observa o comportamento real do programa, como tipos que de fato aparecem e desvios mais frequentes. O custo é o tempo de aquecimento (warm-up) no início da execução. Tecnologias como GraalVM Native Image e .NET Native AOT fazem o caminho contrário: compilam antecipadamente para iniciar mais rápido, o que é útil em containers e funções serverless.

### Transpilação

Transpilar é traduzir código de uma linguagem de alto nível para outra de nível parecido. O TypeScript é transpilado para JavaScript; o Babel transforma JavaScript moderno em JavaScript compatível com navegadores antigos; o Sass é transpilado para CSS.

## Paradigmas de programação

Um paradigma é um estilo de organizar o código. A maioria das linguagens modernas é multiparadigma: Python, JavaScript, C#, Kotlin, Swift, Rust e Scala aceitam estilos imperativo, orientado a objetos e funcional.

| Paradigma | Ideia central | Linguagens típicas |
|---|---|---|
| Imperativo | Sequência de comandos que alteram o estado | C, Pascal, Bash |
| Procedural | Imperativo organizado em procedimentos e funções | C, Go, Fortran |
| Orientado a objetos | Objetos que unem dados e comportamento | Java, C#, C++, Python, Ruby |
| Funcional | Funções puras, imutabilidade, funções de alta ordem | Haskell, Elixir, F#, Clojure, Scala |
| Declarativo | Descreve o resultado, não os passos | SQL, HTML, Prolog, Terraform |
| Lógico | Fatos e regras, o motor deduz respostas | Prolog, Datalog |
| Orientado a eventos | Reação a eventos e callbacks | JavaScript no navegador, GUIs |
| Reativo | Fluxos de dados e propagação de mudanças | RxJS, Reactor, Kotlin Flow |
| Concorrente por atores | Atores isolados que trocam mensagens | Erlang, Elixir, Akka |

### Programação funcional

A programação funcional trata funções como valores de primeira classe: elas podem ser passadas como argumento, retornadas e guardadas em variáveis. Conceitos centrais: função pura (o mesmo argumento sempre gera o mesmo resultado, sem efeitos colaterais), imutabilidade (dados não são alterados, novas versões são criadas), funções de alta ordem (`map`, `filter`, `reduce`), composição de funções, currying (transformar uma função de vários argumentos em uma sequência de funções de um argumento), closures (função que captura variáveis do escopo onde foi criada), recursão no lugar de laços e avaliação preguiçosa (lazy evaluation). Esses conceitos aparecem hoje em Java (Streams e lambdas), C# (LINQ), JavaScript (métodos de array), Python (comprehensions, `functools`) e Rust (iteradores).

```python
pedidos = [{"valor": 120, "pago": True}, {"valor": 80, "pago": False}, {"valor": 45, "pago": True}]
total_pago = sum(p["valor"] for p in pedidos if p["pago"])
dobrar = lambda x: x * 2
print(total_pago, list(map(dobrar, [1, 2, 3])))
```

## Tipos e sistemas de tipos

Um tipo define quais valores uma variável pode guardar e quais operações valem para ela. O sistema de tipos de uma linguagem decide quando e com que rigor essas regras são verificadas.

### Tipagem estática e dinâmica

Na tipagem estática, os tipos são verificados em tempo de compilação: Java, C#, C, C++, Go, Rust, Swift, Kotlin e TypeScript. Um erro como somar texto com número é detectado antes de o programa rodar. Na tipagem dinâmica, os tipos pertencem aos valores e são verificados durante a execução: Python, JavaScript, Ruby, PHP e Bash. A tipagem dinâmica deixa o código mais curto e flexível; a estática pega erros cedo, melhora o autocompletar das IDEs e facilita refatorações grandes.

### Tipagem forte e fraca

Tipagem forte significa que a linguagem evita conversões implícitas perigosas: em Python, `"3" + 1` gera `TypeError`. Tipagem fraca significa que a linguagem converte tipos automaticamente: em JavaScript, `"3" + 1` resulta em `"31"` e `"3" * 2` resulta em `6`. C também é considerada fracamente tipada porque permite reinterpretar memória com casts de ponteiro. Forte/fraca e estática/dinâmica são eixos independentes: Python é dinâmica e forte; C é estática e fraca.

### Inferência de tipos

Na inferência de tipos o compilador descobre o tipo sem que ele seja escrito: `var` em Java e C#, `let` em Rust e Swift, `:=` em Go, `val` em Kotlin, `auto` em C++, e o próprio TypeScript. A variável continua com tipo estático; apenas a anotação é omitida.

### Tipagem nominal e estrutural

Na tipagem nominal (Java, C#, Rust), dois tipos são compatíveis apenas se tiverem o mesmo nome ou uma relação declarada (herança, implementação de interface). Na tipagem estrutural (TypeScript, interfaces de Go), dois tipos são compatíveis se tiverem a mesma forma, isto é, os mesmos campos e métodos. O duck typing do Python e do Ruby é a versão dinâmica dessa ideia: "se anda como pato e grasna como pato, é um pato".

### Tipos primitivos, compostos e genéricos

Tipos primitivos são os básicos: inteiros (com tamanho, como `int32` e `int64`, com ou sem sinal), ponto flutuante (`float`, `double`), booleanos, caracteres. Tipos compostos agrupam valores: arrays, structs, tuplas, classes, enums, uniões. Genéricos permitem escrever código parametrizado por tipo, como `List<T>` em Java e C#, `Vec<T>` em Rust, `func Map[T any]` em Go. Tipos algébricos, presentes em Rust, Swift, Kotlin, TypeScript e Haskell, combinam tipos produto (struct com vários campos) e tipos soma (enum em que o valor é uma entre várias variantes, como `Option` e `Result` no Rust).

### Nulo e opcionais

O valor nulo (`null`, `nil`, `None`) representa ausência de valor. Tony Hoare, que criou a referência nula no ALGOL W, chamou essa invenção de "erro de um bilhão de dólares" por causa das falhas do tipo `NullPointerException`. Linguagens modernas tratam ausência no sistema de tipos: `Option<T>` no Rust, opcionais `T?` no Swift e no Kotlin, tipos anuláveis no C# com `nullable` ativado, `strictNullChecks` no TypeScript e `Optional<T>` no Java.

### Números de ponto flutuante

Números de ponto flutuante seguem o padrão IEEE 754 e não representam exatamente a maioria das frações decimais. Por isso `0.1 + 0.2` resulta em `0.30000000000000004` em praticamente todas as linguagens. Para dinheiro, use tipos decimais (`decimal` em C#, `BigDecimal` em Java, `Decimal` em Python, `NUMERIC` em SQL) ou guarde valores inteiros em centavos. Compare floats com uma tolerância (epsilon), nunca com igualdade exata.

### Texto, Unicode e codificação

Unicode atribui um número (code point) a cada caractere de todos os sistemas de escrita. UTF-8 é a codificação mais usada: guarda cada code point em 1 a 4 bytes e é compatível com ASCII. UTF-16 é usada internamente por Java, C#, JavaScript e Windows. Problemas comuns: contar bytes em vez de caracteres, cortar uma string no meio de um caractere multibyte, comparar textos com acentos em formas de normalização diferentes (NFC e NFD) e abrir arquivos com a codificação errada, o que gera texto como "Ã§".

## Variáveis, escopo e passagem de parâmetros

Uma variável é um nome associado a um valor ou a uma posição de memória. O escopo define onde esse nome é visível: escopo de bloco (dentro de `{}` em C, Java, JavaScript com `let` e `const`), escopo de função (`var` em JavaScript, variáveis locais em Python) e escopo global. O tempo de vida (lifetime) é por quanto tempo o valor existe.

Passagem por valor copia o argumento para o parâmetro; alterar o parâmetro não muda a variável original. Passagem por referência entrega o endereço da variável original. Java, Python, JavaScript e C# passam referências de objetos por valor: o método recebe uma cópia da referência, então consegue alterar o objeto, mas não consegue fazer a variável original apontar para outro objeto. C++ tem referências reais (`&`), C# tem `ref` e `out`, e Rust distingue empréstimo imutável (`&T`) e mutável (`&mut T`).

## Memória: pilha, heap e gerenciamento

### Pilha (stack) e heap

A pilha guarda variáveis locais e os quadros (frames) de chamada de funções. Alocar na pilha é muito rápido e a liberação é automática quando a função termina, mas o tamanho é limitado; recursão profunda demais causa stack overflow. O heap guarda dados de tamanho variável ou que precisam viver além da função que os criou. Alocar no heap é mais caro e exige alguma forma de liberação.

### Gerenciamento manual

Em C, a memória do heap é alocada com `malloc` e liberada com `free`. Em C++ clássico, com `new` e `delete`. Os erros típicos do gerenciamento manual são: vazamento de memória (memory leak, nunca liberar), uso após liberação (use-after-free), liberação dupla (double free), estouro de buffer (buffer overflow) e ponteiro pendente (dangling pointer). Segundo relatórios da Microsoft e do projeto Chromium, cerca de 70% das vulnerabilidades graves nesses produtos vinham de erros de segurança de memória, o que motivou a adoção de linguagens memory-safe como Rust.

### RAII e ponteiros inteligentes

RAII (Resource Acquisition Is Initialization) é a técnica do C++ e do Rust em que o recurso é adquirido no construtor e liberado no destrutor, quando o objeto sai de escopo. Ponteiros inteligentes do C++ (`std::unique_ptr` para dono único, `std::shared_ptr` com contagem de referências, `std::weak_ptr` para quebrar ciclos) aplicam RAII à memória.

### Coleta de lixo (Garbage Collection)

O coletor de lixo (GC) encontra objetos que não são mais alcançáveis a partir das raízes (variáveis locais, globais, registradores) e libera sua memória. É usado em Java, C#, Go, JavaScript, Python, Kotlin e Ruby. Coletores modernos são geracionais (a maioria dos objetos morre jovem, então a geração jovem é coletada com mais frequência) e concorrentes (fazem parte do trabalho em paralelo com o programa). Exemplos: G1, ZGC e Shenandoah na JVM; o GC concorrente tri-color mark-and-sweep do Go; o GC geracional do .NET. O custo do GC são as pausas e o uso extra de memória.

### Contagem de referências

Na contagem de referências, cada objeto guarda quantas referências apontam para ele e é liberado quando a contagem chega a zero. Swift e Objective-C usam ARC (Automatic Reference Counting); o CPython usa contagem de referências mais um coletor de ciclos. O ponto fraco são referências circulares, resolvidas com referências fracas (`weak` no Swift).

### Ownership e borrowing (Rust)

O Rust garante segurança de memória sem coletor de lixo por meio do sistema de posse (ownership): cada valor tem exatamente um dono, a posse pode ser movida, e o valor é liberado quando o dono sai de escopo. Empréstimos (borrows) permitem acessar o valor sem tomar posse, com a regra de que pode haver várias referências imutáveis ou uma única referência mutável ao mesmo tempo. O verificador de empréstimos (borrow checker) impõe essas regras em tempo de compilação.

## Controle de fluxo, funções e erros

Estruturas de controle presentes em quase todas as linguagens: condicionais (`if`, `else if`, `else`, `switch`, `match`), laços (`for`, `while`, `do-while`, `for-each`), desvios (`break`, `continue`, `return`) e casamento de padrões (pattern matching), que aparece em Rust (`match`), Swift (`switch`), Kotlin (`when`), C# (`switch` com padrões), Java moderno (`switch` com padrões e records) e Python 3.10+ (`match`).

Funções recebem parâmetros, executam um corpo e retornam um valor. Variações importantes: parâmetros com valor padrão, parâmetros nomeados, número variável de argumentos (varargs), funções anônimas (lambdas), closures, funções genéricas e funções assíncronas.

### Recursão

Uma função recursiva chama a si mesma. Toda recursão precisa de um caso base que encerra as chamadas. A recursão de cauda (tail recursion) acontece quando a chamada recursiva é a última operação; algumas linguagens (Scheme, Scala com `@tailrec`, Kotlin com `tailrec`) otimizam esse caso para não crescer a pilha, mas Python, Java e JavaScript (na prática) não fazem essa otimização.

### Tratamento de erros

Existem dois grandes modelos de tratamento de erros. No modelo de exceções (Java, C#, Python, C++, JavaScript, Kotlin, Swift com `throws`), o erro interrompe o fluxo e sobe pela pilha até um bloco `try/catch` (`try/except` em Python). No modelo de erros como valores (Go, Rust, C), a função retorna o erro e quem chama decide o que fazer: Go retorna `(valor, error)` e Rust retorna `Result<T, E>`, com o operador `?` para propagar. Boas práticas valem para qualquer modelo: não engolir erros silenciosamente, registrar contexto suficiente, usar tipos de erro específicos, liberar recursos com `finally`, `using`, `with`, `defer` ou RAII, e não usar exceções para controle de fluxo normal.

Java separa exceções verificadas (checked, que o compilador obriga a tratar ou declarar com `throws`) e não verificadas (`RuntimeException`). C#, Kotlin e Python não têm exceções verificadas.

## Concorrência e paralelismo

Concorrência é lidar com várias tarefas ao mesmo tempo, intercalando o progresso delas; paralelismo é executar várias tarefas literalmente ao mesmo tempo, em núcleos diferentes. Um servidor web que atende mil conexões com uma única thread e I/O assíncrono é concorrente sem ser paralelo. Uma multiplicação de matrizes dividida em oito núcleos é paralela.

### Processos e threads

Um processo é um programa em execução com espaço de memória próprio e isolado. Uma thread é uma linha de execução dentro de um processo; as threads de um processo compartilham a memória. Criar threads é mais barato que criar processos, mas o compartilhamento de memória exige sincronização. Threads verdes, virtuais ou leves são gerenciadas pelo runtime da linguagem, não pelo sistema operacional: goroutines em Go, virtual threads no Java 21+, processos do Erlang/Elixir, corrotinas no Kotlin.

### Problemas clássicos de concorrência

- **Condição de corrida (race condition):** o resultado depende da ordem em que threads acessam um dado compartilhado, como dois incrementos simultâneos de um contador que perdem uma atualização.
- **Deadlock:** duas ou mais threads esperam umas pelas outras para sempre, cada uma segurando um recurso que a outra precisa. As quatro condições de Coffman são exclusão mútua, posse e espera, não preempção e espera circular; quebrar qualquer uma evita o deadlock (por exemplo, sempre adquirir locks na mesma ordem).
- **Livelock:** as threads continuam ativas, mas reagem umas às outras sem nunca progredir.
- **Inanição (starvation):** uma thread nunca consegue o recurso porque outras sempre têm prioridade.
- **Problemas de visibilidade:** uma thread não enxerga a escrita feita por outra por causa de caches e reordenação de instruções; resolvido com barreiras de memória, `volatile` (Java) e operações atômicas.

### Primitivas de sincronização

- **Mutex (lock):** garante que apenas uma thread por vez execute uma seção crítica.
- **Semáforo:** limita a N o número de threads que acessam um recurso ao mesmo tempo.
- **Read-write lock:** permite vários leitores simultâneos ou um único escritor.
- **Variável de condição:** permite que uma thread espere até que uma condição se torne verdadeira.
- **Operações atômicas e CAS (compare-and-swap):** base de estruturas sem lock (lock-free).
- **Canais (channels):** comunicação entre tarefas por mensagens, como em Go e Rust. O lema do Go é "não comunique compartilhando memória; compartilhe memória comunicando".

### Programação assíncrona e event loop

Programação assíncrona permite iniciar uma operação de I/O (rede, disco, banco de dados) e continuar outro trabalho enquanto ela não termina. O modelo `async/await` aparece em C#, JavaScript, Python (`asyncio`), Rust (com runtimes como Tokio), Kotlin (corrotinas com `suspend`) e Swift. Uma função `async` retorna uma promessa do resultado (Promise em JavaScript, Task em C#, coroutine em Python, Future em Rust) e `await` suspende a função até o resultado chegar, sem bloquear a thread.

O event loop é o laço que executa callbacks quando os eventos de I/O ficam prontos. É o coração do Node.js e do JavaScript no navegador: há uma pilha de execução, uma fila de microtarefas (Promises) e uma fila de tarefas (timers, I/O). Bloquear o event loop com um cálculo pesado trava toda a aplicação; para isso existem worker threads.

### GIL do Python

O GIL (Global Interpreter Lock) do CPython permite que apenas uma thread execute bytecode Python por vez. Threads continuam úteis para I/O, porque o GIL é liberado durante esperas, mas não aceleram cálculos pesados em CPU. Para paralelismo de CPU em Python usa-se `multiprocessing`, `concurrent.futures.ProcessPoolExecutor` ou bibliotecas nativas (NumPy) que liberam o GIL. Desde o Python 3.13 existe uma compilação experimental sem GIL (free-threaded), que no 3.14 passou a ser oficialmente suportada como opção.

## Estruturas de dados

| Estrutura | Acesso | Busca | Inserção | Remoção | Uso típico |
|---|---|---|---|---|---|
| Array / vetor | O(1) | O(n) | O(n) no meio, O(1) amortizado no fim | O(n) | Listas indexadas, buffers |
| Lista ligada | O(n) | O(n) | O(1) com o nó em mãos | O(1) com o nó em mãos | Filas, LRU cache |
| Pilha (stack) | O(1) no topo | O(n) | O(1) | O(1) | Desfazer, parsers, chamadas |
| Fila (queue) | O(1) nas pontas | O(n) | O(1) | O(1) | Processamento em ordem, BFS |
| Tabela hash | — | O(1) médio, O(n) pior | O(1) médio | O(1) médio | Dicionários, caches, índices |
| Árvore binária de busca balanceada | O(log n) | O(log n) | O(log n) | O(log n) | Mapas ordenados |
| Heap binário | O(1) no topo | O(n) | O(log n) | O(log n) | Fila de prioridade |
| Trie | — | O(k) do tamanho da chave | O(k) | O(k) | Autocompletar, prefixos |
| Grafo | — | depende | depende | depende | Redes, rotas, dependências |

### Arrays e listas dinâmicas

Um array guarda elementos em posições contíguas de memória, o que dá acesso por índice em O(1) e ótimo aproveitamento de cache da CPU. Listas dinâmicas (`ArrayList` em Java, `List<T>` em C#, `list` em Python, `std::vector` em C++, `Vec` em Rust, slices em Go) crescem dobrando a capacidade quando enchem, o que torna a inserção no fim O(1) amortizada.

### Tabelas hash

Uma tabela hash usa uma função de hash para transformar a chave em um índice de um array de buckets. Colisões (duas chaves no mesmo bucket) são resolvidas por encadeamento (lista em cada bucket) ou endereçamento aberto (procura a próxima posição livre). O fator de carga controla quando a tabela é redimensionada. Exemplos: `HashMap` (Java), `Dictionary` (C#), `dict` (Python), `Map` e objetos (JavaScript), `map` (Go), `HashMap` (Rust), `std::unordered_map` (C++). Chaves de hash precisam ser imutáveis e ter `equals` e `hashCode` (ou equivalentes) coerentes.

### Árvores

Uma árvore é uma estrutura hierárquica de nós. Na árvore binária de busca (BST), cada nó tem valores menores à esquerda e maiores à direita; sem balanceamento, pode degenerar em lista (O(n)). Árvores balanceadas (AVL, rubro-negra) mantêm altura O(log n); `TreeMap` em Java e `std::map` em C++ usam árvores rubro-negras. B-trees e B+trees têm muitos filhos por nó e são a base dos índices de bancos de dados e de sistemas de arquivos, porque minimizam leituras de disco. Percursos em árvores: pré-ordem, em ordem (in-order, que em uma BST produz os valores ordenados), pós-ordem e em largura (por níveis).

### Heaps e filas de prioridade

Um heap binário é uma árvore completa em que cada pai é menor (min-heap) ou maior (max-heap) que os filhos. Ele é guardado em um array e permite obter o menor elemento em O(1) e inserir ou remover em O(log n). É a estrutura de `PriorityQueue` (Java), `heapq` (Python), `PriorityQueue<T>` (.NET 6+) e `BinaryHeap` (Rust).

### Grafos

Um grafo é um conjunto de vértices ligados por arestas, que podem ser direcionadas ou não e ter pesos. É representado por lista de adjacência (eficiente para grafos esparsos) ou matriz de adjacência (eficiente para grafos densos). Grafos modelam redes sociais, rotas, dependências entre pacotes, fluxos de trabalho e redes de computadores.

## Complexidade de algoritmos e notação Big-O

A notação Big-O descreve como o tempo ou a memória de um algoritmo cresce em relação ao tamanho da entrada (n), no pior caso e ignorando constantes. Ômega (Ω) descreve o limite inferior e Theta (Θ) o limite justo, mas no dia a dia "Big-O" é usado para tudo.

| Complexidade | Nome | Exemplo |
|---|---|---|
| O(1) | Constante | Acessar um índice de array, buscar em hash |
| O(log n) | Logarítmica | Busca binária, operação em árvore balanceada |
| O(n) | Linear | Percorrer uma lista |
| O(n log n) | Linearítmica | Merge sort, heapsort, ordenação eficiente |
| O(n²) | Quadrática | Dois laços aninhados, bubble sort |
| O(2^n) | Exponencial | Testar todos os subconjuntos |
| O(n!) | Fatorial | Testar todas as permutações (caixeiro-viajante ingênuo) |

A complexidade amortizada considera o custo médio de uma sequência de operações: inserir no fim de uma lista dinâmica às vezes custa O(n) (quando realoca), mas em média custa O(1). A complexidade de espaço mede a memória extra usada.

## Algoritmos essenciais

### Ordenação

| Algoritmo | Tempo médio | Pior caso | Memória extra | Estável |
|---|---|---|---|---|
| Bubble sort | O(n²) | O(n²) | O(1) | Sim |
| Insertion sort | O(n²) | O(n²) | O(1) | Sim |
| Selection sort | O(n²) | O(n²) | O(1) | Não |
| Merge sort | O(n log n) | O(n log n) | O(n) | Sim |
| Quicksort | O(n log n) | O(n²) | O(log n) | Não |
| Heapsort | O(n log n) | O(n log n) | O(1) | Não |
| Timsort | O(n log n) | O(n log n) | O(n) | Sim |
| Counting / radix sort | O(n + k) | O(n + k) | O(n + k) | Sim |

Um algoritmo de ordenação estável mantém a ordem original de elementos iguais. O Timsort, híbrido de merge sort e insertion sort, é o padrão em Python e na ordenação de objetos do Java. O introsort (quicksort que muda para heapsort em casos ruins) é comum em C++ e .NET.

### Busca binária

A busca binária encontra um valor em uma lista ordenada comparando com o elemento do meio e descartando metade a cada passo, em O(log n).

```python
def busca_binaria(itens, alvo):
    inicio, fim = 0, len(itens) - 1
    while inicio <= fim:
        meio = (inicio + fim) // 2
        if itens[meio] == alvo:
            return meio
        if itens[meio] < alvo:
            inicio = meio + 1
        else:
            fim = meio - 1
    return -1
```

### Busca em grafos e caminhos mínimos

- **BFS (busca em largura):** explora por níveis usando uma fila; encontra o menor caminho em número de arestas em grafos sem peso.
- **DFS (busca em profundidade):** explora até o fim de cada ramo usando pilha ou recursão; usada para detectar ciclos, componentes conectados e ordenação topológica.
- **Dijkstra:** menor caminho a partir de uma origem em grafos com pesos não negativos, usando fila de prioridade, em O((V + E) log V).
- **Bellman-Ford:** aceita pesos negativos e detecta ciclos negativos, em O(V·E).
- **A-estrela (A*):** Dijkstra guiado por uma heurística, comum em jogos e mapas.
- **Ordenação topológica:** ordena tarefas respeitando dependências em um grafo acíclico dirigido (DAG); é o que gerenciadores de build e de pacotes fazem.
- **Árvore geradora mínima:** algoritmos de Kruskal e Prim, para conectar todos os vértices com custo mínimo.

### Técnicas de projeto de algoritmos

- **Dividir para conquistar:** quebrar o problema em partes menores, resolver e combinar (merge sort, quicksort, busca binária).
- **Programação dinâmica:** guardar resultados de subproblemas que se repetem, por memoização (de cima para baixo) ou tabulação (de baixo para cima). Exemplos: Fibonacci eficiente, mochila (knapsack), maior subsequência comum, distância de edição (Levenshtein).
- **Algoritmos gulosos:** fazer a melhor escolha local em cada passo; funcionam quando a escolha local leva ao ótimo global (troco com moedas canônicas, Huffman, Dijkstra).
- **Backtracking:** construir a solução passo a passo e voltar ao encontrar um beco sem saída (sudoku, N rainhas, permutações).
- **Dois ponteiros e janela deslizante:** percorrer arrays com dois índices para resolver problemas de subarrays em O(n).

## Controle de versão com Git (visão geral)

Git é o sistema de controle de versão distribuído mais usado. Cada cópia do repositório tem o histórico completo. Os conceitos básicos são: commit (um retrato do projeto com mensagem, autor e referência ao commit anterior), branch (um ponteiro móvel para uma linha de commits), merge (juntar históricos), rebase (reaplicar commits sobre outra base), remoto (cópia do repositório em um servidor como GitHub, GitLab ou Bitbucket), área de preparação (staging area, onde ficam as mudanças escolhidas para o próximo commit) e tag (marcador fixo, normalmente para versões). O capítulo de DevOps detalha comandos e fluxos de trabalho.

## Perguntas frequentes sobre fundamentos

### Qual a diferença entre linguagem de programação e framework?

A linguagem de programação define como escrever o programa (sintaxe, tipos, regras). Um framework é código pronto, escrito em uma linguagem, que organiza um tipo de aplicação e resolve tarefas comuns: Spring Boot é escrito em Java, Django em Python, Angular em TypeScript. O capítulo de frameworks compara linguagem, framework e biblioteca em uma tabela.

### Qual é a diferença entre linguagem compilada e interpretada?

Uma linguagem compilada é traduzida antes da execução para código de máquina ou bytecode (C, C++, Rust, Go, Java, C#). Uma linguagem interpretada é executada por um programa que lê o código durante a execução (Bash, Python no CPython, Ruby). Hoje a fronteira é difusa: Python compila para bytecode, Java usa compilação para bytecode e JIT, e JavaScript é interpretado e compilado por JIT no V8. Compilado ou interpretado é uma característica da implementação, não da linguagem.

### O que é Big-O em palavras simples?

Big-O diz como um algoritmo piora quando a entrada cresce. O(1) não piora; O(n) dobra o tempo quando a entrada dobra; O(n²) quadruplica; O(log n) quase não muda mesmo com entradas enormes. Serve para comparar algoritmos independentemente do computador.

### Qual a diferença entre concorrência e paralelismo?

Concorrência é estruturar o programa para lidar com várias tarefas que progridem de forma intercalada. Paralelismo é executar várias tarefas ao mesmo tempo em núcleos diferentes. Concorrência é sobre estrutura; paralelismo é sobre execução simultânea.

### Por que 0.1 + 0.2 não é igual a 0.3?

Porque 0,1 e 0,2 não têm representação exata em binário no padrão IEEE 754; a soma acumula um pequeno erro de arredondamento. Para valores monetários use tipos decimais ou inteiros em centavos, e compare floats com tolerância.

### O que é melhor: tipagem estática ou dinâmica?

Depende do projeto. A tipagem estática pega erros antes da execução, documenta o código e facilita refatorações e ferramentas, por isso é preferida em sistemas grandes e de longa duração. A tipagem dinâmica acelera protótipos, scripts e análise de dados. A tendência atual é a tipagem gradual: TypeScript sobre JavaScript, type hints com mypy ou Pyright em Python.

### O que causa um stack overflow?

Um estouro de pilha acontece quando a pilha de chamadas excede o limite, quase sempre por recursão sem caso base ou com profundidade muito grande. A correção é garantir o caso base, transformar a recursão em laço ou usar uma pilha explícita no heap.

### O que é uma condição de corrida e como evitar?

É um erro em que o resultado depende da ordem imprevisível de acesso de várias threads a um dado compartilhado. Evita-se com sincronização (mutex, operações atômicas), com dados imutáveis, com confinamento (cada dado pertence a uma única thread) ou com troca de mensagens por canais.
