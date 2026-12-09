# Programação Orientada a Objetos e padrões de projeto
> Os pilares da orientação a objetos, os princípios SOLID, os 23 padrões do GoF, arquitetura limpa, hexagonal e Domain-Driven Design.

## Conceitos da orientação a objetos

A Programação Orientada a Objetos (POO) organiza o software em objetos que reúnem estado (atributos, campos) e comportamento (métodos). As ideias surgiram na linguagem Simula (anos 1960) e foram consolidadas pelo Smalltalk (Alan Kay, anos 1970); C++, Java, C#, Python, Ruby, Kotlin, Swift e PHP popularizaram o paradigma.

- **Classe:** modelo ou molde que define atributos e métodos.
- **Objeto (instância):** um exemplar concreto criado a partir de uma classe, com estado próprio.
- **Atributo:** dado que pertence ao objeto (de instância) ou à classe (estático).
- **Método:** função que pertence à classe e opera sobre o objeto.
- **Construtor:** método especial que inicializa o objeto.
- **Mensagem:** a chamada de um método de um objeto por outro.
- **Identidade, estado e comportamento:** as três propriedades de todo objeto.

## Os quatro pilares da orientação a objetos

Os quatro pilares da orientação a objetos (POO) são encapsulamento, abstração, herança e polimorfismo. Juntos, eles organizam o código em objetos que protegem seus dados, escondem detalhes, reaproveitam comportamento e podem ser trocados uns pelos outros por meio de uma interface comum.

### Encapsulamento

Encapsulamento é esconder o estado interno do objeto e expor apenas operações que mantêm suas regras válidas. Atributos ficam privados e o acesso acontece por métodos que validam as mudanças. Uma classe `ContaBancaria` não deve permitir alterar o saldo diretamente; deve oferecer `depositar` e `sacar`, que verificam valores e limites. Modificadores de acesso: `public` (todos), `private` (só a própria classe), `protected` (a classe e subclasses), `internal` (C#, mesmo assembly) e package-private (Java, mesmo pacote). O princípio "diga, não pergunte" (tell, don't ask) recomenda pedir ao objeto que faça algo em vez de pegar seus dados e decidir fora dele.

### Abstração

Abstração é representar apenas as características essenciais para o problema e ignorar detalhes irrelevantes. Uma classe `Pagamento` expõe `processar()` sem que quem a usa saiba se é cartão, Pix ou boleto. Classes abstratas e interfaces são as ferramentas para declarar abstrações.

### Herança

Herança permite que uma classe (subclasse, derivada, filha) reaproveite e especialize atributos e métodos de outra (superclasse, base, mãe), formando uma relação "é um": `Gerente` é um `Funcionario`. Java, C#, Kotlin e Swift permitem herança simples de classes; C++ e Python permitem herança múltipla. Herança cria acoplamento forte entre classes e hierarquias profundas ficam difíceis de manter; por isso a recomendação clássica do livro do GoF é preferir composição a herança.

### Polimorfismo

Polimorfismo é a capacidade de tratar objetos de tipos diferentes por uma interface comum, com cada um respondendo à sua maneira. Tipos de polimorfismo:

- **Por subtipo (sobrescrita, override):** a subclasse redefine um método da base, resolvido em tempo de execução (despacho dinâmico).
- **Sobrecarga (overload):** vários métodos com o mesmo nome e parâmetros diferentes, resolvidos em tempo de compilação.
- **Paramétrico:** genéricos (`List<T>`).
- **Coerção:** conversões implícitas de tipos.

```java
interface Notificador {
    void enviar(String destino, String mensagem);
}

class NotificadorEmail implements Notificador {
    public void enviar(String destino, String mensagem) {
        System.out.println("E-mail para " + destino + ": " + mensagem);
    }
}

class NotificadorSms implements Notificador {
    public void enviar(String destino, String mensagem) {
        System.out.println("SMS para " + destino + ": " + mensagem);
    }
}

class AvisoDeVencimento {
    private final List<Notificador> canais;

    AvisoDeVencimento(List<Notificador> canais) {
        this.canais = canais;
    }

    void avisar(Cliente cliente) {
        canais.forEach(c -> c.enviar(cliente.contato(), "Sua fatura vence amanhã"));
    }
}
```

## Interfaces, classes abstratas e composição

Uma interface define um contrato (o que fazer) sem estado; uma classe pode implementar várias. Uma classe abstrata pode ter estado e implementação parcial, mas não pode ser instanciada; uma classe herda de uma só. Composição é montar um objeto a partir de outros objetos que ele contém (relação "tem um"): um `Carro` tem um `Motor`. A composição permite trocar partes em tempo de execução e evita hierarquias rígidas. Delegação é repassar uma chamada a um objeto contido.

### Coesão e acoplamento

Coesão mede o quanto as responsabilidades de um módulo estão relacionadas entre si; o objetivo é alta coesão. Acoplamento mede o quanto um módulo depende de outros; o objetivo é baixo acoplamento. Um código com alta coesão e baixo acoplamento é mais fácil de entender, testar e alterar. A Lei de Deméter ("fale só com seus amigos imediatos") desaconselha cadeias como `pedido.getCliente().getEndereco().getCidade()`.

## Princípios SOLID

SOLID é um acrônimo, popularizado por Robert C. Martin (Uncle Bob), para cinco princípios de design orientado a objetos.

| Letra | Princípio | Ideia |
|---|---|---|
| S | Single Responsibility Principle (Responsabilidade Única) | Uma classe deve ter um único motivo para mudar |
| O | Open/Closed Principle (Aberto/Fechado) | Aberta para extensão, fechada para modificação |
| L | Liskov Substitution Principle (Substituição de Liskov) | Subtipos devem poder substituir o tipo base sem quebrar o programa |
| I | Interface Segregation Principle (Segregação de Interfaces) | Muitas interfaces específicas são melhores que uma interface geral |
| D | Dependency Inversion Principle (Inversão de Dependência) | Dependa de abstrações, não de implementações concretas |

### S: Princípio da Responsabilidade Única

Uma classe `Relatorio` que calcula dados, formata em PDF e envia por e-mail tem três motivos para mudar. O SRP sugere separar em `CalculadoraDeRelatorio`, `FormatadorPdf` e `EnviadorEmail`. "Responsabilidade" aqui significa um ator ou área do negócio que pede mudanças.

### O: Princípio Aberto/Fechado

Para acrescentar uma nova forma de frete, o ideal é criar uma nova classe que implementa `CalculoDeFrete`, sem editar um `switch` gigante em código existente. Polimorfismo, estratégia e plugins são as ferramentas do OCP.

### L: Princípio da Substituição de Liskov

Formulado por Barbara Liskov (1987): se `S` é subtipo de `T`, objetos de `T` podem ser substituídos por objetos de `S` sem alterar as propriedades desejáveis do programa. O exemplo clássico de violação é `Quadrado` herdando de `Retangulo`: alterar a largura de um quadrado altera a altura, quebrando quem espera um retângulo comum. Subclasses não devem fortalecer pré-condições, enfraquecer pós-condições nem lançar exceções inesperadas.

### I: Princípio da Segregação de Interfaces

Uma interface `Impressora` com `imprimir`, `digitalizar` e `enviarFax` força uma impressora simples a implementar métodos que não suporta. É melhor ter `Imprime`, `Digitaliza` e `EnviaFax` separadas.

### D: Princípio da Inversão de Dependência

Módulos de alto nível (regras de negócio) não devem depender de módulos de baixo nível (banco de dados, e-mail, HTTP); ambos devem depender de abstrações. Na prática: a classe `ServicoDePedidos` recebe uma interface `RepositorioDePedidos` no construtor, e a implementação concreta (PostgreSQL, memória para testes) é injetada de fora. Injeção de dependência (DI) é a técnica e contêineres de DI (Spring, ASP.NET Core, NestJS, Dagger/Hilt) automatizam a montagem.

## Outros princípios de design

- **DRY (Don't Repeat Yourself):** cada conhecimento deve ter uma única representação no sistema. Atenção: duplicação acidental de código parecido nem sempre é a mesma regra.
- **KISS (Keep It Simple, Stupid):** prefira a solução mais simples que resolve o problema.
- **YAGNI (You Aren't Gonna Need It):** não implemente algo antes de precisar dele.
- **Composição sobre herança.**
- **Separação de responsabilidades (Separation of Concerns).**
- **Princípio do menor espanto:** o código deve se comportar como o leitor espera.
- **Fail fast:** detectar e reportar erros o mais cedo possível.
- **GRASP:** nove padrões de atribuição de responsabilidades de Craig Larman: Information Expert, Creator, Controller, Low Coupling, High Cohesion, Polymorphism, Pure Fabrication, Indirection e Protected Variations.

## Padrões de projeto do GoF

Padrões de projeto (design patterns) são soluções reutilizáveis para problemas recorrentes de design. O livro "Design Patterns: Elements of Reusable Object-Oriented Software" (1994), de Erich Gamma, Richard Helm, Ralph Johnson e John Vlissides, a "Gangue dos Quatro" (Gang of Four, GoF), catalogou 23 padrões em três categorias.

### Padrões criacionais

| Padrão | Problema que resolve | Exemplo real |
|---|---|---|
| Singleton | Garantir uma única instância com acesso global | Configuração, pool de conexões (prefira DI com escopo singleton) |
| Factory Method | Deixar a subclasse decidir qual objeto criar | `Calendar.getInstance()`, criadores de documentos |
| Abstract Factory | Criar famílias de objetos relacionados sem acoplar às classes concretas | Componentes de interface por tema ou sistema operacional |
| Builder | Construir objetos complexos passo a passo | `StringBuilder`, `HttpRequest.newBuilder()`, Lombok `@Builder` |
| Prototype | Criar objetos clonando um protótipo | `clone()`, cópia de configurações |

### Padrões estruturais

| Padrão | Problema que resolve | Exemplo real |
|---|---|---|
| Adapter | Fazer interfaces incompatíveis trabalharem juntas | Adaptar um SDK de pagamento antigo à interface da aplicação |
| Bridge | Separar abstração de implementação para variarem independentemente | Drivers JDBC, controles remotos e dispositivos |
| Composite | Tratar objetos individuais e composições da mesma forma | Árvores de arquivos e pastas, componentes de interface |
| Decorator | Acrescentar responsabilidades dinamicamente sem herança | Streams de I/O do Java (`BufferedInputStream`), middlewares |
| Facade | Oferecer uma interface simples para um subsistema complexo | Serviço que encapsula várias APIs internas |
| Flyweight | Compartilhar objetos para economizar memória | Cache de caracteres em editores, `Integer.valueOf` |
| Proxy | Controlar o acesso a outro objeto | Lazy loading de ORMs, proxies de segurança e cache, proxies do Spring AOP |

### Padrões comportamentais

| Padrão | Problema que resolve | Exemplo real |
|---|---|---|
| Chain of Responsibility | Passar a requisição por uma cadeia de tratadores | Middlewares HTTP, filtros de servlet |
| Command | Encapsular uma ação como objeto | Desfazer/refazer, filas de tarefas |
| Interpreter | Avaliar sentenças de uma linguagem simples | Expressões de regras de negócio, parsers de DSL |
| Iterator | Percorrer uma coleção sem expor sua estrutura | `Iterator` do Java, `IEnumerable` do C#, iteradores do Python |
| Mediator | Centralizar a comunicação entre objetos | MediatR no .NET, torre de controle |
| Memento | Salvar e restaurar o estado sem violar o encapsulamento | Pontos de restauração, histórico de edição |
| Observer | Notificar dependentes quando o estado muda | Eventos, listeners, RxJS, sistemas pub/sub |
| State | Mudar o comportamento conforme o estado interno | Pedido (novo, pago, enviado, entregue), máquinas de estado |
| Strategy | Trocar algoritmos intercambiáveis em tempo de execução | Cálculo de frete, ordenação com `Comparator` |
| Template Method | Definir o esqueleto de um algoritmo e deixar passos para subclasses | Frameworks de testes (`setUp`/`tearDown`), `AbstractList` |
| Visitor | Acrescentar operações a uma estrutura de objetos sem alterá-la | Compiladores percorrendo a AST |

### Exemplo do padrão Strategy

```python
from typing import Protocol


class CalculoFrete(Protocol):
    def calcular(self, peso_kg: float, distancia_km: float) -> float: ...


class FreteEconomico:
    def calcular(self, peso_kg: float, distancia_km: float) -> float:
        return 10 + peso_kg * 0.5 + distancia_km * 0.02


class FreteExpresso:
    def calcular(self, peso_kg: float, distancia_km: float) -> float:
        return 25 + peso_kg * 1.2 + distancia_km * 0.05


class Checkout:
    def __init__(self, frete: CalculoFrete) -> None:
        self.frete = frete

    def total(self, subtotal: float, peso_kg: float, distancia_km: float) -> float:
        return round(subtotal + self.frete.calcular(peso_kg, distancia_km), 2)


print(Checkout(FreteEconomico()).total(200, 3, 400))
print(Checkout(FreteExpresso()).total(200, 3, 400))
```

### Exemplo do padrão Observer

```typescript
type Ouvinte<T> = (evento: T) => void;

class EventoDeDominio<T> {
  private ouvintes = new Set<Ouvinte<T>>();

  assinar(ouvinte: Ouvinte<T>): () => void {
    this.ouvintes.add(ouvinte);
    return () => this.ouvintes.delete(ouvinte);
  }

  publicar(evento: T): void {
    this.ouvintes.forEach((o) => o(evento));
  }
}

const pedidoPago = new EventoDeDominio<{ pedidoId: number; valor: number }>();
pedidoPago.assinar((e) => console.log(`Emitindo nota do pedido ${e.pedidoId}`));
pedidoPago.assinar((e) => console.log(`Liberando envio do pedido ${e.pedidoId}`));
pedidoPago.publicar({ pedidoId: 42, valor: 199.9 });
```

### Padrões além do GoF

- **Repository:** abstrai a persistência de agregados como se fosse uma coleção em memória.
- **Unit of Work:** agrupa mudanças e as grava em uma única transação (o `DbContext` do EF Core e a `Session` do SQLAlchemy implementam esse padrão).
- **Dependency Injection e Service Locator.**
- **DTO (Data Transfer Object):** objeto simples para transportar dados entre camadas ou pela rede.
- **Value Object:** objeto definido pelos valores, imutável (dinheiro, e-mail, CPF).
- **Specification:** regras de negócio combináveis (`and`, `or`, `not`).
- **Null Object:** objeto que implementa a interface sem fazer nada, evitando verificações de nulo.
- **MVC, MVP e MVVM:** separação entre modelo, visão e lógica de apresentação.
- **CQRS e Event Sourcing:** tratados no capítulo de arquitetura em nuvem.

### Antipadrões

- **God Object (objeto deus):** uma classe que sabe e faz tudo.
- **Spaghetti code:** fluxo de controle emaranhado e sem estrutura.
- **Anemic Domain Model:** objetos de domínio só com dados, sem comportamento, com toda a lógica em serviços.
- **Golden Hammer:** usar a mesma solução para todo problema.
- **Lava Flow:** código morto que ninguém tem coragem de remover.
- **Singletonite:** abuso de singletons e estado global.
- **Premature optimization:** otimizar antes de medir.
- **Big Ball of Mud:** sistema sem arquitetura reconhecível.

## Code smells e refatoração

Refatorar é melhorar a estrutura interna do código sem mudar o comportamento externo, sempre com testes como rede de proteção. O catálogo de Martin Fowler ("Refactoring") descreve cheiros de código e as refatorações que os tratam.

| Cheiro de código | Refatoração típica |
|---|---|
| Método longo | Extrair método |
| Classe grande | Extrair classe |
| Lista longa de parâmetros | Introduzir objeto de parâmetro |
| Código duplicado | Extrair método, subir método na hierarquia |
| Obsessão por primitivos | Substituir primitivo por objeto de valor |
| `switch` repetido sobre tipo | Substituir condicional por polimorfismo |
| Inveja de funcionalidade (feature envy) | Mover método para a classe dos dados |
| Comentários explicando código confuso | Renomear e extrair até o código se explicar |
| Números mágicos | Substituir por constante nomeada |
| Aninhamento profundo | Cláusulas de guarda (retorno antecipado) |

### Clean Code

Clean Code, livro de Robert C. Martin (2008), reúne práticas como: nomes que revelam a intenção, funções pequenas que fazem uma coisa só, poucos argumentos, sem efeitos colaterais escondidos, separação entre comandos e consultas, tratamento de erros sem códigos de retorno misturados, testes limpos e a regra do escoteiro (deixe o código melhor do que encontrou).

## Arquitetura de software

### Arquitetura em camadas

A arquitetura em camadas divide a aplicação em apresentação (controladores, interface), aplicação ou serviço (casos de uso), domínio (regras de negócio) e infraestrutura (banco de dados, integrações). Cada camada só depende da camada abaixo. É simples e conhecida, mas tende a acoplar o domínio ao banco de dados se a dependência apontar para a infraestrutura.

### Arquitetura hexagonal (portas e adaptadores)

Proposta por Alistair Cockburn (2005), a arquitetura hexagonal coloca o domínio e os casos de uso no centro. O centro define portas (interfaces): portas de entrada (casos de uso que o mundo externo chama) e portas de saída (o que o domínio precisa do mundo, como `RepositorioDeClientes` e `GatewayDePagamento`). Adaptadores implementam as portas: um controlador REST, um consumidor Kafka e uma CLI são adaptadores de entrada; um repositório PostgreSQL e um cliente HTTP do gateway de pagamento são adaptadores de saída. O domínio não conhece frameworks e pode ser testado sem banco nem rede.

### Clean Architecture

A Clean Architecture (Robert C. Martin, 2012) organiza o sistema em círculos concêntricos: entidades (regras de negócio da empresa) no centro, casos de uso (regras da aplicação), adaptadores de interface (controladores, presenters, gateways) e, por fora, frameworks e drivers (web, banco, interface). A regra da dependência diz que o código só pode depender de círculos mais internos. Onion Architecture (Jeffrey Palermo) segue a mesma ideia.

### Domain-Driven Design (DDD)

Domain-Driven Design, do livro de Eric Evans (2003), propõe modelar o software a partir do domínio do negócio, em colaboração com especialistas.

**Design estratégico:**

- **Linguagem ubíqua:** vocabulário comum entre negócio e desenvolvimento, usado no código.
- **Contexto delimitado (bounded context):** fronteira dentro da qual um modelo e sua linguagem são consistentes. "Cliente" no contexto de Vendas não é o mesmo modelo de "Cliente" em Suporte.
- **Subdomínios:** principal (core, o diferencial do negócio), de suporte e genérico.
- **Mapa de contextos:** relações entre contextos (cliente-fornecedor, conformista, camada anticorrupção, kernel compartilhado, serviço de host aberto).

**Design tático:**

- **Entidade:** objeto com identidade que persiste ao longo do tempo (Pedido, Cliente).
- **Objeto de valor (value object):** definido pelos atributos, imutável e sem identidade (Dinheiro, Endereço, Período).
- **Agregado:** grupo de objetos tratados como uma unidade de consistência, com uma raiz (aggregate root) que é o único ponto de entrada. Transações não devem alterar mais de um agregado.
- **Repositório:** acesso a agregados.
- **Serviço de domínio:** operação de negócio que não pertence a uma entidade.
- **Evento de domínio:** algo relevante que aconteceu no domínio (`PedidoPago`).
- **Fábrica:** criação de agregados complexos.

## Perguntas frequentes sobre orientação a objetos e padrões

### Quais são os quatro pilares da programação orientada a objetos?

Encapsulamento (esconder o estado e expor operações), abstração (representar só o essencial), herança (reaproveitar e especializar classes) e polimorfismo (tratar objetos diferentes por uma interface comum, cada um com seu comportamento).

### O que é SOLID?

São cinco princípios de design orientado a objetos: Responsabilidade Única, Aberto/Fechado, Substituição de Liskov, Segregação de Interfaces e Inversão de Dependência. Juntos, levam a código com baixo acoplamento, fácil de testar e de estender.

### Qual a diferença entre sobrecarga e sobrescrita?

Sobrecarga (overload) é ter vários métodos com o mesmo nome e parâmetros diferentes na mesma classe, escolhidos em tempo de compilação. Sobrescrita (override) é a subclasse redefinir um método herdado, escolhido em tempo de execução pelo tipo real do objeto.

### Por que preferir composição a herança?

Porque a composição cria acoplamento mais fraco: as partes podem ser trocadas, testadas isoladamente e combinadas em tempo de execução. A herança expõe detalhes da classe base às subclasses e torna a hierarquia frágil a mudanças. Use herança apenas para relações "é um" estáveis que respeitam o princípio de Liskov.

### O Singleton é um antipadrão?

O Singleton é polêmico porque cria estado global, esconde dependências e dificulta testes. Em aplicações modernas, o mesmo efeito (uma instância compartilhada) é obtido registrando o objeto com escopo singleton no contêiner de injeção de dependência, sem acesso global estático.

### Qual a diferença entre arquitetura hexagonal e Clean Architecture?

As duas colocam as regras de negócio no centro e invertem as dependências para que frameworks e bancos dependam do domínio, não o contrário. A hexagonal descreve isso como portas e adaptadores; a Clean Architecture descreve como círculos concêntricos com uma regra de dependência explícita. Na prática, são variações da mesma ideia.

### O que é um agregado no DDD?

É um conjunto de objetos de domínio tratados como uma unidade de consistência, acessado apenas pela raiz. Um `Pedido` com seus `ItensDoPedido` é um agregado: os itens só são alterados pelo pedido, que garante regras como "o total não pode ser negativo".
