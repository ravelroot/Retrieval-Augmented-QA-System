# Go, Rust e Swift
> Três linguagens compiladas e modernas: Go para serviços e infraestrutura de nuvem, Rust para desempenho com segurança de memória e Swift para o ecossistema Apple.

## Linguagem Go

### Origem e características do Go

O Go (também chamado Golang) foi criado no Google por Robert Griesemer, Rob Pike e Ken Thompson e lançado em 2009, com versão 1.0 em 2012. Foi projetado para ser simples, compilar rápido e facilitar a concorrência em servidores. É uma linguagem compilada para binários nativos estáticos (um único executável sem dependências), com tipagem estática, coleta de lixo de baixa latência, concorrência com goroutines e canais e uma biblioteca padrão forte para rede e HTTP. Grande parte da infraestrutura de nuvem é escrita em Go: Docker, Kubernetes, Terraform, Prometheus, etcd, Consul, Vault, Grafana (back-end), Hugo e CockroachDB.

Go lança duas versões por ano (fevereiro e agosto) e tem uma promessa de compatibilidade: código escrito para Go 1 continua compilando nas versões seguintes. Genéricos chegaram no Go 1.18 (2022).

### Sintaxe do Go

```go
package main

import (
	"encoding/json"
	"errors"
	"fmt"
	"log"
	"net/http"
)

type Produto struct {
	ID    int     `json:"id"`
	Nome  string  `json:"nome"`
	Preco float64 `json:"preco"`
}

var ErrNaoEncontrado = errors.New("produto não encontrado")

type Repositorio interface {
	Buscar(id int) (Produto, error)
}

type memoria map[int]Produto

func (m memoria) Buscar(id int) (Produto, error) {
	p, ok := m[id]
	if !ok {
		return Produto{}, ErrNaoEncontrado
	}
	return p, nil
}

func main() {
	repo := memoria{1: {ID: 1, Nome: "Teclado", Preco: 150}}
	http.HandleFunc("GET /produtos/{id}", func(w http.ResponseWriter, r *http.Request) {
		var id int
		if _, err := fmt.Sscan(r.PathValue("id"), &id); err != nil {
			http.Error(w, "id inválido", http.StatusBadRequest)
			return
		}
		p, err := repo.Buscar(id)
		if errors.Is(err, ErrNaoEncontrado) {
			http.Error(w, err.Error(), http.StatusNotFound)
			return
		}
		w.Header().Set("Content-Type", "application/json")
		json.NewEncoder(w).Encode(p)
	})
	log.Fatal(http.ListenAndServe(":8080", nil))
}
```

Características visíveis no exemplo: `:=` declara e infere o tipo; funções retornam vários valores; erros são valores comparados com `errors.Is` e `errors.As`; nomes que começam com letra maiúscula são exportados (públicos) e com minúscula são privados ao pacote; tags de struct (`json:"nome"`) controlam a serialização; o roteador padrão (`net/http`) aceita método e parâmetros de caminho desde o Go 1.22.

### Tipos, structs e interfaces em Go

Go não tem classes nem herança. Structs agrupam dados e métodos são declarados com um receptor (`func (m memoria) Buscar`). Receptores por ponteiro (`func (c *Conta) Depositar`) permitem alterar o valor. Composição é feita por incorporação (embedding) de structs. Interfaces são satisfeitas implicitamente: qualquer tipo que tenha os métodos da interface a implementa, sem declarar `implements` (tipagem estrutural). Interfaces pequenas são a regra (`io.Reader`, `io.Writer`, `fmt.Stringer`, `error`). Slices (`[]int`) são visões dinâmicas sobre arrays, criadas com `make` e aumentadas com `append`; maps são tabelas hash (`map[string]int`).

### Concorrência em Go: goroutines e canais

Uma goroutine é uma função executada de forma concorrente com `go f()`. Goroutines são leves (começam com poucos KB de pilha) e o runtime as distribui entre as threads do sistema. Canais (`chan T`) transmitem valores entre goroutines e sincronizam a comunicação; canais com buffer (`make(chan T, 10)`) permitem enviar sem esperar até o buffer encher. `select` espera em vários canais. O pacote `sync` oferece `WaitGroup`, `Mutex`, `RWMutex` e `Once`; `sync/atomic` oferece operações atômicas; `context.Context` propaga cancelamento e prazos (deadlines) entre chamadas, e deve ser o primeiro parâmetro de funções que fazem I/O.

```go
func processar(ctx context.Context, ids []int) []string {
	resultados := make(chan string, len(ids))
	var wg sync.WaitGroup
	for _, id := range ids {
		wg.Add(1)
		go func(id int) {
			defer wg.Done()
			select {
			case <-ctx.Done():
				return
			case resultados <- fmt.Sprintf("item %d ok", id):
			}
		}(id)
	}
	wg.Wait()
	close(resultados)
	var saida []string
	for r := range resultados {
		saida = append(saida, r)
	}
	return saida
}
```

O detector de corridas (`go test -race`, `go run -race`) encontra acessos concorrentes não sincronizados.

### Ferramentas do Go

- `go mod init`, `go mod tidy`: módulos e dependências (`go.mod` e `go.sum`).
- `go build`, `go run`, `go test`, `go vet`, `go fmt` (formatação oficial, sem discussão de estilo).
- `go test -bench`, `go test -cover`, fuzzing nativo (`go test -fuzz`).
- `pprof` para perfil de CPU e memória.
- Compilação cruzada simples: `GOOS=linux GOARCH=arm64 go build`.
- Frameworks e bibliotecas: Gin, Echo, Fiber, chi (roteadores HTTP), GORM e sqlc (banco de dados), Cobra (CLIs), Viper (configuração), testify (asserções), zap e `log/slog` (logs estruturados).

### Quando usar Go

Go é indicado para microsserviços, APIs, ferramentas de linha de comando, proxies, agentes de infraestrutura e sistemas com muita concorrência de I/O. É menos indicado para interfaces gráficas, para código que exige controle fino de memória sem GC e para domínios que se beneficiam de abstrações muito ricas.

## Linguagem Rust

### Origem e características do Rust

O Rust começou como projeto pessoal de Graydon Hoare, foi patrocinado pela Mozilla e teve a versão 1.0 em 2015. Hoje é mantido pela Rust Foundation. É uma linguagem de sistemas compilada (via LLVM), com tipagem estática forte, abstrações de custo zero e segurança de memória garantida em tempo de compilação, sem coletor de lixo, por meio de ownership e borrowing. O compilador também impede corridas de dados entre threads. Rust é usado no kernel Linux (drivers), no Windows, no Android, no Firefox, em ferramentas de desenvolvimento (Ruff, uv, Biome, SWC, Turbopack), em bancos e infraestrutura (TiKV, Firecracker da AWS, Cloudflare Pingora), em WebAssembly e em blockchains. Novas versões saem a cada seis semanas e as edições (2015, 2018, 2021, 2024) agrupam mudanças maiores sem quebrar código antigo.

### Ownership, borrowing e lifetimes

1. Cada valor tem um único dono (owner).
2. Quando o dono sai de escopo, o valor é liberado (drop).
3. Atribuir ou passar o valor move a posse; o dono anterior não pode mais usá-lo, a não ser que o tipo implemente `Copy` (inteiros, booleanos) ou seja clonado com `.clone()`.
4. É possível emprestar o valor por referência: várias referências imutáveis (`&T`) ou uma única referência mutável (`&mut T`) ao mesmo tempo.
5. Referências nunca podem viver mais que o valor referenciado; lifetimes (`'a`) descrevem essas relações quando o compilador não consegue inferir.

```rust
use std::collections::HashMap;
use std::fmt;

#[derive(Debug, Clone, PartialEq)]
enum Status {
    Ativo,
    Bloqueado { motivo: String },
}

#[derive(Debug)]
struct Conta {
    titular: String,
    saldo: i64,
    status: Status,
}

#[derive(Debug)]
enum ErroConta {
    SaldoInsuficiente { disponivel: i64 },
    Bloqueada(String),
}

impl fmt::Display for ErroConta {
    fn fmt(&self, f: &mut fmt::Formatter) -> fmt::Result {
        match self {
            ErroConta::SaldoInsuficiente { disponivel } => write!(f, "saldo insuficiente: {disponivel}"),
            ErroConta::Bloqueada(m) => write!(f, "conta bloqueada: {m}"),
        }
    }
}

impl Conta {
    fn sacar(&mut self, valor: i64) -> Result<i64, ErroConta> {
        if let Status::Bloqueado { motivo } = &self.status {
            return Err(ErroConta::Bloqueada(motivo.clone()));
        }
        if valor > self.saldo {
            return Err(ErroConta::SaldoInsuficiente { disponivel: self.saldo });
        }
        self.saldo -= valor;
        Ok(self.saldo)
    }
}

fn main() {
    let mut contas: HashMap<u32, Conta> = HashMap::new();
    contas.insert(1, Conta { titular: "Ana".into(), saldo: 500, status: Status::Ativo });
    if let Some(conta) = contas.get_mut(&1) {
        match conta.sacar(800) {
            Ok(saldo) => println!("{} agora tem {saldo}", conta.titular),
            Err(e) => println!("Erro: {e}"),
        }
    }
}
```

### Tipos, traits e genéricos em Rust

Structs e enums (com dados em cada variante) são os tipos principais. `Option<T>` (`Some(valor)` ou `None`) substitui o nulo e `Result<T, E>` (`Ok` ou `Err`) representa operações que podem falhar. O operador `?` propaga o erro automaticamente. `match` exige tratar todos os casos. Traits definem comportamento compartilhado, como interfaces, e podem ter implementações padrão; genéricos com limites de trait (`fn maior<T: PartialOrd>(a: T, b: T) -> T`) são monomorfizados (geram código específico para cada tipo, sem custo em tempo de execução). Objetos de trait (`Box<dyn Trait>`) permitem despacho dinâmico. `derive` gera implementações de traits comuns (`Debug`, `Clone`, `PartialEq`, `Hash`, `Serialize` com serde).

### Ponteiros inteligentes e concorrência em Rust

`Box<T>` aloca no heap com dono único; `Rc<T>` conta referências em uma thread; `Arc<T>` conta referências de forma atômica entre threads; `RefCell<T>` e `Mutex<T>` permitem mutabilidade interior com verificação em runtime ou com lock. Os traits marcadores `Send` (pode ser movido entre threads) e `Sync` (pode ser compartilhado entre threads) fazem o compilador rejeitar corridas de dados. Para código assíncrono, Rust usa `async/await` com um runtime externo, sendo o Tokio o mais comum.

### Cargo e o ecossistema Rust

Cargo é o gerenciador de build e pacotes: `cargo new`, `cargo build --release`, `cargo run`, `cargo test`, `cargo bench`, `cargo doc`, `cargo fmt` (rustfmt), `cargo clippy` (linter). Dependências (crates) vêm do crates.io e são declaradas no `Cargo.toml`. Crates populares: serde (serialização), tokio (runtime assíncrono), axum e actix-web (web), reqwest (HTTP), sqlx e diesel (banco de dados), clap (CLI), anyhow e thiserror (erros), tracing (logs), rayon (paralelismo de dados).

### Unsafe em Rust

O bloco `unsafe` libera operações que o compilador não consegue verificar: desreferenciar ponteiros crus, chamar funções C via FFI, acessar estáticos mutáveis. Ele não desliga o borrow checker; apenas permite essas operações específicas. A boa prática é encapsular `unsafe` em abstrações pequenas e seguras e documentar as invariantes.

## Linguagem Swift

### Origem e características do Swift

O Swift foi criado pela Apple, com Chris Lattner como autor original, e lançado em 2014 para substituir o Objective-C. Tornou-se código aberto em 2015 e roda também em Linux e Windows. É uma linguagem compilada (LLVM), com tipagem estática forte, inferência de tipos, opcionais para tratar ausência de valor, gerenciamento de memória por ARC (Automatic Reference Counting), orientação a protocolos e concorrência estruturada com `async/await` e atores. O Swift 6 (2024) tornou a segurança contra corridas de dados verificável em tempo de compilação no modo de linguagem Swift 6.

### Sintaxe do Swift

```swift
import Foundation

enum ErroPagamento: Error {
    case valorInvalido
    case recusado(motivo: String)
}

protocol MeioDePagamento {
    var nome: String { get }
    func cobrar(_ valor: Decimal) async throws -> String
}

struct Cartao: MeioDePagamento {
    let nome = "Cartão"
    let final: String

    func cobrar(_ valor: Decimal) async throws -> String {
        guard valor > 0 else { throw ErroPagamento.valorInvalido }
        try await Task.sleep(for: .milliseconds(200))
        return "Cobrança de \(valor) aprovada no cartão final \(final)"
    }
}

actor Caixa {
    private(set) var total: Decimal = 0
    func registrar(_ valor: Decimal) { total += valor }
}

let caixa = Caixa()
let meio: any MeioDePagamento = Cartao(final: "4417")
do {
    let recibo = try await meio.cobrar(59.90)
    await caixa.registrar(59.90)
    print(recibo)
} catch ErroPagamento.recusado(let motivo) {
    print("Recusado: \(motivo)")
} catch {
    print("Falha: \(error)")
}
```

### Opcionais, valores e referências em Swift

Um opcional (`String?`) pode conter um valor ou `nil`. Formas de desembrulhar: `if let`, `guard let` (sai do escopo se for `nil`), encadeamento opcional (`usuario?.endereco?.cidade`), coalescência (`nome ?? "Anônimo"`) e desembrulho forçado `!` (lança erro fatal se for `nil`, evite). `struct` e `enum` são tipos de valor (copiados, com cópia sob demanda nas coleções) e `class` e `actor` são tipos de referência. A Apple recomenda preferir `struct`. `let` declara constantes e `var` variáveis.

### Protocolos, extensões e genéricos

Protocolos definem requisitos e podem ter implementações padrão por meio de extensões (`extension`), o que caracteriza a programação orientada a protocolos. Tipos opacos (`some View`) escondem o tipo concreto mantendo o desempenho, e tipos existenciais (`any Protocolo`) guardam qualquer tipo que conforme o protocolo. Genéricos com restrições (`func maior<T: Comparable>`) são comuns na biblioteca padrão.

### Gerenciamento de memória com ARC

O ARC conta as referências fortes de cada instância de classe e a libera quando a contagem chega a zero. Ciclos de referência (dois objetos que se referenciam, ou closures que capturam `self`) causam vazamentos; resolve-se com `weak` (referência fraca, vira `nil` quando o objeto é liberado) ou `unowned` e com listas de captura em closures (`[weak self]`).

### Concorrência no Swift

`async/await` suspende funções sem bloquear threads. `Task` cria tarefas, `async let` e `TaskGroup` executam trabalho em paralelo com cancelamento estruturado. Atores (`actor`) protegem seu estado permitindo acesso de uma tarefa por vez. `@MainActor` garante execução na thread principal, obrigatória para atualizar a interface. O protocolo `Sendable` marca tipos seguros para atravessar fronteiras de concorrência.

### Ecossistema Apple e Swift

- **SwiftUI:** framework declarativo de interfaces para iOS, iPadOS, macOS, watchOS, tvOS e visionOS.
- **UIKit e AppKit:** frameworks imperativos tradicionais de interface.
- **SwiftData e Core Data:** persistência local.
- **Combine e Observation (`@Observable`):** reatividade e atualização da interface.
- **Swift Package Manager:** gerenciador de pacotes oficial (`Package.swift`).
- **Xcode:** IDE oficial, com simuladores, Instruments (perfil) e publicação na App Store.
- **XCTest e Swift Testing:** frameworks de teste.
- **Swift no servidor:** Vapor e Hummingbird.

## Comparação entre Go, Rust e Swift

| Aspecto | Go | Rust | Swift |
|---|---|---|---|
| Memória | Coletor de lixo | Ownership, sem GC | ARC (contagem de referências) |
| Erros | Valores `error` | `Result<T, E>` e `?` | `throws`, `try`, `catch` |
| Nulo | `nil` para ponteiros, interfaces, maps | `Option<T>` | Opcionais `T?` |
| Concorrência | Goroutines e canais | Threads, `async` com Tokio, `Send`/`Sync` | `async/await`, atores |
| Curva de aprendizado | Baixa | Alta | Média |
| Uso principal | Nuvem, APIs, CLIs | Sistemas, desempenho, segurança | Apps Apple |

## Perguntas frequentes sobre Go, Rust e Swift

### Por que o Go não tem exceções?

Os criadores do Go preferiram tratar erros como valores comuns para deixar o fluxo explícito: cada função que pode falhar retorna um `error`, e quem chama verifica com `if err != nil`. Para falhas irrecuperáveis existem `panic` e `recover`, que não devem ser usados para erros esperados.

### O que é o borrow checker do Rust?

É a parte do compilador do Rust que verifica as regras de posse e empréstimo: impede usar um valor depois de movido, ter duas referências mutáveis ao mesmo dado ou uma referência que vive mais que o valor. Assim, erros como uso após liberação e corridas de dados são detectados antes de o programa rodar.

### Rust substitui C e C++?

Rust oferece desempenho comparável ao de C e C++ com segurança de memória, por isso é cada vez mais escolhido para código novo de sistemas, como no kernel Linux e no Windows. A substituição é gradual, porque existe uma enorme base de código C e C++, e as linguagens interoperam bem por FFI.

### Qual a diferença entre goroutine e thread?

A thread é gerenciada pelo sistema operacional e tem uma pilha grande e fixa. A goroutine é gerenciada pelo runtime do Go, começa com uma pilha pequena que cresce sob demanda e é multiplexada sobre poucas threads do sistema. Por isso um programa Go consegue manter centenas de milhares de goroutines.

### Qual a diferença entre struct e class em Swift?

`struct` é tipo de valor: cada cópia é independente. `class` é tipo de referência: várias variáveis apontam para a mesma instância, com herança e ARC. A Apple recomenda usar `struct` por padrão e `class` quando for preciso identidade compartilhada, herança ou interoperabilidade com Objective-C.

### Quais são os principais frameworks de Go?

A comunidade Go valoriza a biblioteca padrão: o pacote `net/http` já atende muitas APIs, e desde o Go 1.22 o roteador padrão aceita métodos e parâmetros no caminho (`GET /pedidos/{id}`). Quando se quer mais recursos, os principais são:

- **Gin, Echo e Fiber:** frameworks web com roteamento, middlewares e validação.
- **Chi:** roteador leve compatível com `net/http`.
- **gRPC-Go:** comunicação entre microsserviços.
- **GORM, sqlc e pgx:** acesso a banco de dados (ORM, SQL gerando código tipado e driver PostgreSQL).
- **Cobra:** ferramentas de linha de comando (usado pelo kubectl e pelo Hugo).
- **Testify:** asserções e mocks em testes.

### Quais são os principais frameworks de Rust?

- **Axum, Actix Web e Rocket:** frameworks web para APIs; o Axum é mantido pela equipe do Tokio.
- **Tokio:** runtime assíncrono usado pela maior parte do ecossistema.
- **Serde:** serialização e desserialização (JSON, TOML e outros formatos).
- **SQLx, Diesel e SeaORM:** acesso a banco de dados.
- **Tauri:** aplicações desktop e mobile com interface web.
- **Leptos, Dioxus e Yew:** interfaces web em Rust compiladas para WebAssembly.
- **Bevy:** engine de jogos baseada em ECS.
- **clap:** ferramentas de linha de comando.

### Quais são os principais frameworks de Swift?

- **SwiftUI:** interface declarativa para iOS, iPadOS, macOS, watchOS, tvOS e visionOS.
- **UIKit e AppKit:** frameworks clássicos de interface do iOS e do macOS.
- **SwiftData e Core Data:** persistência local de dados.
- **Combine:** programação reativa.
- **Vapor:** framework web para back-end em Swift.
- **Swift Testing e XCTest:** testes automatizados.
