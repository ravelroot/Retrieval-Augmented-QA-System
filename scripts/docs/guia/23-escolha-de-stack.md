# Como escolher linguagem, framework e arquitetura
> Recomendações práticas de linguagem, framework, banco de dados e arquitetura para cada tipo de projeto (e-commerce, SaaS, APIs, mobile, desktop, dados e IA, jogos, IoT, tempo real e sistemas corporativos), com os critérios que pesam em cada escolha.

## Critérios para escolher a stack

Stack é o conjunto de tecnologias de um projeto: linguagem, framework, banco de dados, infraestrutura e ferramentas. Não existe linguagem melhor em absoluto; a melhor escolha é a que atende o problema com o menor risco para a equipe que vai construir e manter o sistema. Os critérios que mais pesam são:

- **Tipo de produto:** loja virtual, API, aplicativo, sistema interno, jogo, modelo de IA ou dispositivo embarcado pedem ecossistemas diferentes.
- **Conhecimento da equipe:** uma equipe produtiva em uma stack conhecida entrega mais rápido e com menos falhas do que em uma stack "melhor" que ninguém domina.
- **Ecossistema:** bibliotecas, integrações prontas (pagamentos, frete, nota fiscal, autenticação) e documentação reduzem o código a escrever.
- **Contratação e comunidade:** linguagens populares (JavaScript/TypeScript, Python, Java, C#) têm mais profissionais disponíveis e mais respostas prontas.
- **Desempenho e escala:** latência, volume de acessos e consumo de memória. Para a maior parte dos sistemas web, o gargalo está no banco de dados e na rede, não na linguagem.
- **Prazo e orçamento:** frameworks completos e plataformas prontas encurtam o tempo até a primeira versão.
- **Custo de operação:** hospedagem, licenças, consumo de recursos na nuvem e esforço de manutenção.
- **Suporte de longo prazo:** versões LTS, maturidade do framework e segurança (atualizações frequentes, histórico de vulnerabilidades).
- **Requisitos legais e de segurança:** LGPD, PCI DSS (pagamentos com cartão), auditoria e controle de acesso.

## Recomendações por tipo de projeto

| Tipo de projeto | Linguagens indicadas | Frameworks e ferramentas | Banco de dados |
|---|---|---|---|
| E-commerce (loja virtual) | TypeScript, PHP, Java, C#, Python | Plataforma pronta (Shopify, Nuvemshop, VTEX), WooCommerce, Magento; sob medida com Next.js + Node.js (NestJS, Medusa, Vendure), Spring Boot, ASP.NET Core ou Django (Saleor) | PostgreSQL, Redis, mecanismo de busca |
| Site institucional, blog e conteúdo | PHP, TypeScript | WordPress, Astro, Next.js, CMS headless (Strapi, Sanity, Payload) | MySQL, PostgreSQL ou arquivos estáticos |
| Aplicação web e SaaS | TypeScript, Python, Ruby, PHP, C#, Java | Next.js, React, Angular, Vue; back-end com NestJS, Django, Rails, Laravel, ASP.NET Core ou Spring Boot | PostgreSQL, Redis |
| API e back-end | Java, C#, Go, TypeScript, Python, Kotlin | Spring Boot, ASP.NET Core, Gin ou net/http, NestJS, FastAPI, Ktor | PostgreSQL, MySQL, Redis |
| Microsserviços e nuvem | Go, Java, C#, TypeScript, Kotlin, Rust | Spring Boot, Quarkus, ASP.NET Core, Go, gRPC, Kubernetes, filas e mensageria | Um banco por serviço |
| Aplicativo mobile | Kotlin, Swift, Dart, TypeScript | Jetpack Compose, SwiftUI, Flutter, React Native, Ionic com Capacitor | SQLite local, API no servidor |
| Aplicação desktop | C#, TypeScript, Rust, C++, Java | WPF, .NET MAUI, Avalonia, Electron, Tauri, Qt, JavaFX | SQLite |
| Dados, BI e inteligência artificial | Python, SQL, R | pandas, Polars, scikit-learn, PyTorch, Hugging Face, Spark, dbt | PostgreSQL, data warehouse, banco vetorial |
| Jogos | C#, C++, GDScript | Unity, Unreal Engine, Godot | Arquivos locais e serviços de back-end do jogo |
| IoT, embarcados e robótica | C, C++, Rust, MicroPython | Arduino, ESP-IDF, Zephyr, ROS 2 | Memória local, MQTT para enviar dados |
| Tempo real (chat, colaboração, jogos online) | Elixir, Go, TypeScript, C# | Phoenix, WebSockets, Socket.IO, SignalR | Redis, PostgreSQL |
| Sistemas corporativos e financeiros | Java, C#, Kotlin | Spring Boot, Jakarta EE, ASP.NET Core | PostgreSQL, Oracle, SQL Server |
| Automação, scripts e linha de comando | Python, Bash, PowerShell, Go | Bibliotecas padrão, Typer, Click, Cobra | Arquivos, SQLite |

## E-commerce (loja virtual)

### Caminhos para montar um e-commerce

Antes de escolher linguagem, decida o caminho. Há quatro, do mais rápido ao mais flexível:

1. **Plataforma pronta (SaaS):** Shopify, Nuvemshop, VTEX e similares. A loja fica no ar em dias, com hospedagem, segurança, checkout e meios de pagamento inclusos; você paga mensalidade e, em alguns planos, taxa por venda. Indicado para pequenos e médios negócios e para validar o mercado.
2. **Plataforma de código aberto instalada no seu servidor:** WooCommerce (plugin do WordPress, em PHP), Magento Open Source e Adobe Commerce (PHP), PrestaShop (PHP). Mais controle sobre o código e sem taxa por venda, mas a hospedagem, as atualizações e a segurança passam a ser sua responsabilidade.
3. **Headless commerce:** o back-end de comércio (catálogo, carrinho, pedidos, pagamentos) é separado da vitrine e exposto por API, e a vitrine é feita com um framework de front-end como Next.js. Opções de código aberto: Medusa (Node.js e TypeScript), Vendure (TypeScript, NestJS e GraphQL), Saleor (Python, Django e GraphQL), Sylius (PHP e Symfony) e Spree (Ruby on Rails). Plataformas SaaS também oferecem modo headless, como o Shopify com a biblioteca Hydrogen.
4. **Desenvolvimento sob medida:** tudo é construído com um framework de uso geral. Só compensa quando as regras de negócio não cabem nas plataformas (marketplace com vários vendedores, B2B com tabelas de preço por cliente, assinatura, integração profunda com ERP) e há equipe para manter.

### Qual stack recomendada para um e-commerce sob medida

A recomendação mais equilibrada hoje é **TypeScript de ponta a ponta**: **Next.js** (React) na vitrine, porque gera páginas no servidor e estáticas, o que ajuda SEO e velocidade, e **Node.js** no back-end, com **NestJS** ou com uma base de comércio pronta como **Medusa** ou **Vendure**, para não reescrever carrinho, pedidos e promoções. Completam a stack **PostgreSQL** (pedidos, estoque e pagamentos com transações ACID), **Redis** (cache, sessões e carrinho), um mecanismo de busca (**Meilisearch**, **Typesense**, **OpenSearch** ou **Elasticsearch**) para busca com filtros, armazenamento de objetos com **CDN** para as imagens e uma fila (**RabbitMQ**, **Amazon SQS** ou **Kafka**) para processar eventos de pedido.

Alternativas igualmente sólidas, conforme a equipe:

- **Java com Spring Boot:** equipes grandes, muitas integrações corporativas (ERP, logística, antifraude) e alto volume.
- **C# com ASP.NET Core:** equipes .NET e ambiente Microsoft; o nopCommerce é uma plataforma de e-commerce de código aberto em ASP.NET Core.
- **Python com Django:** entrega rápida com painel administrativo pronto; o Saleor é baseado em Django.
- **PHP com Laravel ou Symfony:** grande oferta de profissionais e hospedagem barata; Sylius usa Symfony.
- **Ruby on Rails:** produtividade alta em equipes pequenas; o próprio Shopify foi construído em Rails.

### Componentes de um e-commerce

| Componente | Função | Tecnologias comuns |
|---|---|---|
| Catálogo | Produtos, variações (tamanho, cor), preços, categorias e atributos | PostgreSQL (JSONB para atributos variáveis) |
| Busca | Busca por texto, filtros (facetas), autocompletar e correção de digitação | Meilisearch, Typesense, OpenSearch, Elasticsearch |
| Carrinho | Itens escolhidos antes da compra, com expiração | Redis ou banco relacional |
| Checkout | Endereço, frete, cupom, pagamento e confirmação | Back-end com transações e idempotência |
| Pagamentos | Cartão, Pix, boleto, carteiras digitais, parcelamento e estorno | Gateways como Mercado Pago, Pagar.me, PagBank, Stripe e Adyen |
| Estoque | Reserva no checkout, baixa na confirmação e devolução no cancelamento | Banco relacional com bloqueio ou atualização condicional |
| Pedidos | Ciclo de vida do pedido (criado, pago, separado, enviado, entregue) | Máquina de estados e eventos em fila |
| Frete e entrega | Cálculo de frete, etiquetas e rastreio | APIs de transportadoras e intermediadores de frete |
| Clientes e contas | Cadastro, login, endereços, histórico | Autenticação com OAuth 2.0 / OpenID Connect |
| Painel administrativo | Gestão de produtos, pedidos, promoções e relatórios | Admin da plataforma ou aplicação React/Angular |
| Imagens e arquivos | Fotos de produtos em vários tamanhos | Armazenamento de objetos (S3) com CDN |
| Análise | Funil de vendas, conversão e abandono de carrinho | Eventos de analytics e data warehouse |

### Arquitetura recomendada para e-commerce

Comece com um **monólito modular**: um único sistema implantado de uma vez, dividido em módulos com fronteiras claras (catálogo, carrinho, checkout, pagamentos, pedidos, estoque, clientes, frete e promoções). Ele é mais simples de desenvolver, testar e operar, e cada módulo pode virar um serviço separado mais tarde, se o volume ou a equipe exigirem. Microsserviços só compensam com várias equipes independentes e partes do sistema com necessidades de escala muito diferentes.

```mermaid Arquitetura típica de um e-commerce
flowchart LR
    C[Cliente] --> CDN[CDN e vitrine Next.js]
    CDN --> API[API de comércio]
    API --> PG[(PostgreSQL)]
    API --> R[(Redis)]
    API --> B[(Busca)]
    API --> GW[Gateway de pagamento]
    GW -- webhook --> API
    API --> F[Fila de eventos]
    F --> W[Workers: e-mail, estoque, nota fiscal, frete]
```

Boas práticas de arquitetura em lojas virtuais:

- **Idempotência no pagamento:** envie uma chave de idempotência ao gateway e trate os webhooks de forma que a mesma notificação recebida duas vezes não gere dois pedidos pagos.
- **Estoque consistente:** reserve o item no checkout com prazo de expiração e use transações ou atualização condicional (`UPDATE ... WHERE quantidade >= 1`) para não vender o que não existe.
- **Eventos assíncronos:** pedido criado e pedido pago viram eventos em fila; e-mail, baixa de estoque, emissão de nota fiscal e integração com ERP rodam em workers, sem travar o checkout.
- **Cache e CDN:** páginas de produto e categoria em cache e imagens na CDN; preço e estoque sempre conferidos no checkout.
- **Escala horizontal:** servidores de aplicação sem estado (sessão no Redis), réplicas de leitura no banco e autoescalonamento para datas de pico como a Black Friday, validado antes com testes de carga (k6, JMeter, Gatling).
- **Observabilidade:** logs estruturados, métricas (conversão, erros no checkout, tempo de resposta) e rastreamento distribuído com OpenTelemetry.

### Pagamentos e segurança no e-commerce

- **Não guarde dados de cartão:** use o checkout ou a tokenização do gateway, para que o número do cartão nunca passe pelo seu servidor. Isso reduz muito o escopo do PCI DSS, o padrão de segurança obrigatório para quem aceita cartão; a versão em vigor é a 4.0.1, que exige controle dos scripts carregados na página de pagamento (requisitos 6.4.3 e 11.6.1).
- **Meios de pagamento no Brasil:** cartão de crédito com parcelamento, Pix (pagamento instantâneo do Banco Central, confirmado em segundos), boleto e carteiras digitais. Confirme o pagamento pelo webhook do gateway, nunca só pelo retorno do navegador.
- **Antifraude:** análise de risco do gateway ou de serviços especializados e autenticação 3-D Secure em compras com cartão.
- **LGPD:** colete só os dados necessários, informe a finalidade, permita que o cliente consulte e apague seus dados e proteja dados pessoais com criptografia e controle de acesso.
- **Segurança da aplicação:** HTTPS em todo o site, proteção contra os riscos do OWASP Top 10, limite de tentativas no login e no checkout, autenticação em dois fatores no painel administrativo e dependências sempre atualizadas.

### Banco de dados para e-commerce

Use um banco relacional, de preferência **PostgreSQL**, como fonte da verdade para pedidos, pagamentos, estoque e clientes, porque essas operações exigem transações e integridade referencial. Atributos que variam por tipo de produto podem ficar em colunas **JSONB**. **Redis** guarda cache, sessões e carrinhos; um **mecanismo de busca** indexa o catálogo para busca e filtros; e um **data warehouse** (BigQuery, Redshift, Snowflake ou ClickHouse) recebe os eventos para relatórios, sem pesar no banco transacional.

## Outros tipos de projeto

### Site institucional, blog e conteúdo

Para sites de conteúdo, um CMS resolve quase tudo: **WordPress** (PHP) é o mais usado no mundo, com milhares de temas e plugins. Para sites rápidos e seguros com pouco conteúdo dinâmico, prefira geração estática com **Astro** ou **Next.js**, alimentada por um CMS headless (**Strapi**, **Sanity**, **Payload**) e publicada em CDN.

### Aplicação web e SaaS

Para um SaaS (software como serviço), a combinação mais comum é **TypeScript** com **Next.js** ou **React** no front-end e **NestJS** ou **Node.js** no back-end, ou um framework completo como **Django** (Python), **Ruby on Rails** ou **Laravel** (PHP), que trazem autenticação, ORM, migrations e painel prontos. Banco **PostgreSQL**, **Redis** para cache e filas, e atenção desde o início a multi-inquilino (separação dos dados de cada cliente), cobrança recorrente e controle de acesso.

### APIs e back-end

**Java com Spring Boot** e **C# com ASP.NET Core** são as escolhas mais seguras para back-ends corporativos grandes. **Go** se destaca em serviços leves, rápidos e com muita concorrência. **TypeScript com NestJS** ou **Fastify** é ótimo quando a equipe já trabalha com JavaScript. **Python com FastAPI** é a escolha natural para APIs ligadas a dados e IA. **Kotlin com Ktor** ou **Spring Boot** é uma alternativa moderna na JVM.

### Aplicativo mobile

Para o melhor desempenho e acesso total aos recursos do aparelho, use desenvolvimento nativo: **Kotlin com Jetpack Compose** no Android e **Swift com SwiftUI** no iOS. Para um único código nos dois sistemas, **Flutter** (Dart) e **React Native** (JavaScript/TypeScript, normalmente com Expo) são as opções principais; **Ionic com Capacitor** aproveita uma aplicação web existente; **Kotlin Multiplatform** compartilha a lógica e mantém interfaces nativas.

### Aplicação desktop

No Windows, **C#** com **WPF**, **WinUI** ou **.NET MAUI**. Para rodar em Windows, macOS e Linux: **Electron** (tecnologias web, maior consumo de memória), **Tauri** (interface web com núcleo em Rust, executáveis menores), **Avalonia** (C#), **Qt** (C++ ou Python com PySide) e **JavaFX** (Java).

### Dados, BI e inteligência artificial

**Python** domina: **pandas** e **Polars** para tratar dados, **scikit-learn** para machine learning clássico, **PyTorch** e **Hugging Face** para deep learning e modelos de linguagem, **LangChain** e **LlamaIndex** para aplicações com LLM e RAG. **SQL** é indispensável para consultar dados; **Apache Spark** (com PySpark) processa grandes volumes; **dbt** organiza as transformações no data warehouse; **R** é forte em estatística.

### Jogos

**Unity** (C#) é a engine mais usada em jogos mobile e independentes. **Unreal Engine** (C++ e Blueprints) é o padrão em gráficos de alto nível. **Godot** é uma engine de código aberto, com a linguagem GDScript e suporte a C#. Jogos no navegador usam JavaScript ou TypeScript com Phaser, Three.js ou Babylon.js.

### IoT, embarcados e robótica

Microcontroladores usam **C** e **C++** (plataforma **Arduino**, **ESP-IDF** para ESP32, **Zephyr** e **FreeRTOS**), com **Rust** crescendo pela segurança de memória e **MicroPython** para protótipos rápidos. Os dispositivos enviam dados por **MQTT** para a nuvem. Em robótica, o **ROS 2** é o framework padrão, com C++ e Python.

### Sistemas em tempo real

Chats, painéis ao vivo, colaboração e jogos online usam **WebSockets**. **Elixir com Phoenix** lida muito bem com milhões de conexões; **Go** e **Node.js** (com **Socket.IO**) também são comuns; no .NET há o **SignalR**. **Redis** com Pub/Sub ou streams distribui as mensagens entre servidores.

### Sistemas corporativos e financeiros

Bancos, seguradoras, ERPs e sistemas de governo usam principalmente **Java** (Spring Boot, Jakarta EE) e **C#** (ASP.NET Core), pela maturidade, tipagem estática, ferramentas de observabilidade e oferta de profissionais, com bancos relacionais (**PostgreSQL**, **Oracle**, **SQL Server**) e mensageria (**Kafka**, **RabbitMQ**, **IBM MQ**). **Kotlin** é cada vez mais usado nesses ambientes.

### Automação, scripts e linha de comando

**Python** é a escolha principal para automação, integração entre sistemas e raspagem de dados. **Bash** automatiza servidores Linux e pipelines; **PowerShell** automatiza Windows e Azure. Para ferramentas de linha de comando distribuídas como um único executável, **Go** (com Cobra) e **Rust** (com clap) são ideais.

## Stack para MVP e startups

Em um MVP (produto mínimo viável), o objetivo é validar a ideia rápido e barato. Prefira a stack que a equipe já domina, um framework completo e serviços gerenciados: **Next.js** com **TypeScript** e um back-end como serviço (**Supabase** ou **Firebase**), ou **Django**, **Rails** ou **Laravel**, com **PostgreSQL** gerenciado e hospedagem em plataformas como Vercel, Render, Railway, Fly.io ou um serviço gerenciado da AWS, Azure ou Google Cloud. Se o produto for uma loja, comece por uma plataforma pronta e só desenvolva sob medida quando ela limitar o negócio. Evite microsserviços, Kubernetes e arquiteturas complexas antes de ter usuários.

## Monolito ou microsserviços para começar

Comece com um monólito modular. Ele tem uma única implantação, transações simples no mesmo banco e depuração fácil. Microsserviços trazem rede, consistência eventual, observabilidade distribuída e mais custo de operação; compensam quando há várias equipes que precisam publicar de forma independente ou partes do sistema com escala muito diferente. Uma boa divisão em módulos desde o início permite extrair serviços depois, um de cada vez.

## Perguntas frequentes sobre escolha de stack

### Qual a melhor linguagem e framework para um e-commerce?

Depende do tamanho do negócio e da equipe. Para começar a vender rápido, use uma plataforma pronta (Shopify, Nuvemshop, VTEX) ou o WooCommerce. Para um e-commerce sob medida, a recomendação mais equilibrada é TypeScript com Next.js na vitrine e Node.js no back-end (NestJS, ou Medusa ou Vendure como base de comércio), com PostgreSQL, Redis e um mecanismo de busca. Equipes Java devem usar Spring Boot; equipes .NET, ASP.NET Core; equipes Python, Django (ou Saleor); equipes PHP, Laravel ou Symfony. Em qualquer caso, use o gateway de pagamento para não guardar dados de cartão.

### Vale a pena usar plataforma pronta ou desenvolver o e-commerce do zero?

Para a maioria das lojas, a plataforma pronta vale mais a pena: sai mais barato, fica no ar em dias e já resolve hospedagem, segurança, checkout e pagamentos. Desenvolver do zero ou com headless commerce compensa quando o negócio tem regras que as plataformas não atendem (marketplace, B2B, assinaturas, integração profunda com ERP), quando as taxas por venda ficam altas no volume do negócio ou quando a experiência de compra é o diferencial, e há equipe técnica para manter.

### Qual banco de dados usar em um e-commerce?

PostgreSQL como banco principal, para pedidos, pagamentos, estoque e clientes, por causa das transações ACID; Redis para cache, sessões e carrinho; um mecanismo de busca (Meilisearch, Typesense, OpenSearch ou Elasticsearch) para busca e filtros no catálogo; e um data warehouse para relatórios.

### Qual a melhor linguagem para back-end?

Não há uma única: Java (Spring Boot) e C# (ASP.NET Core) para sistemas corporativos grandes; Go para serviços rápidos, leves e concorrentes; TypeScript (NestJS) para equipes JavaScript e produtos web; Python (FastAPI, Django) para APIs ligadas a dados e IA e para entregar rápido; Kotlin como alternativa moderna na JVM. Escolha pela equipe e pelo ecossistema do produto.

### Qual linguagem aprender primeiro?

Python é a mais indicada para começar, pela sintaxe simples e por servir para automação, dados, IA e web. Quem quer trabalhar com sites e aplicações web pode começar por JavaScript, porque roda no navegador e no servidor, e depois passar para TypeScript. Para entender como o computador funciona por dentro, C é uma boa segunda linguagem.

### Qual stack usar em um MVP?

A que a equipe já domina, com um framework completo e serviços gerenciados: Next.js com TypeScript e Supabase ou Firebase, ou Django, Rails ou Laravel com PostgreSQL gerenciado. O importante é lançar rápido, medir e manter a arquitetura simples (monólito modular).

### Qual a melhor linguagem para aplicativo mobile?

Kotlin (Android) e Swift (iOS) para apps nativos com o melhor desempenho; Flutter (Dart) ou React Native (TypeScript) para um código só nos dois sistemas; Ionic com Capacitor para reaproveitar uma aplicação web.

### Qual a melhor linguagem para inteligência artificial e dados?

Python, com pandas e Polars para dados, scikit-learn para machine learning, PyTorch e Hugging Face para deep learning e modelos de linguagem, e LangChain ou LlamaIndex para aplicações com LLM e RAG. SQL é essencial para consultar os dados.

### Qual linguagem usar para jogos?

C# com Unity para jogos mobile e independentes, C++ com Unreal Engine para gráficos de alto nível, GDScript ou C# com Godot (código aberto) e JavaScript ou TypeScript com Phaser ou Three.js para jogos no navegador.

### Qual a melhor linguagem para automação?

Python para automação de tarefas, integração entre sistemas e raspagem de dados; Bash para servidores Linux e pipelines; PowerShell para Windows e Azure.
