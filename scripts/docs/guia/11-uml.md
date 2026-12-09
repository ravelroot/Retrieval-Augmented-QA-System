# UML: Linguagem de Modelagem Unificada
> Os 14 diagramas da UML, a notação de classes, sequência, casos de uso, atividades e estados, o modelo C4 e as ferramentas PlantUML e Mermaid.

## O que é UML

UML (Unified Modeling Language, Linguagem de Modelagem Unificada) é uma linguagem visual padronizada para especificar, visualizar, construir e documentar sistemas de software. Foi criada nos anos 1990 pela unificação dos métodos de Grady Booch, James Rumbaugh (OMT) e Ivar Jacobson (OOSE), os "três amigos", na Rational Software. É mantida pelo OMG (Object Management Group) desde 1997 e também é norma ISO (ISO/IEC 19501 e 19505). A versão atual é a UML 2.5.1 (2017).

UML não é uma metodologia nem um processo: é uma notação. Pode ser usada como esboço (rascunho para comunicar ideias, o uso mais comum hoje), como planta (especificação detalhada antes de codificar) ou como linguagem de programação (geração de código a partir de modelos, no MDA, Model-Driven Architecture).

## Os 14 diagramas da UML 2

A UML 2.5 define 14 tipos de diagramas, divididos em diagramas estruturais (mostram a parte estática do sistema) e diagramas comportamentais (mostram a dinâmica). Os diagramas de interação são um subgrupo dos comportamentais.

| Categoria | Diagrama | O que mostra |
|---|---|---|
| Estrutural | Diagrama de classes | Classes, atributos, métodos e relacionamentos |
| Estrutural | Diagrama de objetos | Instâncias e seus valores em um momento |
| Estrutural | Diagrama de componentes | Componentes do software e suas interfaces |
| Estrutural | Diagrama de implantação (deployment) | Nós de hardware, ambientes de execução e artefatos |
| Estrutural | Diagrama de pacotes | Organização em pacotes e dependências |
| Estrutural | Diagrama de estrutura composta | Estrutura interna de uma classe e suas partes |
| Estrutural | Diagrama de perfil | Extensões da UML (estereótipos) para um domínio |
| Comportamental | Diagrama de casos de uso | Atores e funcionalidades que o sistema oferece |
| Comportamental | Diagrama de atividades | Fluxo de ações, decisões e paralelismo |
| Comportamental | Diagrama de máquina de estados | Estados de um objeto e transições |
| Interação | Diagrama de sequência | Troca de mensagens entre objetos ao longo do tempo |
| Interação | Diagrama de comunicação | Mensagens numeradas entre objetos ligados |
| Interação | Diagrama de visão geral de interação | Fluxo de atividades cujos nós são interações |
| Interação | Diagrama de tempo (timing) | Mudanças de estado ao longo de uma linha do tempo |

Os mais usados no dia a dia são os diagramas de classes, de sequência, de casos de uso, de atividades, de estados, de componentes e de implantação.

## Diagrama de classes

O diagrama de classes é o mais conhecido da UML. Cada classe é um retângulo com três compartimentos: nome, atributos e operações.

### Notação de atributos e métodos

A sintaxe de um atributo é `visibilidade nome: Tipo [multiplicidade] = valorPadrão` e a de uma operação é `visibilidade nome(parametro: Tipo): TipoRetorno`. Membros estáticos (de classe) são sublinhados; operações e classes abstratas são escritas em itálico ou com o estereótipo `<<abstract>>`. Interfaces usam o estereótipo `<<interface>>`.

| Símbolo | Visibilidade |
|---|---|
| `+` | Pública |
| `-` | Privada |
| `#` | Protegida |
| `~` | De pacote |

### Relacionamentos entre classes

| Relacionamento | Notação | Significado | Exemplo |
|---|---|---|---|
| Associação | Linha sólida | Uma classe conhece a outra | Cliente — Pedido |
| Associação direcionada | Linha com seta aberta | Navegação em um sentido | Pedido → Cliente |
| Agregação | Linha com losango vazio no lado do todo | "Tem um", partes podem existir sem o todo | Departamento ◇— Funcionário |
| Composição | Linha com losango cheio no lado do todo | "É composto de", as partes morrem com o todo | Pedido ◆— ItemDoPedido |
| Generalização (herança) | Linha sólida com triângulo vazio na superclasse | "É um" | Gerente → Funcionário |
| Realização (implementação) | Linha tracejada com triângulo vazio | Classe implementa interface | PagamentoPix ⇢ Pagamento |
| Dependência | Linha tracejada com seta aberta | Uso temporário, como parâmetro | Relatório ⇢ Formatador |

### Multiplicidade

A multiplicidade indica quantas instâncias participam da relação: `1` (exatamente um), `0..1` (zero ou um), `*` ou `0..*` (zero ou mais), `1..*` (um ou mais), `n..m` (intervalo). Em "Cliente 1 —— 0..* Pedido", um cliente tem zero ou mais pedidos e cada pedido pertence a exatamente um cliente.

```mermaid Diagrama de classes de um sistema de pedidos em notação UML
classDiagram
  class Cliente {
    -id: Long
    -nome: String
    -email: String
    +fazerPedido(itens) Pedido
  }
  class Pedido {
    -id: Long
    -data: LocalDate
    -status: StatusPedido
    +adicionarItem(produto, qtd)
    +total() BigDecimal
  }
  class ItemPedido {
    -quantidade: int
    -precoUnitario: BigDecimal
    +subtotal() BigDecimal
  }
  class Produto {
    -sku: String
    -nome: String
    -preco: BigDecimal
  }
  class Pagamento {
    <<interface>>
    +processar(valor) Recibo
  }
  class PagamentoPix
  class PagamentoCartao
  Cliente "1" --> "0..*" Pedido : faz
  Pedido "1" *-- "1..*" ItemPedido : contém
  ItemPedido "0..*" --> "1" Produto : refere
  Pedido --> Pagamento : usa
  Pagamento <|.. PagamentoPix
  Pagamento <|.. PagamentoCartao
```

### Como ler o diagrama de classes do exemplo

O diagrama do sistema de pedidos mostra que um Cliente faz zero ou mais Pedidos (associação direcionada); um Pedido é composto de um ou mais ItemPedido (composição: os itens não existem sem o pedido); cada item refere exatamente um Produto; o Pedido usa a interface Pagamento, implementada por PagamentoPix e PagamentoCartao (realização). Atributos são privados (`-`) e operações são públicas (`+`).

## Diagrama de objetos

O diagrama de objetos mostra instâncias concretas e seus valores em um instante, como uma fotografia. O nome é sublinhado no formato `nomeDoObjeto: Classe` (por exemplo, `pedido42: Pedido`), e os atributos mostram valores (`status = PAGO`). É útil para explicar estruturas complexas com exemplos.

## Diagrama de casos de uso

O diagrama de casos de uso descreve as funcionalidades do sistema do ponto de vista de quem o usa.

- **Ator:** papel externo que interage com o sistema, desenhado como boneco palito. Pode ser uma pessoa (Cliente, Atendente) ou outro sistema (Gateway de Pagamento).
- **Caso de uso:** uma funcionalidade que entrega valor ao ator, desenhada como elipse com verbo no infinitivo ("Realizar pedido", "Emitir nota fiscal").
- **Fronteira do sistema:** retângulo que delimita o que está dentro do sistema.
- **Associação:** linha entre ator e caso de uso.
- **Include (`<<include>>`):** o caso de uso base sempre inclui o comportamento de outro ("Realizar pedido" inclui "Autenticar usuário"). A seta tracejada vai da base para o incluído.
- **Extend (`<<extend>>`):** comportamento opcional que estende o caso base em condições específicas ("Aplicar cupom" estende "Realizar pedido"). A seta tracejada vai do estendido para a base.
- **Generalização:** entre atores (Gerente é um tipo de Atendente) ou entre casos de uso.

Cada caso de uso pode ser detalhado em uma especificação textual: nome, atores, pré-condições, fluxo principal, fluxos alternativos e de exceção, pós-condições e regras de negócio.

## Diagrama de sequência

O diagrama de sequência mostra a troca de mensagens entre participantes em ordem temporal, de cima para baixo.

- **Linha de vida (lifeline):** participante no topo com uma linha tracejada vertical.
- **Ator:** participante humano.
- **Barra de ativação:** retângulo fino na linha de vida, indicando que o participante está executando.
- **Mensagem síncrona:** seta cheia com ponta preenchida; o remetente espera a resposta.
- **Mensagem assíncrona:** seta com ponta aberta; o remetente não espera.
- **Retorno:** seta tracejada.
- **Criação e destruição:** mensagem `<<create>>` e um X no fim da linha de vida.
- **Fragmentos combinados:** caixas com operadores: `alt` (alternativas, como if/else), `opt` (opcional, como if), `loop` (repetição), `par` (paralelo), `break` (interrupção), `critical` (região crítica), `ref` (referência a outro diagrama).

```mermaid Diagrama de sequência do fluxo de checkout com pagamento
sequenceDiagram
  participant Cliente
  participant App as Aplicativo
  participant API as API de Pedidos
  participant Pag as Gateway de Pagamento
  participant Fila as Fila de Eventos
  Cliente->>App: Confirma compra
  App->>API: POST /pedidos
  API->>Pag: Autorizar pagamento
  alt pagamento aprovado
    Pag-->>API: Aprovado
    API-)Fila: Publica PedidoPago
    API-->>App: 201 Created
    App-->>Cliente: Pedido confirmado
  else pagamento recusado
    Pag-->>API: Recusado
    API-->>App: 402 Payment Required
    App-->>Cliente: Tente outro meio de pagamento
  end
```

## Diagrama de comunicação

O diagrama de comunicação (chamado de diagrama de colaboração na UML 1) mostra as mesmas interações do diagrama de sequência, mas com foco nas ligações entre objetos: os participantes são dispostos livremente e as mensagens são numeradas (1, 1.1, 1.2, 2) para indicar a ordem.

## Diagrama de atividades

O diagrama de atividades modela fluxos de trabalho e processos, como um fluxograma com suporte a paralelismo. Elementos: nó inicial (círculo preenchido), ação (retângulo de cantos arredondados), decisão e junção (losango, com condições de guarda entre colchetes, como `[estoque disponível]`), barra de bifurcação (fork) e de sincronização (join) para fluxos paralelos, nó final de atividade (círculo com borda) e final de fluxo (círculo com X), raias (swimlanes ou partições) para indicar quem executa cada ação, nós de objeto e sinais de envio e recebimento.

```mermaid Diagrama de atividades simplificado do processamento de um pedido
flowchart TD
  inicio((Início)) --> receber[Receber pedido]
  receber --> estoque{Estoque disponível?}
  estoque -- não --> avisar[Avisar cliente] --> fim((Fim))
  estoque -- sim --> cobrar[Cobrar pagamento]
  cobrar --> pago{Pagamento aprovado?}
  pago -- não --> avisar
  pago -- sim --> fork[ ]
  fork --> nota[Emitir nota fiscal]
  fork --> separar[Separar produtos]
  nota --> join[ ]
  separar --> join
  join --> enviar[Enviar] --> fim
```

## Diagrama de máquina de estados

O diagrama de máquina de estados (state machine) mostra os estados pelos quais um objeto passa durante a vida e os eventos que causam as transições. A notação de uma transição é `evento [guarda] / ação`. Estados podem ter ações de entrada (`entry`), saída (`exit`) e atividade contínua (`do`). Estados compostos contêm subestados e o pseudoestado de histórico (H) lembra o último subestado ativo.

```mermaid Máquina de estados de um pedido
stateDiagram-v2
  [*] --> Criado
  Criado --> AguardandoPagamento : confirmar
  AguardandoPagamento --> Pago : pagamento aprovado
  AguardandoPagamento --> Cancelado : prazo expirado
  Pago --> EmSeparacao : liberar estoque
  EmSeparacao --> Enviado : despachar
  Enviado --> Entregue : confirmar entrega
  Pago --> Cancelado : cliente cancela / estornar
  Entregue --> [*]
  Cancelado --> [*]
```

## Diagramas de componentes, implantação e pacotes

O diagrama de componentes mostra as partes substituíveis do software (serviços, bibliotecas, módulos) e como se conectam por interfaces fornecidas (notação de "pirulito", um círculo) e requeridas (notação de "soquete", um semicírculo). O diagrama de implantação mostra a arquitetura física: nós (servidores, containers, dispositivos, desenhados como cubos 3D), ambientes de execução (JVM, Docker, Kubernetes), artefatos implantados (arquivos `.jar`, imagens de container) e caminhos de comunicação (HTTPS, TCP). O diagrama de pacotes organiza elementos em pacotes (pastas com aba) e mostra dependências entre eles, útil para verificar camadas e evitar ciclos.

## Diagramas menos comuns

- **Estrutura composta:** mostra a estrutura interna de uma classe ou componente, suas partes, portas e conectores.
- **Visão geral de interação:** um diagrama de atividades em que cada nó é uma interação (por exemplo, um diagrama de sequência).
- **Tempo (timing):** mostra mudanças de estado de participantes ao longo de um eixo de tempo, comum em sistemas embarcados e de tempo real.
- **Perfil:** define estereótipos, valores etiquetados e restrições para adaptar a UML a um domínio (SysML para engenharia de sistemas é construída como perfil da UML).

## Estereótipos, notas e OCL

Estereótipos (`<<entity>>`, `<<service>>`, `<<interface>>`, `<<enumeration>>`, `<<controller>>`) estendem o vocabulário da UML. Notas são retângulos com o canto dobrado, ligados por linha tracejada ao elemento comentado. Restrições aparecem entre chaves (`{ordered}`, `{readOnly}`, `{total >= 0}`). A OCL (Object Constraint Language) é a linguagem formal da UML para escrever restrições, invariantes, pré e pós-condições.

## Modelo C4

O modelo C4, criado por Simon Brown, é uma alternativa leve à UML para documentar arquitetura em quatro níveis de zoom:

1. **Contexto:** o sistema como uma caixa, seus usuários e sistemas externos.
2. **Contêineres:** as aplicações e armazenamentos que compõem o sistema (aplicação web, API, banco de dados, fila). Aqui "contêiner" significa unidade implantável, não necessariamente um container Docker.
3. **Componentes:** os componentes dentro de cada contêiner.
4. **Código:** classes e detalhes, normalmente com diagramas de classes UML ou gerados pela IDE.

O C4 é muito usado junto com registros de decisões de arquitetura (ADRs, Architecture Decision Records) e ferramentas como Structurizr.

## Ferramentas de modelagem

| Ferramenta | Tipo | Características |
|---|---|---|
| PlantUML | Diagramas como código | Texto simples gera diagramas UML; integra com IDEs, wikis e CI |
| Mermaid | Diagramas como código | Renderizado nativamente no GitHub, GitLab, Notion e Markdown |
| draw.io (diagrams.net) | Visual, gratuito | Bibliotecas de formas UML, AWS, Azure e redes |
| Lucidchart, Miro | Visual, colaborativo | Edição em tempo real na nuvem |
| Enterprise Architect, Visual Paradigm, StarUML | Modelagem completa | Engenharia reversa e geração de código |
| Structurizr | Modelo C4 como código | Diagramas gerados a partir de um modelo único |

```text PlantUML
@startuml
actor Cliente
participant "API" as API
database "PostgreSQL" as DB
Cliente -> API : GET /pedidos/42
API -> DB : SELECT * FROM pedido WHERE id = 42
DB --> API : linha do pedido
API --> Cliente : 200 OK (JSON)
@enduml
```

Diagramas como código (PlantUML, Mermaid, Structurizr DSL) ficam versionados no Git junto com o código, passam por revisão em pull requests e são fáceis de manter atualizados.

## Perguntas frequentes sobre UML

### Quantos diagramas a UML tem?

A UML 2.5 tem 14 diagramas: 7 estruturais (classes, objetos, componentes, implantação, pacotes, estrutura composta e perfil) e 7 comportamentais (casos de uso, atividades, máquina de estados, sequência, comunicação, visão geral de interação e tempo). Os quatro últimos são diagramas de interação.

### Qual a diferença entre agregação e composição?

As duas representam a relação todo-parte. Na agregação (losango vazio), a parte pode existir sem o todo: um funcionário continua existindo se o departamento for extinto. Na composição (losango cheio), a parte depende do todo e é destruída com ele: os itens de um pedido não existem sem o pedido.

### Qual a diferença entre include e extend no diagrama de casos de uso?

`<<include>>` indica um comportamento que o caso de uso base sempre executa, como autenticar antes de realizar o pedido. `<<extend>>` indica um comportamento opcional que só acontece em certas condições, como aplicar um cupom de desconto durante o pedido.

### Qual a diferença entre diagrama de sequência e diagrama de atividades?

O diagrama de sequência mostra quem conversa com quem e em que ordem, com foco nas mensagens entre objetos. O diagrama de atividades mostra o fluxo de um processo, com decisões e paralelismo, com foco nas ações, não em quem as troca.

### Ainda vale a pena usar UML?

Sim, principalmente como esboço para comunicar ideias: diagramas de sequência para fluxos entre serviços, de classes para modelos de domínio, de estados para ciclos de vida e de implantação para infraestrutura. O uso de UML como especificação exaustiva antes do código perdeu espaço para métodos ágeis e para diagramas como código versionados com o projeto.

### O que significa a multiplicidade 0..* em UML?

Significa zero ou mais instâncias. Em uma associação Cliente para Pedido com `0..*` do lado do pedido, cada cliente pode ter nenhum, um ou muitos pedidos.
