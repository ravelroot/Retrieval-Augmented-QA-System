# Java, Kotlin e a JVM
> A plataforma Java domina sistemas corporativos, bancos, back-ends de grande escala e, com Kotlin, o desenvolvimento Android.

## Linguagem Java

### Origem e características do Java

O Java foi criado por James Gosling e equipe na Sun Microsystems e lançado em 1995, com o lema "escreva uma vez, rode em qualquer lugar" (write once, run anywhere). A Oracle comprou a Sun em 2010. Java é uma linguagem orientada a objetos, com tipagem estática e forte, compilada para bytecode que roda na JVM (Java Virtual Machine), com coleta de lixo automática. É usada em sistemas bancários e de seguros, back-ends com Spring, big data (Hadoop, Kafka, Spark, Elasticsearch e Cassandra rodam na JVM), aplicativos Android (historicamente) e ferramentas como IntelliJ IDEA e Minecraft.

### JDK, JRE e JVM

- **JVM (Java Virtual Machine):** executa o bytecode, faz a coleta de lixo e compila por JIT.
- **JRE (Java Runtime Environment):** JVM mais as bibliotecas necessárias para rodar programas. Desde o Java 11 não é distribuído separadamente pela Oracle; usa-se o JDK ou uma imagem gerada com `jlink`.
- **JDK (Java Development Kit):** JRE mais ferramentas de desenvolvimento: `javac` (compilador), `java` (executor), `jar`, `javadoc`, `jshell` (REPL), `jlink`, `jpackage`, `jcmd`.

O OpenJDK é a implementação de referência de código aberto. Distribuições comuns: Oracle JDK, Eclipse Temurin (Adoptium), Amazon Corretto, Microsoft Build of OpenJDK, Azul Zulu, Red Hat build of OpenJDK e GraalVM.

### Versões e ciclo de lançamento do Java

Desde 2018 o Java lança uma versão nova a cada seis meses, em março e setembro. Algumas versões recebem suporte de longo prazo (LTS): Java 8, 11, 17, 21 e 25 (lançado em setembro de 2025). A Oracle passou a lançar uma LTS a cada dois anos, com a próxima prevista para o Java 29, em setembro de 2027.

| Versão | Destaques |
|---|---|
| Java 8 (2014) | Lambdas, Streams API, `Optional`, nova API de datas `java.time` |
| Java 9 | Sistema de módulos (JPMS), `jshell` |
| Java 10 | `var` para variáveis locais |
| Java 11 (LTS) | Cliente HTTP padrão, executar arquivo único com `java Arquivo.java` |
| Java 14–16 | `switch` como expressão, records, text blocks, `instanceof` com padrão |
| Java 17 (LTS) | Sealed classes |
| Java 21 (LTS) | Virtual threads, pattern matching para `switch`, record patterns, sequenced collections |
| Java 25 (LTS) | Arquivos-fonte compactos e `main` de instância (programas simples sem classe explícita), scoped values, construtores flexíveis |

### Sintaxe básica do Java

```java
import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;

public class Relatorio {

    record Venda(String produto, String categoria, double valor) {}

    public static void main(String[] args) {
        List<Venda> vendas = List.of(
                new Venda("Teclado", "Periféricos", 150.0),
                new Venda("Mouse", "Periféricos", 80.0),
                new Venda("Monitor", "Vídeo", 1200.0));

        Map<String, Double> totalPorCategoria = vendas.stream()
                .collect(Collectors.groupingBy(Venda::categoria, Collectors.summingDouble(Venda::valor)));

        totalPorCategoria.forEach((categoria, total) -> System.out.printf("%s: %.2f%n", categoria, total));
    }
}
```

Regras importantes: cada arquivo `.java` tem no máximo uma classe pública, com o mesmo nome do arquivo; o ponto de entrada é `public static void main(String[] args)` (a partir do Java 25 também há a forma simplificada `void main()`); pacotes organizam classes em namespaces (`package com.empresa.app;`); convenções de nomes: classes em `PascalCase`, métodos e variáveis em `camelCase`, constantes em `MAIUSCULAS_COM_UNDERLINE`.

### Tipos em Java

Java tem oito tipos primitivos: `byte`, `short`, `int`, `long`, `float`, `double`, `char` e `boolean`. Todo o resto é tipo de referência (objetos). Cada primitivo tem uma classe empacotadora (`Integer`, `Long`, `Double`), e a conversão automática entre os dois chama-se autoboxing e unboxing. Comparar objetos `Integer` com `==` compara referências, não valores; use `equals`. `String` é imutável; para montar textos em laço use `StringBuilder`.

### Orientação a objetos em Java

Java tem herança simples de classes (`extends`) e implementação múltipla de interfaces (`implements`). Interfaces podem ter métodos `default` e `static` desde o Java 8, e métodos privados desde o Java 9. Classes abstratas (`abstract`) não podem ser instanciadas. `final` em classe impede herança, em método impede sobrescrita e em variável impede reatribuição. Sealed classes (`sealed ... permits`) limitam quais classes podem herdar. Records (`record`) são classes de dados imutáveis com construtor, getters, `equals`, `hashCode` e `toString` gerados.

Todo objeto herda de `java.lang.Object`, que define `equals`, `hashCode`, `toString`, `getClass`, `wait`, `notify`. O contrato entre `equals` e `hashCode` exige que objetos iguais tenham o mesmo hash; quebrar esse contrato faz `HashMap` e `HashSet` falharem.

### Coleções em Java

| Interface | Implementações principais | Características |
|---|---|---|
| `List` | `ArrayList`, `LinkedList` | Ordenada, aceita repetidos, acesso por índice |
| `Set` | `HashSet`, `LinkedHashSet`, `TreeSet` | Sem repetidos; Tree mantém ordenação |
| `Map` | `HashMap`, `LinkedHashMap`, `TreeMap` | Pares chave-valor |
| `Queue` / `Deque` | `ArrayDeque`, `PriorityQueue` | Filas e pilhas |
| Concorrentes | `ConcurrentHashMap`, `CopyOnWriteArrayList`, `BlockingQueue` | Seguras para várias threads |

`List.of`, `Set.of` e `Map.of` criam coleções imutáveis. `Collections.unmodifiableList` cria uma visão somente leitura.

### Streams e lambdas

A Streams API (Java 8) processa coleções de forma declarativa com operações intermediárias preguiçosas (`filter`, `map`, `flatMap`, `sorted`, `distinct`, `limit`) e operações terminais (`collect`, `forEach`, `reduce`, `count`, `anyMatch`, `toList`). Lambdas (`x -> x * 2`) e referências de método (`String::toUpperCase`) implementam interfaces funcionais como `Function`, `Predicate`, `Consumer`, `Supplier` e `BiFunction`. Streams paralelos (`parallelStream`) dividem o trabalho no ForkJoinPool, mas só compensam para grandes volumes e operações sem estado compartilhado.

### Exceções em Java

A hierarquia parte de `Throwable`, com `Error` (problemas graves da JVM, como `OutOfMemoryError`) e `Exception`. `Exception` se divide em exceções verificadas (checked, como `IOException` e `SQLException`, que precisam ser tratadas ou declaradas com `throws`) e não verificadas (`RuntimeException`, como `NullPointerException`, `IllegalArgumentException`, `IndexOutOfBoundsException`). O bloco try-with-resources (`try (var in = Files.newBufferedReader(caminho)) { ... }`) fecha automaticamente recursos que implementam `AutoCloseable`.

### Concorrência em Java

Java tem threads desde a primeira versão. O pacote `java.util.concurrent` traz `ExecutorService`, pools de threads, `Future`, `CompletableFuture` (composição assíncrona), locks (`ReentrantLock`, `ReadWriteLock`), sincronizadores (`CountDownLatch`, `Semaphore`, `CyclicBarrier`), coleções concorrentes e tipos atômicos (`AtomicInteger`). A palavra `synchronized` cria seções críticas e `volatile` garante visibilidade entre threads. As virtual threads (Java 21) são threads leves gerenciadas pela JVM: permitem milhões de tarefas bloqueantes simultâneas com código sequencial simples, usando `Executors.newVirtualThreadPerTaskExecutor()` ou `Thread.ofVirtual().start(...)`.

### Coleta de lixo na JVM

A JVM oferece vários coletores: Serial (aplicações pequenas), Parallel (vazão máxima), G1 (padrão desde o Java 9, equilibra latência e vazão dividindo o heap em regiões), ZGC e Shenandoah (pausas de poucos milissegundos mesmo com heaps de terabytes). Parâmetros comuns: `-Xms` e `-Xmx` (heap inicial e máximo), `-XX:+UseZGC`, `-XX:MaxRAMPercentage` (útil em containers). Ferramentas de diagnóstico: `jcmd`, `jstack` (dump de threads), `jmap` (dump de heap), Java Flight Recorder e JDK Mission Control, VisualVM.

### Build e dependências em Java

- **Maven:** usa `pom.xml`, ciclo de vida padronizado (`validate`, `compile`, `test`, `package`, `verify`, `install`, `deploy`), convenção de pastas `src/main/java` e `src/test/java`, dependências do Maven Central identificadas por `groupId:artifactId:version`.
- **Gradle:** usa scripts em Kotlin (`build.gradle.kts`) ou Groovy, é incremental e tem cache de build; é o padrão no Android.
- Comandos comuns: `mvn clean package`, `mvn test`, `./gradlew build`, `./gradlew test`.

### Ecossistema Java

- **Frameworks web e de serviços:** Spring Boot, Quarkus, Micronaut, Jakarta EE (antigo Java EE), Helidon, Vert.x.
- **Persistência:** JPA com Hibernate, Spring Data, jOOQ, MyBatis, JDBC.
- **Testes:** JUnit 5, Mockito, AssertJ, Testcontainers, REST Assured.
- **Logs:** SLF4J com Logback ou Log4j 2. A vulnerabilidade Log4Shell (CVE-2021-44228, dezembro de 2021) no Log4j 2 permitia execução remota de código e é um caso clássico de risco na cadeia de suprimentos.
- **IDEs:** IntelliJ IDEA, Eclipse, VS Code com extensões Java, NetBeans.

## Linguagem Kotlin

### Origem e características do Kotlin

O Kotlin foi criado pela JetBrains e lançado em versão estável em 2016. Em 2019 o Google declarou o Kotlin a linguagem preferida para Android. É uma linguagem com tipagem estática, concisa, totalmente interoperável com Java (chama e é chamada por código Java), que compila para bytecode da JVM, para JavaScript, para WebAssembly e para código nativo (Kotlin/Native). Kotlin Multiplatform permite compartilhar lógica entre Android, iOS, desktop e web, e o Compose Multiplatform compartilha também a interface.

### Recursos principais do Kotlin

- **Segurança contra nulos:** `String` não aceita nulo; `String?` aceita. Operadores: chamada segura `?.`, Elvis `?:` (valor padrão) e `!!` (afirma que não é nulo, lança exceção se for).
- **`val` e `var`:** `val` é imutável (como `final`), `var` é mutável.
- **Data classes:** `data class Usuario(val nome: String, val email: String)` gera `equals`, `hashCode`, `toString` e `copy`.
- **Sealed classes e `when`:** hierarquias fechadas com verificação exaustiva.
- **Funções de extensão:** acrescentam métodos a classes existentes sem herança, como `fun String.semAcentos(): String`.
- **Funções de escopo:** `let`, `run`, `with`, `apply`, `also`.
- **Corrotinas:** concorrência estruturada com `suspend`, `launch`, `async`, `Flow` e escopos que cancelam tarefas filhas automaticamente.
- **Argumentos nomeados e valores padrão**, tornando sobrecargas desnecessárias.

```kotlin
data class Pedido(val id: Int, val cliente: String?, val valor: Double)

sealed interface Resultado {
    data class Sucesso(val total: Double) : Resultado
    data class Falha(val motivo: String) : Resultado
}

fun fechar(pedidos: List<Pedido>): Resultado =
    if (pedidos.isEmpty()) Resultado.Falha("Nenhum pedido")
    else Resultado.Sucesso(pedidos.sumOf { it.valor })

fun main() {
    val pedidos = listOf(Pedido(1, "Ana", 99.9), Pedido(2, null, 45.0))
    pedidos.forEach { println("${it.id}: ${it.cliente ?: "sem cliente"}") }
    when (val r = fechar(pedidos)) {
        is Resultado.Sucesso -> println("Total: ${r.total}")
        is Resultado.Falha -> println("Erro: ${r.motivo}")
    }
}
```

### Kotlin no back-end e no Android

No Android, Kotlin é usado com Jetpack Compose (interface declarativa), ViewModel, Room (banco SQLite), Hilt (injeção de dependência) e corrotinas. No back-end, Kotlin funciona com Spring Boot (suporte oficial), Ktor (framework da JetBrains) e Micronaut. O build normalmente usa Gradle com Kotlin DSL.

## Outras linguagens da JVM

- **Scala:** combina orientação a objetos e programação funcional avançada; usada no Apache Spark e em sistemas com Akka/Pekko.
- **Groovy:** linguagem dinâmica, usada em scripts do Gradle e do Jenkins.
- **Clojure:** dialeto de Lisp funcional e imutável.

## Perguntas frequentes sobre Java e Kotlin

### Qual é a diferença entre JDK, JRE e JVM?

A JVM executa o bytecode. O JRE é a JVM mais as bibliotecas para rodar programas. O JDK é o JRE mais as ferramentas para desenvolver, como o compilador `javac`. Para programar, instale um JDK.

### Qual versão do Java usar em um projeto novo?

Use a versão LTS mais recente suportada pelo seu framework. Em 2026 isso significa Java 25 (LTS de setembro de 2025) ou, no mínimo, Java 21. O Spring Boot 3 exige Java 17 ou superior.

### O que é NullPointerException e como evitar?

É a exceção lançada ao chamar um método ou acessar um campo de uma referência nula. Evite com validação de entrada (`Objects.requireNonNull`), `Optional` em retornos que podem não ter valor, anotações de nulidade (`@Nullable`, `@NonNull`) com análise estática, e inicialização de coleções vazias em vez de `null`. Em Kotlin, o sistema de tipos impede a maior parte desses erros.

### Qual a diferença entre interface e classe abstrata em Java?

Uma classe pode implementar várias interfaces, mas herdar de apenas uma classe abstrata. Interfaces definem um contrato (e podem ter métodos `default`), sem estado de instância. Classes abstratas podem ter campos, construtores e métodos com implementação parcial. Use interface para capacidades ("é comparável", "é serializável") e classe abstrata para compartilhar estado e comportamento entre classes muito próximas.

### Vale a pena usar Kotlin em vez de Java?

Kotlin reduz código repetitivo, elimina boa parte dos erros de nulo e tem corrotinas e funções de extensão. Java evoluiu bastante (records, `var`, pattern matching, virtual threads) e tem mais profissionais disponíveis. Para Android, Kotlin é o padrão. No back-end, as duas são boas escolhas e convivem no mesmo projeto.

### O que são virtual threads?

São threads leves do Java 21 gerenciadas pela JVM, não pelo sistema operacional. Quando uma virtual thread bloqueia em I/O, a JVM a desmonta da thread do sistema (carrier) e usa essa thread para outra tarefa. Isso permite escrever código bloqueante simples e ainda assim atender um número enorme de requisições simultâneas, sem precisar de programação reativa.

### Quais são os principais frameworks Java?

Os principais frameworks e bibliotecas do ecossistema Java, por finalidade, são:

- **Spring Boot:** o framework mais usado no back-end Java. Cria APIs REST, aplicações web e microsserviços com configuração automática e servidor embutido, e se integra ao ecossistema Spring (Spring Data, Spring Security, Spring Cloud, Spring Batch).
- **Quarkus:** framework da Red Hat feito para containers e Kubernetes, com inicialização rápida, pouco consumo de memória e compilação nativa com GraalVM.
- **Micronaut:** faz a injeção de dependência em tempo de compilação, o que reduz memória e tempo de inicialização; bom para microsserviços e funções serverless.
- **Jakarta EE:** conjunto de especificações padrão (o antigo Java EE: Servlets, JPA, CDI, JAX-RS) executado em servidores como WildFly, Payara, Open Liberty e GlassFish.
- **Helidon:** framework da Oracle para microsserviços, nas versões SE (leve) e MP (MicroProfile).
- **Vert.x:** toolkit reativo orientado a eventos, para aplicações com muitas conexões simultâneas.
- **Javalin:** micro framework simples para APIs pequenas.
- **Hibernate (JPA), Spring Data, jOOQ e MyBatis:** acesso a banco de dados.
- **JUnit 5, Mockito e Testcontainers:** testes automatizados.
- **JavaFX e Swing:** interfaces desktop.
- **Android SDK com Jetpack:** aplicativos Android, hoje com Kotlin como linguagem preferida.

Para começar um back-end Java hoje, a escolha mais comum é o Spring Boot. Quarkus e Micronaut se destacam quando tempo de inicialização e memória em containers pesam no custo.

### Quais são os principais frameworks Kotlin?

- **Ktor:** framework da JetBrains para servidores e clientes HTTP assíncronos, baseado em corrotinas.
- **Spring Boot:** tem suporte oficial a Kotlin e é muito usado em back-ends Kotlin.
- **Jetpack Compose:** interface declarativa para Android.
- **Kotlin Multiplatform e Compose Multiplatform:** compartilham lógica e interface entre Android, iOS, desktop e web.
- **Exposed:** biblioteca de acesso a SQL da JetBrains.
- **kotlinx.coroutines e kotlinx.serialization:** concorrência e serialização (JSON e outros formatos).
- **Koin:** injeção de dependência leve.
