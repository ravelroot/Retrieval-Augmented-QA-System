# Linguagens C e C++
> As linguagens de sistemas que estão por baixo de sistemas operacionais, bancos de dados, navegadores, motores de jogos e dos interpretadores de outras linguagens.

## Linguagem C

### Origem e características do C

A linguagem C foi criada por Dennis Ritchie nos Laboratórios Bell entre 1969 e 1973 para reescrever o sistema operacional Unix. É uma linguagem compilada, imperativa, procedural, com tipagem estática e fraca e gerenciamento manual de memória. O C é pequeno: poucas palavras-chave, uma biblioteca padrão enxuta e acesso direto a endereços de memória por ponteiros. Por isso ele é usado em kernels (Linux, partes do Windows e do macOS), sistemas embarcados e firmware, bancos de dados (SQLite, PostgreSQL, Redis), interpretadores (CPython, Ruby MRI, PHP, Lua) e bibliotecas de base (OpenSSL, zlib, curl).

### Padrões da linguagem C

O C é padronizado pela ISO. As versões são conhecidas pelo ano: C89/C90 (ANSI C), C99 (`//` comentários de linha, `stdint.h`, `bool`, declarações no meio do bloco, arrays de tamanho variável), C11 (threads, atomics, `_Generic`, `static_assert`), C17 (correções) e C23 (publicado como ISO/IEC 9899:2024), que trouxe `nullptr`, `true` e `false` como palavras-chave, `typeof`, `constexpr` para objetos, atributos como `[[nodiscard]]` e literais binários.

### Compilação em C

O processo de build em C tem quatro etapas: pré-processamento (o pré-processador expande `#include` e `#define`), compilação (gera assembly), montagem (gera arquivos objeto `.o` ou `.obj`) e ligação (o linker junta os objetos e as bibliotecas em um executável). Os compiladores mais usados são GCC, Clang (LLVM) e MSVC (Microsoft). Projetos maiores usam Make, CMake, Meson ou Ninja para automatizar o build.

```c
#include <stdio.h>
#include <stdlib.h>

typedef struct {
    char nome[50];
    int idade;
} Pessoa;

int main(void) {
    int n = 3;
    Pessoa *pessoas = malloc(n * sizeof(Pessoa));
    if (pessoas == NULL) {
        return 1;
    }
    for (int i = 0; i < n; i++) {
        snprintf(pessoas[i].nome, sizeof pessoas[i].nome, "Pessoa %d", i + 1);
        pessoas[i].idade = 20 + i;
    }
    for (int i = 0; i < n; i++) {
        printf("%s tem %d anos\n", pessoas[i].nome, pessoas[i].idade);
    }
    free(pessoas);
    return 0;
}
```

Para compilar com GCC: `gcc -Wall -Wextra -O2 -o pessoas pessoas.c`. A opção `-Wall -Wextra` ativa avisos, `-O2` liga otimizações e `-g` inclui informações de depuração.

### Ponteiros em C

Um ponteiro guarda um endereço de memória. O operador `&` obtém o endereço de uma variável e o operador `*` acessa o valor no endereço (desreferencia). Arrays em C decaem para ponteiros para o primeiro elemento quando passados a funções, por isso funções que recebem arrays normalmente recebem também o tamanho. Aritmética de ponteiros avança em múltiplos do tamanho do tipo: `p + 1` em um `int *` avança 4 bytes em plataformas onde `int` tem 4 bytes. Ponteiro para função permite passar funções como parâmetro, como no `qsort` da biblioteca padrão. `void *` é um ponteiro genérico, usado por `malloc` e `memcpy`.

### Strings em C

Em C, uma string é um array de `char` terminado pelo caractere nulo `'\0'`. Não existe tipo string nativo. Funções como `strcpy`, `strcat` e `gets` não verificam limites e causam estouros de buffer; prefira `snprintf`, `strncpy` com cuidado, `strlcpy` onde existir, e nunca use `gets` (removida no C11). O tamanho de uma string é obtido com `strlen`, que percorre até o `'\0'`, em O(n).

### Memória dinâmica em C

As funções de memória dinâmica ficam em `stdlib.h`: `malloc(tamanho)` aloca bytes não inicializados, `calloc(qtd, tamanho)` aloca e zera, `realloc(ptr, novo)` redimensiona e `free(ptr)` libera. Sempre verifique se o retorno é `NULL`, libere exatamente uma vez o que alocou e anule o ponteiro após o `free` para evitar uso após liberação. Ferramentas como Valgrind, AddressSanitizer (`-fsanitize=address`) e UndefinedBehaviorSanitizer (`-fsanitize=undefined`) detectam vazamentos, acessos inválidos e comportamento indefinido.

### Comportamento indefinido

Comportamento indefinido (undefined behavior, UB) é qualquer operação para a qual o padrão do C não define resultado: acessar fora dos limites de um array, desreferenciar ponteiro nulo, estouro de inteiro com sinal, ler variável não inicializada, modificar a mesma variável duas vezes sem ponto de sequência. O compilador pode assumir que UB nunca acontece e otimizar com base nisso, o que gera bugs difíceis de diagnosticar. É uma das principais diferenças de segurança entre C/C++ e linguagens como Rust, Go e Java.

### Structs, unions, enums e o pré-processador

- `struct` agrupa campos de tipos diferentes; o compilador pode inserir preenchimento (padding) para alinhamento.
- `union` sobrepõe campos na mesma memória; só um é válido por vez.
- `enum` define constantes inteiras nomeadas.
- `typedef` cria apelidos para tipos.
- O pré-processador trata diretivas como `#include`, `#define` (macros), `#ifdef`, `#ifndef` e `#pragma once`. Include guards (`#ifndef ARQUIVO_H` / `#define ARQUIVO_H` / `#endif`) impedem a inclusão dupla de cabeçalhos.
- `static` em uma função ou variável global limita a visibilidade ao arquivo; `extern` declara algo definido em outro arquivo; `const` impede modificação; `volatile` impede que o compilador otimize acessos (usado em registradores de hardware).

## Linguagem C++

### Origem e características do C++

O C++ foi criado por Bjarne Stroustrup a partir de 1979, inicialmente como "C com classes". É uma linguagem compilada, multiparadigma (procedural, orientada a objetos, genérica e funcional), com tipagem estática e foco em abstrações de custo zero: você não paga em desempenho pelo que não usa. É usada em motores de jogos (Unreal Engine), navegadores (Chrome, Firefox), bancos de dados (MySQL, MongoDB), sistemas financeiros de baixa latência, compiladores (LLVM), aplicações gráficas (Adobe), robótica, sistemas embarcados e computação científica.

### Padrões do C++

| Padrão | Principais novidades |
|---|---|
| C++98/03 | Primeira norma ISO, STL (contêineres, iteradores, algoritmos), templates |
| C++11 | `auto`, lambdas, move semantics e referências `&&`, `nullptr`, `unique_ptr`/`shared_ptr`, threads, `constexpr`, range-for, `enum class` |
| C++14 | Lambdas genéricas, `make_unique`, inferência de retorno |
| C++17 | `std::optional`, `std::variant`, `std::string_view`, structured bindings, `if constexpr`, algoritmos paralelos, `std::filesystem` |
| C++20 | Concepts, Ranges, Coroutines, Modules, operador `<=>` (spaceship), `std::span`, `std::format` |
| C++23 | `std::expected`, `std::print`, `std::mdspan`, `import std;`, deducing this |
| C++26 | Reflexão estática, contratos, `std::execution` (senders/receivers), entre outros |

### Classes, construtores e destrutores em C++

```cpp
#include <iostream>
#include <memory>
#include <string>
#include <vector>

class Forma {
public:
    virtual ~Forma() = default;
    virtual double area() const = 0;
    virtual std::string nome() const = 0;
};

class Retangulo : public Forma {
public:
    Retangulo(double largura, double altura) : largura_(largura), altura_(altura) {}
    double area() const override { return largura_ * altura_; }
    std::string nome() const override { return "Retângulo"; }
private:
    double largura_;
    double altura_;
};

class Circulo : public Forma {
public:
    explicit Circulo(double raio) : raio_(raio) {}
    double area() const override { return 3.14159265358979 * raio_ * raio_; }
    std::string nome() const override { return "Círculo"; }
private:
    double raio_;
};

int main() {
    std::vector<std::unique_ptr<Forma>> formas;
    formas.push_back(std::make_unique<Retangulo>(3, 4));
    formas.push_back(std::make_unique<Circulo>(2));
    for (const auto& f : formas) {
        std::cout << f->nome() << ": " << f->area() << '\n';
    }
}
```

Em C++, `virtual` habilita polimorfismo dinâmico por meio de uma tabela de funções virtuais (vtable); `= 0` declara uma função virtual pura, o que torna a classe abstrata; `override` pede ao compilador para confirmar que o método sobrescreve um virtual; o destrutor de uma classe base polimórfica deve ser virtual para que o destrutor da classe derivada seja chamado. Modificadores de acesso: `public`, `protected`, `private`. `struct` e `class` são iguais, exceto que em `struct` o acesso padrão é público.

### Regra dos três, dos cinco e do zero

Se uma classe C++ precisa definir manualmente o destrutor, o construtor de cópia ou o operador de atribuição de cópia, quase sempre precisa definir os três (regra dos três). Com o C++11, entram também o construtor de movimento e a atribuição de movimento (regra dos cinco). A regra do zero recomenda não definir nenhum deles e deixar a classe usar membros que já gerenciam recursos sozinhos (`std::string`, `std::vector`, `std::unique_ptr`).

### Move semantics

Move semantics, introduzida no C++11, permite transferir os recursos de um objeto temporário (ou marcado com `std::move`) para outro sem copiar. Uma referência rvalue (`T&&`) se liga a temporários. Mover um `std::vector` com um milhão de elementos copia apenas três ponteiros, em vez de um milhão de elementos.

### Templates e programação genérica

Templates permitem escrever funções e classes parametrizadas por tipo, resolvidas em tempo de compilação. A STL é construída com templates. Concepts (C++20) restringem os tipos aceitos por um template e produzem mensagens de erro legíveis.

```cpp
#include <concepts>

template <typename T>
concept Numerico = std::integral<T> || std::floating_point<T>;

template <Numerico T>
T soma(T a, T b) {
    return a + b;
}
```

### STL: contêineres, iteradores e algoritmos

| Contêiner | Estrutura | Uso |
|---|---|---|
| `std::vector` | Array dinâmico | Padrão para sequências |
| `std::array` | Array de tamanho fixo | Tamanho conhecido em compilação |
| `std::deque` | Fila de duas pontas | Inserção nas duas pontas |
| `std::list` | Lista duplamente ligada | Inserções no meio com iterador |
| `std::map` / `std::set` | Árvore rubro-negra | Chaves ordenadas, O(log n) |
| `std::unordered_map` / `std::unordered_set` | Tabela hash | Busca média O(1) |
| `std::priority_queue` | Heap | Fila de prioridade |
| `std::string` | Sequência de caracteres | Texto |

Os algoritmos da STL (`std::sort`, `std::find`, `std::transform`, `std::accumulate`, `std::count_if`) trabalham sobre pares de iteradores. Com Ranges (C++20) é possível escrever `std::ranges::sort(v)` e compor visões preguiçosas: `v | std::views::filter(pred) | std::views::transform(f)`.

### Gerenciamento de memória moderno em C++

No C++ moderno evita-se `new` e `delete` diretos. Use `std::make_unique<T>()` para posse exclusiva, `std::make_shared<T>()` quando a posse é realmente compartilhada, referências e `std::span` para acesso sem posse, e contêineres da STL para coleções. O RAII garante que arquivos, sockets, locks (`std::lock_guard`, `std::scoped_lock`) e memória sejam liberados no fim do escopo, inclusive quando uma exceção é lançada.

### Concorrência em C++

A biblioteca padrão oferece `std::thread`, `std::jthread` (C++20, junta automaticamente), `std::mutex`, `std::atomic`, `std::condition_variable`, `std::async` e `std::future`. Corrotinas (C++20) são a base para código assíncrono com `co_await`, `co_yield` e `co_return`, normalmente usadas por bibliotecas como Asio.

### Build, pacotes e ferramentas em C++

- **CMake:** gerador de build mais usado; descreve alvos em `CMakeLists.txt` e gera projetos para Make, Ninja ou Visual Studio.
- **Gerenciadores de pacotes:** vcpkg (Microsoft) e Conan.
- **Compiladores:** GCC (`g++`), Clang (`clang++`) e MSVC (`cl.exe`).
- **Qualidade:** clang-tidy (análise estática), clang-format (formatação), cppcheck, sanitizers (ASan, UBSan, TSan) e Valgrind.
- **Testes:** GoogleTest, Catch2 e doctest.
- **Bibliotecas comuns:** Boost, Qt (interfaces gráficas), fmt, spdlog, Eigen, OpenCV.

### C++ e segurança de memória

Por permitir acesso direto à memória, C e C++ estão sujeitos a estouros de buffer, uso após liberação e comportamento indefinido. Agências de segurança, como a CISA e a NSA dos Estados Unidos, recomendaram a migração gradual para linguagens com segurança de memória (memory-safe) em código novo. No C++, as mitigações são usar a biblioteca padrão em vez de arrays e ponteiros crus, `std::span`, `at()` com checagem, ponteiros inteligentes, sanitizers, análise estática e as C++ Core Guidelines.

## C versus C++

| Aspecto | C | C++ |
|---|---|---|
| Paradigma | Procedural | Multiparadigma (OO, genérico, funcional) |
| Memória | `malloc`/`free` | RAII, ponteiros inteligentes, contêineres |
| Strings | `char[]` com `'\0'` | `std::string`, `std::string_view` |
| Erros | Códigos de retorno, `errno` | Exceções, `std::expected`, códigos |
| Genéricos | Macros e `void *` | Templates e concepts |
| Biblioteca | Pequena | STL extensa |
| Uso típico | Kernel, embarcados, bibliotecas com ABI estável | Jogos, navegadores, alto desempenho, aplicações grandes |

## Perguntas frequentes sobre C e C++

### O que é um ponteiro?

Um ponteiro é uma variável que guarda um endereço de memória. Em C e C++ ele permite passar grandes estruturas sem copiar, alterar variáveis de quem chamou a função, alocar memória dinâmica e montar estruturas como listas ligadas e árvores. O risco é acessar endereços inválidos.

### O que é segmentation fault?

Segmentation fault (falha de segmentação) é o erro que o sistema operacional gera quando o programa acessa memória que não pode acessar, como desreferenciar um ponteiro nulo, um ponteiro já liberado ou um índice fora dos limites. Use um depurador (gdb, lldb, Visual Studio) e AddressSanitizer para encontrar a linha exata.

### Devo aprender C antes de C++?

Não é obrigatório. Aprender C ensina como a memória e os ponteiros funcionam de verdade. Para quem vai trabalhar com C++, é melhor aprender diretamente o C++ moderno (C++17 ou superior) com STL, RAII e ponteiros inteligentes, evitando hábitos de C como `malloc` e arrays crus.

### O que é o header (.h) e o arquivo fonte (.c/.cpp)?

O arquivo de cabeçalho (`.h` ou `.hpp`) contém declarações: protótipos de funções, structs, classes e constantes, para serem incluídas por outros arquivos. O arquivo fonte (`.c` ou `.cpp`) contém as definições, isto é, a implementação. Essa separação permite compilar cada arquivo independentemente e ligar tudo no final. Os Modules do C++20 são a alternativa moderna aos headers.

### Qual a diferença entre stack e heap em C++?

Objetos declarados como variáveis locais ficam na pilha e são destruídos automaticamente no fim do escopo. Objetos criados com `new` ou por `make_unique`/`make_shared` ficam no heap e vivem até serem liberados. Em C++ moderno, prefira a pilha e os contêineres; use o heap para objetos grandes, polimórficos ou com tempo de vida flexível, sempre por meio de ponteiros inteligentes.

### Quais são as principais bibliotecas e frameworks de C e C++?

C e C++ trabalham mais com bibliotecas do que com frameworks completos. As principais, por finalidade, são:

- **STL e Boost:** a biblioteca padrão do C++ (contêineres, algoritmos, threads) e o conjunto Boost, que serve de laboratório para recursos que depois entram no padrão.
- **Qt:** framework para interfaces gráficas multiplataforma (desktop, embarcados e mobile), com sinais e slots, rede e banco de dados.
- **Unreal Engine:** engine de jogos em C++ usada em jogos de alto nível gráfico.
- **SDL e SFML:** bibliotecas para jogos 2D, multimídia e janelas.
- **OpenCV:** visão computacional e processamento de imagens.
- **CUDA:** programação de GPUs NVIDIA para computação paralela e IA.
- **Arduino, ESP-IDF e Zephyr:** frameworks para microcontroladores e sistemas embarcados.
- **gRPC e Protocol Buffers:** comunicação entre serviços.
- **Drogon e Crow:** frameworks web em C++ para APIs de alto desempenho.
- **GoogleTest e Catch2:** testes automatizados.
