# Computação em nuvem e arquitetura de sistemas distribuídos
> Modelos de serviço e de implantação, responsabilidade compartilhada, alta disponibilidade, aplicações cloud-native, microsserviços, serverless, mensageria, padrões de resiliência, observabilidade e estratégias de deploy.

## O que é computação em nuvem

Computação em nuvem é o fornecimento de recursos de computação (servidores, armazenamento, bancos de dados, rede, software, IA) pela internet, sob demanda, com pagamento pelo uso. Em vez de comprar e manter servidores próprios (on-premises), a empresa aluga capacidade de um provedor e ajusta o consumo conforme a necessidade.

### Características essenciais (definição do NIST)

O NIST (National Institute of Standards and Technology, dos Estados Unidos) define cinco características essenciais da nuvem:

1. **Autoatendimento sob demanda:** o cliente provisiona recursos sozinho, sem interação humana com o provedor.
2. **Amplo acesso pela rede:** recursos acessíveis por diversos dispositivos pela rede.
3. **Agrupamento de recursos (pooling):** recursos físicos compartilhados entre vários clientes (multi-inquilino), alocados dinamicamente.
4. **Elasticidade rápida:** capacidade aumenta e diminui rapidamente, muitas vezes de forma automática.
5. **Serviço medido:** o uso é monitorado, controlado e cobrado com transparência.

### Vantagens e desvantagens da nuvem

Vantagens: troca de investimento em equipamentos (CAPEX) por despesa operacional (OPEX), elasticidade, alcance global em minutos, serviços gerenciados (banco, filas, IA) que reduzem trabalho operacional, alta disponibilidade e recuperação de desastres facilitadas, e velocidade para experimentar. Desvantagens e riscos: custos que crescem sem governança, dependência do provedor (vendor lock-in), cobrança por saída de dados, requisitos de conformidade e residência de dados (como a LGPD no Brasil), e a necessidade de novas competências de segurança e operação.

## Modelos de serviço

| Modelo | O provedor gerencia | O cliente gerencia | Exemplos |
|---|---|---|---|
| On-premises | Nada | Tudo: prédio, energia, hardware, rede, SO, aplicação, dados | Datacenter próprio |
| IaaS (Infraestrutura como Serviço) | Hardware, virtualização, rede física | Sistema operacional, runtime, aplicação, dados | Amazon EC2, Azure Virtual Machines, Google Compute Engine |
| CaaS (Contêineres como Serviço) | Infraestrutura e orquestração | Imagens de contêiner e configuração | Amazon ECS/EKS, AKS, GKE, Cloud Run |
| PaaS (Plataforma como Serviço) | Infraestrutura, SO, runtime, escalabilidade | Código e dados | AWS Elastic Beanstalk, Azure App Service, Google App Engine, Heroku, Vercel |
| FaaS (Funções como Serviço / serverless) | Tudo, exceto o código da função | Funções e configuração | AWS Lambda, Azure Functions, Google Cloud Run functions, Cloudflare Workers |
| SaaS (Software como Serviço) | Tudo | Uso e configuração | Gmail, Microsoft 365, Salesforce, Slack |

## Modelos de implantação

- **Nuvem pública:** infraestrutura do provedor compartilhada entre clientes (AWS, Microsoft Azure, Google Cloud, Oracle Cloud, IBM Cloud, Alibaba Cloud, além de provedores como DigitalOcean, Linode/Akamai, Hetzner e Magalu Cloud no Brasil).
- **Nuvem privada:** infraestrutura dedicada a uma organização, no próprio datacenter ou hospedada (OpenStack, VMware, Nutanix).
- **Nuvem híbrida:** combinação de nuvem privada ou on-premises com nuvem pública, integradas (AWS Outposts, Azure Arc e Azure Stack, Google Distributed Cloud).
- **Multicloud:** uso de mais de um provedor público, por resiliência, preço, recursos específicos ou exigência regulatória.
- **Nuvem comunitária:** compartilhada por organizações com interesses comuns, como governo.
- **Nuvem soberana:** ambientes que garantem residência e controle jurídico dos dados em um país ou bloco.

## Modelo de responsabilidade compartilhada

Na nuvem, a segurança é dividida entre provedor e cliente. O provedor é responsável pela segurança "da" nuvem: datacenters, hardware, rede física, hipervisor e os serviços gerenciados em si. O cliente é responsável pela segurança "na" nuvem: identidades e permissões (IAM), configuração de rede e firewalls, criptografia, dados, sistema operacional das máquinas virtuais (em IaaS) e código da aplicação. Quanto mais gerenciado o serviço (de IaaS para SaaS), mais responsabilidade passa ao provedor. A maior parte dos incidentes em nuvem vem de configurações erradas do cliente, como buckets públicos e chaves de acesso vazadas.

## Infraestrutura global

- **Região:** área geográfica com vários datacenters (por exemplo, `sa-east-1` em São Paulo na AWS, `Brazil South` no Azure, `southamerica-east1` no Google Cloud).
- **Zona de disponibilidade (AZ):** um ou mais datacenters isolados dentro de uma região, com energia e rede independentes, ligados por rede de baixa latência. Distribuir a aplicação entre zonas protege contra a falha de um datacenter.
- **Pontos de presença (edge locations):** locais da CDN, próximos dos usuários, para cache e baixa latência.
- **Zonas locais e Wavelength:** extensões para latência muito baixa em cidades e redes 5G.

Critérios para escolher a região: latência para os usuários, exigências legais de residência de dados, disponibilidade dos serviços desejados e preço (São Paulo costuma ser mais cara que regiões dos Estados Unidos).

## Escalabilidade, disponibilidade e confiabilidade

### Escalabilidade vertical e horizontal

Escalabilidade vertical (scale up) é aumentar a capacidade de um servidor: mais CPU, memória ou disco. É simples, mas tem limite físico e costuma exigir reinício. Escalabilidade horizontal (scale out) é adicionar mais servidores e distribuir a carga entre eles com um balanceador. Exige aplicações sem estado (stateless), com sessões e arquivos fora do servidor (Redis, banco, armazenamento de objetos), mas não tem limite prático e aumenta a disponibilidade. Elasticidade é escalar automaticamente para cima e para baixo conforme a demanda (auto scaling).

### Alta disponibilidade e tolerância a falhas

Alta disponibilidade é manter o serviço funcionando a maior parte do tempo, eliminando pontos únicos de falha com redundância (várias instâncias em várias zonas, banco com réplica e failover automático, balanceadores redundantes). Tolerância a falhas é continuar funcionando mesmo durante a falha de componentes. A disponibilidade é expressa em "noves":

| Disponibilidade | Indisponibilidade máxima por ano | Por mês (30 dias) |
|---|---|---|
| 99% | 3,65 dias | 7,2 horas |
| 99,9% (três noves) | 8,76 horas | 43,2 minutos |
| 99,95% | 4,38 horas | 21,6 minutos |
| 99,99% (quatro noves) | 52,6 minutos | 4,32 minutos |
| 99,999% (cinco noves) | 5,26 minutos | 25,9 segundos |

Componentes em série multiplicam disponibilidades (dois serviços de 99,9% em sequência resultam em cerca de 99,8%); componentes redundantes em paralelo aumentam a disponibilidade.

### SLA, SLO, SLI e orçamento de erros

- **SLI (Service Level Indicator):** a métrica medida, como a porcentagem de requisições com sucesso ou a latência do percentil 99.
- **SLO (Service Level Objective):** a meta interna para o SLI, como "99,9% das requisições com sucesso em 30 dias".
- **SLA (Service Level Agreement):** o compromisso contratual com o cliente, com penalidades (créditos) se não for cumprido; costuma ser mais folgado que o SLO.
- **Orçamento de erros (error budget):** a margem de falha permitida pelo SLO (100% menos o SLO). Enquanto há orçamento, a equipe lança novidades; quando acaba, prioriza confiabilidade. Esses conceitos vêm da SRE (Site Reliability Engineering), disciplina criada no Google.

### Recuperação de desastres: RTO e RPO

RTO (Recovery Time Objective) é o tempo máximo aceitável para restaurar o serviço após um desastre. RPO (Recovery Point Objective) é a quantidade máxima de dados que se aceita perder, medida em tempo (um RPO de 15 minutos exige backups ou replicação pelo menos a cada 15 minutos). Estratégias de recuperação de desastres, da mais barata e lenta à mais cara e rápida: backup e restauração, piloto aceso (pilot light, o mínimo do ambiente sempre ligado em outra região), espera aquecida (warm standby, ambiente reduzido funcionando) e multissite ativo-ativo.

## Aplicações cloud-native

Cloud-native é o jeito de construir aplicações para aproveitar a nuvem: contêineres, microsserviços, infraestrutura imutável, APIs declarativas, automação e observabilidade. A CNCF (Cloud Native Computing Foundation), da Linux Foundation, mantém projetos como Kubernetes, Prometheus, Envoy, containerd, Helm, Argo, OpenTelemetry e etcd.

### Metodologia dos 12 fatores (The Twelve-Factor App)

A metodologia dos 12 fatores, publicada por engenheiros do Heroku, descreve boas práticas para aplicações de nuvem:

| Fator | Princípio |
|---|---|
| 1. Base de código | Uma base de código versionada, vários deploys |
| 2. Dependências | Declare e isole dependências explicitamente |
| 3. Configuração | Guarde a configuração no ambiente (variáveis de ambiente), não no código |
| 4. Serviços de apoio | Trate bancos, filas e caches como recursos anexados, trocáveis por configuração |
| 5. Build, release, run | Separe estritamente as etapas de build, release e execução |
| 6. Processos | Execute a aplicação como processos sem estado |
| 7. Vínculo de porta | Exporte serviços por uma porta (servidor embutido) |
| 8. Concorrência | Escale horizontalmente com o modelo de processos |
| 9. Descartabilidade | Inicie rápido e encerre de forma graciosa |
| 10. Paridade entre ambientes | Mantenha desenvolvimento, homologação e produção o mais parecidos possível |
| 11. Logs | Trate logs como fluxos de eventos (escreva na saída padrão) |
| 12. Processos administrativos | Rode tarefas administrativas como processos pontuais no mesmo ambiente |

### Infraestrutura imutável e como código

Infraestrutura imutável significa nunca alterar servidores em produção: para mudar algo, cria-se uma nova imagem (de máquina ou de contêiner) e substituem-se as instâncias antigas. Isso elimina divergências de configuração (configuration drift) e facilita reverter. Infraestrutura como código (IaC) descreve a infraestrutura em arquivos versionados (Terraform, CloudFormation, Pulumi, Bicep), tratada no capítulo de DevOps.

## Monólito, monólito modular e microsserviços

### Monólito

Um monólito é uma aplicação implantada como uma única unidade. É simples de desenvolver, testar, implantar e depurar no início, com transações locais e sem latência de rede entre módulos. Com o crescimento, pode ficar difícil de entender, escalar de forma seletiva e evoluir por várias equipes.

### Monólito modular

Um monólito modular é uma única unidade de implantação dividida internamente em módulos com fronteiras claras (por contexto delimitado do DDD), interfaces explícitas e sem acesso direto aos dados de outros módulos. É o ponto de partida recomendado por muitos arquitetos: oferece boa parte da organização dos microsserviços sem o custo operacional de um sistema distribuído, e facilita extrair serviços depois.

### Microsserviços

Microsserviços são serviços pequenos, independentes e implantáveis separadamente, cada um responsável por uma capacidade de negócio, com seu próprio banco de dados (database per service), comunicando-se por APIs ou mensagens. Vantagens: implantação e escala independentes, autonomia das equipes, isolamento de falhas e liberdade tecnológica. Custos: complexidade de sistema distribuído (rede, latência, falhas parciais), consistência eventual entre serviços, transações distribuídas, observabilidade, testes de integração e infraestrutura de plataforma. A Lei de Conway diz que a arquitetura de um sistema tende a espelhar a estrutura de comunicação da organização; por isso microsserviços funcionam melhor com equipes autônomas e alinhadas aos serviços.

| Aspecto | Monólito | Microsserviços |
|---|---|---|
| Implantação | Única | Independente por serviço |
| Escala | Da aplicação inteira | Por serviço |
| Dados | Banco compartilhado | Um banco por serviço |
| Transações | ACID locais | Sagas e consistência eventual |
| Complexidade operacional | Baixa | Alta (orquestração, observabilidade, rede) |
| Indicado para | Produtos novos, equipes pequenas | Domínios grandes, muitas equipes, escala diferenciada |

### Padrões de microsserviços

- **API Gateway e BFF:** ponto de entrada único e back-ends por tipo de cliente.
- **Service discovery:** localizar instâncias dinamicamente (DNS do Kubernetes, Consul, AWS Cloud Map).
- **Service mesh:** camada de infraestrutura que gerencia a comunicação entre serviços com proxies sidecar ou sem sidecar (Istio, Linkerd, Consul Connect): mTLS automático, retries, timeouts, circuit breaking e telemetria sem mudar o código.
- **Strangler Fig (figueira estranguladora):** migrar um legado aos poucos, desviando funcionalidades para o novo sistema até o antigo poder ser desligado.
- **Anti-corruption layer:** camada de tradução entre o novo modelo e um sistema legado.
- **Sidecar e Ambassador:** processos auxiliares implantados junto ao serviço (logs, proxy, configuração).
- **Database per service** e **Shared database** (antipadrão quando acopla serviços).

## Serverless

Serverless é o modelo em que o provedor gerencia toda a infraestrutura e a escala, e o cliente paga apenas pelo uso efetivo (execuções, tempo de processamento, requisições), sem custo quando não há tráfego. Inclui funções (FaaS) e serviços gerenciados serverless (bancos como DynamoDB e Aurora Serverless, filas, armazenamento de objetos, API Gateway). Características das funções: acionadas por eventos (requisição HTTP, mensagem em fila, arquivo enviado, agendamento), sem estado, com tempo máximo de execução e com partida a frio (cold start), a latência extra quando uma nova instância precisa ser criada. Indicado para cargas variáveis ou esporádicas, automações, processamento de eventos e APIs simples; menos indicado para processos longos, cargas constantes e altas (onde contêineres ou máquinas podem sair mais baratos) e aplicações sensíveis a latência de partida.

## Mensageria e arquitetura orientada a eventos

### Comunicação síncrona e assíncrona

Na comunicação síncrona (HTTP, gRPC), o serviço chamador espera a resposta; é simples, mas acopla a disponibilidade dos serviços e propaga latência e falhas em cadeia. Na comunicação assíncrona, o serviço publica uma mensagem em um intermediário (broker) e segue; o consumidor processa quando puder. Isso desacopla serviços no tempo, absorve picos de carga e aumenta a resiliência, em troca de consistência eventual e maior complexidade de depuração.

### Filas e publicação/assinatura

- **Fila (point-to-point):** cada mensagem é consumida por um único consumidor entre vários (competing consumers). Exemplos: Amazon SQS, RabbitMQ (filas), Azure Queue Storage e Service Bus queues.
- **Publicação/assinatura (pub/sub):** cada mensagem publicada em um tópico é entregue a todos os assinantes. Exemplos: Amazon SNS, Google Pub/Sub, Azure Service Bus topics, Redis Pub/Sub.
- **Log de eventos (streaming):** as mensagens ficam gravadas em um log ordenado e particionado, e cada consumidor controla sua posição (offset), podendo reprocessar eventos. Exemplos: Apache Kafka, Amazon Kinesis, Azure Event Hubs, Redpanda, Apache Pulsar.
- **Barramento de eventos:** roteamento de eventos por regras (Amazon EventBridge, Azure Event Grid).

### Apache Kafka

Kafka é uma plataforma distribuída de streaming de eventos criada no LinkedIn (2011) e mantida pela Apache. Conceitos: tópicos divididos em partições (a ordem é garantida só dentro de cada partição, e a chave da mensagem define a partição), brokers (servidores do cluster), réplicas e líderes por partição, produtores, consumidores organizados em grupos de consumidores (cada partição é lida por um único consumidor do grupo), offsets, retenção configurável por tempo ou tamanho, compactação de log (mantém só o último valor por chave). O Kafka moderno usa o modo KRaft, sem depender do ZooKeeper. Ecossistema: Kafka Connect (integração com bancos e sistemas), Kafka Streams e ksqlDB (processamento de fluxos), Schema Registry (Avro, Protobuf, JSON Schema). Usos: integração entre microsserviços, CDC, pipelines de dados, logs e métricas, processamento em tempo real.

### RabbitMQ

RabbitMQ é um broker de mensagens tradicional que implementa AMQP 0-9-1 (e também AMQP 1.0, MQTT e STOMP). Os produtores publicam em exchanges, que roteiam para filas por bindings: exchange direct (por chave de roteamento exata), topic (por padrão de chave com curingas), fanout (para todas as filas ligadas) e headers. Recursos: confirmação de mensagens (ack), filas de mensagens mortas (dead letter), TTL, prioridades, quorum queues (replicadas com Raft) e streams. É indicado para filas de tarefas e roteamento flexível; o Kafka é indicado para alto volume, retenção e reprocessamento.

### Garantias de entrega e idempotência

- **No máximo uma vez (at-most-once):** a mensagem pode se perder, nunca se repete.
- **Pelo menos uma vez (at-least-once):** a mensagem nunca se perde, mas pode chegar repetida. É a garantia mais comum.
- **Exatamente uma vez (exactly-once):** difícil em sistemas distribuídos; o Kafka oferece semântica exactly-once dentro do próprio ecossistema com produtores idempotentes e transações.

Como a entrega costuma ser pelo menos uma vez, os consumidores devem ser idempotentes: processar a mesma mensagem duas vezes não pode gerar efeito duplicado (guarde os identificadores de mensagens já processadas ou use operações naturalmente idempotentes). Mensagens que falham repetidamente vão para uma fila de mensagens mortas (DLQ) para análise.

### Padrões de dados distribuídos

- **Saga:** sequência de transações locais em vários serviços em que cada passo publica um evento ou comando para o próximo; se um passo falha, transações compensatórias desfazem os anteriores (por exemplo, estornar o pagamento se não houver estoque). Pode ser coreografada (cada serviço reage a eventos) ou orquestrada (um orquestrador central comanda os passos, como AWS Step Functions, Temporal ou Camunda).
- **Transactional Outbox:** para publicar um evento de forma confiável junto com a alteração no banco, grava-se o evento em uma tabela de saída (outbox) na mesma transação local; um processo separado (ou CDC com Debezium) lê a tabela e publica no broker. Evita o problema da escrita dupla (gravar no banco e no broker sem atomicidade).
- **Inbox / consumidor idempotente:** registrar mensagens recebidas para descartar duplicatas.
- **CQRS (Command Query Responsibility Segregation):** separar o modelo de escrita (comandos) do modelo de leitura (consultas), que pode ser um banco ou visão otimizada para leitura, atualizado por eventos.
- **Event Sourcing:** guardar o estado como uma sequência imutável de eventos (ContaAberta, ValorDepositado, ValorSacado) em vez de guardar só o estado atual; o estado é reconstruído reproduzindo os eventos, com auditoria completa. Costuma ser combinado com CQRS.
- **Two-Phase Commit (2PC):** protocolo de transação distribuída com coordenador; garante atomicidade, mas bloqueia e escala mal, por isso é evitado em microsserviços.

## Padrões de resiliência

- **Timeout:** toda chamada de rede deve ter tempo limite; sem ele, recursos ficam presos esperando para sempre.
- **Retry com backoff exponencial e jitter:** repetir chamadas que falharam por erros transitórios, aumentando o intervalo a cada tentativa (1 s, 2 s, 4 s) com uma variação aleatória (jitter) para evitar que todos os clientes repitam ao mesmo tempo. Só repita operações idempotentes e erros transitórios (timeouts, 429, 503), com limite de tentativas.
- **Circuit breaker (disjuntor):** após muitas falhas seguidas, o disjuntor abre e as chamadas falham imediatamente por um tempo, protegendo o serviço com problema e o chamador; depois passa ao estado semiaberto e testa algumas chamadas antes de fechar de novo. Bibliotecas: Resilience4j (Java), Polly (.NET), opossum (Node.js), e service meshes.
- **Bulkhead (anteparas):** isolar recursos (pools de threads ou conexões separados) para que a falha de uma dependência não esgote tudo.
- **Fallback:** resposta alternativa quando a dependência falha (cache, valor padrão, funcionalidade reduzida).
- **Rate limiting e load shedding:** recusar o excesso de carga de forma controlada para preservar o restante.
- **Health checks:** endpoints de verificação de saúde (liveness e readiness) usados por balanceadores e orquestradores.
- **Degradação graciosa:** manter funções essenciais quando partes do sistema falham.
- **Engenharia do caos:** injetar falhas de propósito em ambiente controlado para verificar a resiliência (Chaos Monkey da Netflix, AWS Fault Injection Service, Chaos Mesh, LitmusChaos).

## Observabilidade

Observabilidade é a capacidade de entender o estado interno de um sistema a partir dos dados que ele emite. Os três pilares clássicos são logs, métricas e traces; perfis contínuos (profiling) e eventos completam o quadro.

- **Logs:** registros de eventos com carimbo de tempo. Prefira logs estruturados (JSON) com campos como nível, mensagem, serviço, `trace_id` e identificadores de negócio, escritos na saída padrão e enviados a uma plataforma central (Elasticsearch/OpenSearch com Kibana, Grafana Loki, CloudWatch Logs, Datadog, Splunk). Nunca registre senhas, tokens ou dados pessoais sensíveis.
- **Métricas:** valores numéricos agregados ao longo do tempo (contadores, medidores, histogramas). Métodos de referência: RED para serviços (Rate, Errors, Duration: taxa de requisições, erros e duração) e USE para recursos (Utilization, Saturation, Errors). Os quatro sinais de ouro do SRE são latência, tráfego, erros e saturação. Ferramentas: Prometheus (coleta por pull e consulta com PromQL), Grafana (painéis), CloudWatch, Datadog, New Relic.
- **Traces distribuídos:** acompanham uma requisição por todos os serviços que ela atravessa, como uma árvore de spans com duração, mostrando onde o tempo é gasto. O contexto é propagado entre serviços por cabeçalhos (W3C Trace Context, `traceparent`). Ferramentas: Jaeger, Grafana Tempo, Zipkin, AWS X-Ray, Datadog APM.
- **OpenTelemetry (OTel):** padrão aberto da CNCF com APIs, SDKs e o Collector para gerar e exportar logs, métricas e traces de forma independente de fornecedor. É hoje o padrão de instrumentação.
- **Alertas:** baseados em sintomas que afetam usuários (SLOs, taxa de erro, latência) em vez de causas internas, com runbooks e plantão (on-call). Evite a fadiga de alertas.
- **Percentis de latência:** use p50 (mediana), p95 e p99 em vez de média, porque a média esconde a experiência dos usuários mais afetados.

## Estratégias de deploy

| Estratégia | Como funciona | Vantagens | Cuidados |
|---|---|---|---|
| Recreate | Desliga a versão antiga e sobe a nova | Simples | Indisponibilidade durante a troca |
| Rolling update | Substitui instâncias aos poucos | Sem indisponibilidade, padrão no Kubernetes | Duas versões convivem por um tempo |
| Blue/green | Dois ambientes completos; o tráfego é trocado de uma vez | Reversão instantânea | Custo dobrado durante a troca; migrações de banco compatíveis |
| Canary | A nova versão recebe uma pequena porcentagem do tráfego, que aumenta se as métricas estiverem boas | Risco controlado com usuários reais | Exige métricas e roteamento por porcentagem |
| Shadow (espelhamento) | A nova versão recebe uma cópia do tráfego, sem responder aos usuários | Teste realista sem impacto | Cuidado com efeitos colaterais (escritas, e-mails) |
| Feature flags | O código novo vai para produção desligado e é ativado por configuração | Separa deploy de lançamento, permite testes A/B e reversão sem novo deploy | Limpar flags antigas |

## FinOps e custos na nuvem

FinOps é a prática de gestão financeira da nuvem que une engenharia, finanças e negócio. Boas práticas: etiquetar recursos (tags por projeto, ambiente e centro de custo), acompanhar custos com orçamentos e alertas, dimensionar corretamente (rightsizing) instâncias superdimensionadas, desligar ambientes de desenvolvimento fora do horário, usar compromissos de uso (instâncias reservadas, savings plans) para cargas estáveis e instâncias spot para cargas tolerantes a interrupção, aplicar ciclo de vida em armazenamento (mover dados frios para classes mais baratas), reduzir transferência de dados entre regiões e para a internet, e remover recursos órfãos (discos, IPs, snapshots).

## Perguntas frequentes sobre computação em nuvem

### Qual a diferença entre IaaS, PaaS e SaaS?

Em IaaS você aluga a infraestrutura (máquinas virtuais, rede, discos) e cuida do sistema operacional para cima. Em PaaS você entrega só o código e os dados, e o provedor cuida do servidor, do runtime e da escala. Em SaaS você usa um software pronto pela internet. Quanto mais para o SaaS, menos controle e menos trabalho operacional.

### O que é serverless?

É um modelo em que você não gerencia servidores: o provedor executa seu código ou serviço sob demanda, escala automaticamente e cobra só pelo uso. Ainda existem servidores, mas eles são invisíveis para você. AWS Lambda e Azure Functions são exemplos de funções serverless.

### Quando usar microsserviços?

Quando o domínio é grande, há várias equipes que precisam implantar de forma independente e partes do sistema têm necessidades de escala muito diferentes. Para produtos novos e equipes pequenas, um monólito modular costuma ser mais produtivo; microsserviços podem ser extraídos depois, quando houver motivo concreto.

### O que é o padrão circuit breaker?

É um mecanismo que interrompe chamadas para uma dependência que está falhando repetidamente, fazendo-as falhar rápido por um tempo, em vez de esperar timeouts. Ele protege o sistema de falhas em cascata e dá tempo para a dependência se recuperar, testando-a de novo aos poucos.

### Qual a diferença entre fila e tópico?

Em uma fila, cada mensagem é entregue a um único consumidor, ideal para distribuir tarefas. Em um tópico (pub/sub), cada mensagem é entregue a todos os assinantes, ideal para notificar vários serviços sobre um evento.

### O que é RTO e RPO?

RTO (Recovery Time Objective) é quanto tempo o serviço pode ficar fora do ar após um desastre. RPO (Recovery Point Objective) é quanto de dados, em tempo, se aceita perder. Um sistema com RTO de 1 hora e RPO de 5 minutos precisa voltar em até uma hora, perdendo no máximo os últimos cinco minutos de dados.

### O que é observabilidade e qual a diferença para monitoramento?

Monitoramento acompanha métricas e alertas definidos de antemão para problemas conhecidos. Observabilidade é a capacidade de investigar problemas novos e inesperados a partir de logs, métricas e traces ricos em contexto, fazendo perguntas que não foram previstas.

### O que é a metodologia dos 12 fatores?

É um conjunto de 12 boas práticas para aplicações de nuvem: base de código única, dependências declaradas, configuração em variáveis de ambiente, serviços de apoio como recursos anexados, separação entre build, release e execução, processos sem estado, vínculo de porta, escala por processos, descartabilidade, paridade entre ambientes, logs como fluxos e tarefas administrativas como processos pontuais.
