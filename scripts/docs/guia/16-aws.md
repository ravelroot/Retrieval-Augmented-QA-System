# Amazon Web Services (AWS)
> Os principais serviços da AWS por categoria: identidade, computação, armazenamento, bancos de dados, rede, integração, observabilidade, segurança e IA, o AWS Well-Architected Framework, modelos de preço e a correspondência com Azure e Google Cloud.

## Visão geral da AWS

A AWS (Amazon Web Services) é a plataforma de nuvem da Amazon, lançada comercialmente em 2006 com o S3 e o EC2, e o maior provedor de nuvem pública em participação de mercado, seguida por Microsoft Azure e Google Cloud. Oferece mais de 200 serviços, acessados pelo Console de Gerenciamento (interface web), pela AWS CLI, por SDKs em várias linguagens, por APIs e por ferramentas de infraestrutura como código (CloudFormation, CDK, Terraform). A região de São Paulo é a `sa-east-1`.

### Conta, organizações e faturamento

Uma conta AWS é o limite básico de isolamento de recursos, segurança e faturamento. O AWS Organizations agrupa várias contas em unidades organizacionais (OUs), com faturamento consolidado e políticas de controle de serviço (SCPs) que limitam o que as contas podem fazer. A boa prática é usar várias contas (produção, homologação, desenvolvimento, segurança, logs), configuradas com o AWS Control Tower e uma landing zone. O usuário raiz (root) da conta deve ter MFA e não deve ser usado no dia a dia. Ferramentas de custo: AWS Budgets (orçamentos e alertas), Cost Explorer, Cost and Usage Report, Compute Optimizer e Trusted Advisor.

## IAM: identidade e acesso

O IAM (Identity and Access Management) controla quem pode fazer o quê em quais recursos. É global (não pertence a uma região) e gratuito.

- **Usuário IAM:** identidade de uma pessoa ou aplicação com credenciais de longo prazo. Para pessoas, a recomendação atual é usar o IAM Identity Center (antigo AWS SSO) com credenciais temporárias.
- **Grupo:** conjunto de usuários que recebem as mesmas políticas.
- **Role (função):** identidade sem credenciais fixas, assumida temporariamente por usuários, serviços (uma instância EC2, uma função Lambda) ou contas externas, por meio do AWS STS (Security Token Service). Prefira roles a chaves de acesso.
- **Política (policy):** documento JSON com permissões (`Effect`, `Action`, `Resource`, `Condition`). Tipos: gerenciadas pela AWS, gerenciadas pelo cliente, inline, baseadas em recurso (como a política de um bucket S3), limites de permissão (permission boundaries) e SCPs.
- **Avaliação:** tudo é negado por padrão; uma permissão explícita (`Allow`) concede; uma negação explícita (`Deny`) sempre prevalece.

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "LerEnviarUploads",
      "Effect": "Allow",
      "Action": ["s3:GetObject", "s3:PutObject"],
      "Resource": "arn:aws:s3:::empresa-uploads-prod/clientes/*"
    },
    {
      "Sid": "ExigirTls",
      "Effect": "Deny",
      "Action": "s3:*",
      "Resource": ["arn:aws:s3:::empresa-uploads-prod", "arn:aws:s3:::empresa-uploads-prod/*"],
      "Condition": { "Bool": { "aws:SecureTransport": "false" } }
    }
  ]
}
```

Boas práticas de IAM: princípio do menor privilégio, MFA para todos os humanos, nada de chaves de acesso no código ou em repositórios, roles para serviços e para CI/CD (com federação OIDC do GitHub Actions, por exemplo), revisão periódica com o IAM Access Analyzer, e ARNs (Amazon Resource Names, como `arn:aws:s3:::meu-bucket`) para identificar recursos de forma única.

## Computação

### Amazon EC2

O EC2 (Elastic Compute Cloud) fornece máquinas virtuais (instâncias). Conceitos:

- **AMI (Amazon Machine Image):** imagem com sistema operacional e software usada para criar instâncias.
- **Tipos de instância:** famílias por finalidade: uso geral (M, T, com T de desempenho com créditos de CPU), otimizadas para computação (C), para memória (R, X), para armazenamento (I, D) e com aceleradores (P e G com GPUs, Inf e Trn com chips da AWS para IA). Instâncias com processadores Graviton (ARM, sufixo `g`, como `m7g`) costumam ter melhor preço por desempenho.
- **Armazenamento:** volumes EBS (persistentes) e instance store (efêmero, apagado ao parar a instância).
- **Security groups:** firewalls virtuais com estado no nível da instância.
- **Pares de chaves** para SSH, ou acesso sem chave pelo Session Manager do Systems Manager.
- **User data:** script executado na primeira inicialização.
- **Elastic IP:** endereço IPv4 público fixo.
- **Placement groups:** controle de posicionamento físico (cluster, spread, partition).

### Auto Scaling e Elastic Load Balancing

O EC2 Auto Scaling mantém um grupo de instâncias (ASG) com tamanho mínimo, desejado e máximo, substitui instâncias com falha e escala por políticas (rastreamento de meta, como manter a CPU em 50%, por etapas ou agendado), a partir de um launch template.

O Elastic Load Balancing distribui o tráfego entre destinos saudáveis em várias zonas:

| Balanceador | Camada | Uso |
|---|---|---|
| Application Load Balancer (ALB) | 7 (HTTP/HTTPS) | Roteamento por caminho, host, cabeçalho; WebSocket, gRPC; integração com WAF e Cognito |
| Network Load Balancer (NLB) | 4 (TCP/UDP/TLS) | Altíssimo desempenho, IP estático, baixa latência |
| Gateway Load Balancer (GWLB) | 3 | Inserir appliances de rede (firewalls, inspeção) |

### AWS Lambda

O Lambda executa funções sob demanda sem gerenciar servidores, cobrando por número de invocações e duração (em milissegundos, proporcional à memória configurada). Suporta Node.js, Python, Java, .NET, Ruby e runtimes personalizados, além de imagens de contêiner. Gatilhos: API Gateway, Function URLs, S3, SQS, SNS, EventBridge, DynamoDB Streams, Kinesis e outros. Limites importantes: tempo máximo de execução de 15 minutos e memória de 128 MB a 10.240 MB (a CPU é proporcional à memória). Recursos: camadas (layers) para dependências compartilhadas, variáveis de ambiente, concorrência reservada e provisionada (reduz cold start), SnapStart (Java, Python e .NET) e destinos para sucesso e falha.

```python
import json
import os

import boto3

s3 = boto3.client("s3")
BUCKET = os.environ["BUCKET_RELATORIOS"]


def handler(event, context):
    corpo = json.loads(event.get("body") or "{}")
    nome = corpo.get("nome")
    if not nome:
        return {"statusCode": 422, "body": json.dumps({"erro": "nome é obrigatório"})}
    chave = f"relatorios/{context.aws_request_id}.json"
    s3.put_object(Bucket=BUCKET, Key=chave, Body=json.dumps(corpo).encode(), ContentType="application/json")
    return {"statusCode": 201, "headers": {"Location": chave}, "body": json.dumps({"chave": chave})}
```

### Contêineres na AWS

- **Amazon ECR (Elastic Container Registry):** registro privado de imagens de contêiner, com varredura de vulnerabilidades.
- **Amazon ECS (Elastic Container Service):** orquestrador de contêineres da AWS, mais simples que o Kubernetes; executa tarefas e serviços definidos por task definitions.
- **Amazon EKS (Elastic Kubernetes Service):** Kubernetes gerenciado.
- **AWS Fargate:** motor serverless para ECS e EKS: roda contêineres sem gerenciar instâncias.
- **AWS App Runner:** implanta aplicações web a partir de código ou imagem, com escala automática.

### Outros serviços de computação

AWS Elastic Beanstalk (PaaS para aplicações web em várias linguagens), Amazon Lightsail (servidores virtuais simples com preço fixo), AWS Batch (processamento em lote) e AWS Outposts (infraestrutura AWS no datacenter do cliente).

## Armazenamento

### Amazon S3

O S3 (Simple Storage Service) é o armazenamento de objetos da AWS. Objetos (arquivos de até 5 TB, com metadados) ficam em buckets, cujos nomes são globalmente únicos, e são identificados por chaves (como `clientes/7/contrato.pdf`; não há pastas reais, só prefixos). O S3 foi projetado para durabilidade de 99,999999999% (11 noves) e, desde dezembro de 2020, oferece consistência forte de leitura após escrita para todas as operações.

| Classe de armazenamento | Uso |
|---|---|
| S3 Standard | Dados acessados com frequência |
| S3 Intelligent-Tiering | Padrão de acesso desconhecido ou variável; move objetos automaticamente entre camadas |
| S3 Standard-IA | Acesso infrequente com recuperação rápida |
| S3 One Zone-IA | Acesso infrequente em uma única zona (dados recriáveis) |
| S3 Glacier Instant Retrieval | Arquivo raramente acessado com recuperação em milissegundos |
| S3 Glacier Flexible Retrieval | Arquivo com recuperação em minutos a horas |
| S3 Glacier Deep Archive | Arquivo de longo prazo, recuperação em até 12 a 48 horas, o menor custo |
| S3 Express One Zone | Latência de um dígito de milissegundo para cargas de alto desempenho |

Recursos do S3: versionamento, regras de ciclo de vida (transição de classe e expiração), replicação entre regiões e entre contas, criptografia (por padrão com SSE-S3; SSE-KMS com chaves gerenciadas), Block Public Access (bloqueio de acesso público, ativo por padrão em buckets novos), políticas de bucket, URLs pré-assinadas (acesso temporário a um objeto sem credenciais), Object Lock (WORM, para conformidade), notificações de eventos, hospedagem de sites estáticos e upload multipart. O S3 também é a base de data lakes (com Athena para consultar com SQL e Glue para catálogo e ETL).

### EBS, EFS e FSx

- **Amazon EBS (Elastic Block Store):** discos em bloco para instâncias EC2, presos a uma zona de disponibilidade. Tipos: gp3 (SSD de uso geral, padrão recomendado), io2 (SSD de IOPS provisionadas), st1 e sc1 (HDD). Snapshots incrementais ficam no S3.
- **Amazon EFS (Elastic File System):** sistema de arquivos NFS gerenciado e elástico, compartilhado por várias instâncias e zonas.
- **Amazon FSx:** sistemas de arquivos gerenciados (Windows File Server, Lustre para alto desempenho, NetApp ONTAP, OpenZFS).
- **AWS Backup:** backup centralizado de vários serviços; **AWS Storage Gateway:** integra armazenamento local à nuvem; **AWS Snow Family:** transferência física de grandes volumes de dados.

## Bancos de dados

| Serviço | Tipo | Observação |
|---|---|---|
| Amazon RDS | Relacional gerenciado | PostgreSQL, MySQL, MariaDB, SQL Server, Oracle, Db2; backups automáticos, Multi-AZ, réplicas de leitura |
| Amazon Aurora | Relacional compatível com MySQL e PostgreSQL | Armazenamento distribuído em 3 zonas com 6 cópias, até 15 réplicas, Aurora Serverless v2, Global Database |
| Amazon DynamoDB | Chave-valor e documentos | Serverless, latência de milissegundos em qualquer escala |
| Amazon ElastiCache e MemoryDB | Em memória | Redis OSS, Valkey e Memcached; MemoryDB é durável |
| Amazon DocumentDB | Documentos | Compatível com a API do MongoDB |
| Amazon Neptune | Grafos | Gremlin, openCypher, SPARQL |
| Amazon Keyspaces | Colunar | Compatível com Cassandra |
| Amazon Timestream | Séries temporais | Inclui opção gerenciada de InfluxDB |
| Amazon Redshift | Data warehouse | Colunar, MPP, Redshift Serverless e Spectrum (consulta no S3) |
| Amazon OpenSearch Service | Busca e análise | OpenSearch e Elasticsearch gerenciados, busca vetorial |

No RDS, Multi-AZ mantém uma réplica síncrona em outra zona com failover automático (alta disponibilidade), enquanto réplicas de leitura são assíncronas e servem para escalar leituras. O RDS Proxy reúne conexões, o que é importante com Lambda. Ferramentas de migração: AWS DMS (Database Migration Service) e AWS SCT (Schema Conversion Tool).

## Rede e entrega de conteúdo

### Amazon VPC

Uma VPC (Virtual Private Cloud) é uma rede virtual isolada na AWS, definida por um bloco CIDR (por exemplo, `10.0.0.0/16`), que abrange as zonas de uma região.

- **Sub-rede:** faixa de IPs dentro de uma zona de disponibilidade. Uma sub-rede pública tem rota para um Internet Gateway; uma sub-rede privada não tem rota direta da internet.
- **Internet Gateway (IGW):** permite comunicação entre a VPC e a internet.
- **NAT Gateway:** permite que recursos em sub-redes privadas acessem a internet (atualizações, APIs externas) sem serem acessíveis de fora. Fica em uma sub-rede pública e é cobrado por hora e por GB processado.
- **Tabelas de rotas:** definem para onde o tráfego de cada sub-rede vai.
- **Security group:** firewall com estado, no nível da interface de rede, só com regras de permissão; a resposta é liberada automaticamente.
- **Network ACL (NACL):** firewall sem estado, no nível da sub-rede, com regras de permissão e negação numeradas; é preciso liberar a resposta explicitamente.
- **VPC Endpoints:** acesso privado a serviços da AWS sem passar pela internet (gateway endpoints para S3 e DynamoDB, interface endpoints com AWS PrivateLink para os demais).
- **Conectividade:** VPC Peering (entre duas VPCs), Transit Gateway (hub para muitas VPCs e redes locais), Site-to-Site VPN, Client VPN e AWS Direct Connect (link dedicado).
- **VPC Flow Logs:** registro do tráfego de rede para análise e segurança.

Arquitetura típica de três camadas: balanceador em sub-redes públicas, aplicação em sub-redes privadas e banco em sub-redes privadas isoladas, tudo replicado em pelo menos duas zonas.

| Security group | Network ACL |
|---|---|
| Nível de instância (interface de rede) | Nível de sub-rede |
| Com estado (stateful) | Sem estado (stateless) |
| Só regras de permissão | Regras de permissão e negação |
| Todas as regras são avaliadas | Regras avaliadas em ordem numérica |

### Route 53, CloudFront e API Gateway

- **Amazon Route 53:** DNS gerenciado e registro de domínios, com políticas de roteamento (simples, ponderado, por latência, por geolocalização, failover com health checks e multivalor).
- **Amazon CloudFront:** CDN global com cache em pontos de presença, HTTPS com certificados do ACM, origens em S3 (com Origin Access Control), ALB ou qualquer servidor HTTP, além de CloudFront Functions e Lambda@Edge para lógica na borda.
- **Amazon API Gateway:** criação, publicação e proteção de APIs. Tipos: REST API (completa: chaves de API, planos de uso, validação, transformação), HTTP API (mais simples, barata e rápida, com autorizadores JWT) e WebSocket API. Integra com Lambda, serviços HTTP e outros serviços da AWS.
- **AWS Global Accelerator:** IPs estáticos globais com roteamento pela rede da AWS.

## Integração de aplicações

| Serviço | Função |
|---|---|
| Amazon SQS | Filas gerenciadas: Standard (entrega pelo menos uma vez, ordem aproximada, vazão praticamente ilimitada) e FIFO (ordem e deduplicação); visibility timeout, DLQ, long polling |
| Amazon SNS | Pub/sub: um tópico entrega mensagens a vários assinantes (SQS, Lambda, HTTP, e-mail, SMS); fan-out com SNS + SQS |
| Amazon EventBridge | Barramento de eventos com regras de roteamento, integração com SaaS, Scheduler (agendamentos) e Pipes |
| AWS Step Functions | Orquestração de fluxos de trabalho em máquinas de estado (padrão e expresso), ideal para sagas |
| Amazon Kinesis | Streaming de dados em tempo real (Data Streams, Data Firehose para entregar em S3, Redshift e OpenSearch) |
| Amazon MSK | Apache Kafka gerenciado |
| Amazon MQ | RabbitMQ e ActiveMQ gerenciados |
| Amazon SES | Envio de e-mails transacionais e em massa |
| AWS AppSync | GraphQL gerenciado com tempo real |

## Observabilidade e governança

- **Amazon CloudWatch:** métricas, logs (CloudWatch Logs com Logs Insights para consultas), alarmes, painéis, eventos, Synthetics (testes sintéticos) e Application Signals.
- **AWS X-Ray:** tracing distribuído (com suporte a OpenTelemetry pelo AWS Distro for OpenTelemetry).
- **AWS CloudTrail:** registro de auditoria de todas as chamadas de API na conta (quem fez o quê, quando e de onde). Deve ficar ativo em todas as regiões e com os logs protegidos.
- **AWS Config:** inventário e histórico de configuração de recursos e regras de conformidade.
- **AWS Systems Manager:** gerenciamento de instâncias (Session Manager, Patch Manager, Run Command) e Parameter Store.
- **AWS Health Dashboard:** eventos que afetam os serviços e a conta.

## Segurança

| Serviço | Função |
|---|---|
| AWS KMS | Criação e gerenciamento de chaves de criptografia, integrado a quase todos os serviços |
| AWS Secrets Manager | Guarda segredos (senhas de banco, chaves de API) com rotação automática |
| SSM Parameter Store | Parâmetros de configuração e segredos simples |
| AWS Certificate Manager (ACM) | Certificados TLS gratuitos para balanceadores, CloudFront e API Gateway |
| AWS WAF | Firewall de aplicação web (regras contra SQL injection, XSS, bots, rate limit) |
| AWS Shield | Proteção contra DDoS (Standard gratuito, Advanced pago) |
| Amazon GuardDuty | Detecção de ameaças a partir de logs (CloudTrail, VPC Flow Logs, DNS) |
| Amazon Inspector | Varredura de vulnerabilidades em EC2, imagens no ECR e Lambda |
| AWS Security Hub | Visão consolidada de achados de segurança e padrões de conformidade |
| Amazon Macie | Descoberta de dados sensíveis no S3 |
| Amazon Cognito | Cadastro, login e federação de usuários para aplicações (user pools e identity pools) |
| IAM Identity Center | Login único para pessoas em várias contas e aplicações |

## Ferramentas de desenvolvimento e infraestrutura como código

- **AWS CloudFormation:** infraestrutura como código em YAML ou JSON, organizada em stacks, com change sets e detecção de desvio (drift).
- **AWS CDK (Cloud Development Kit):** define infraestrutura em TypeScript, Python, Java, C# ou Go, gerando CloudFormation.
- **AWS SAM (Serverless Application Model):** extensão do CloudFormation e CLI para aplicações serverless.
- **AWS CodePipeline, CodeBuild e CodeDeploy:** pipeline de CI/CD, build gerenciado e implantação em EC2, ECS e Lambda.
- **AWS CLI e CloudShell:** linha de comando, também no navegador.
- **Terraform:** a ferramenta de IaC multiplataforma mais usada também na AWS (veja o capítulo de DevOps).

```bash
aws configure sso
aws sts get-caller-identity
aws s3 ls
aws s3 cp relatorio.pdf s3://empresa-relatorios/2026/ --sse aws:kms
aws s3 sync ./site s3://empresa-site-estatico --delete
aws s3 presign s3://empresa-relatorios/2026/relatorio.pdf --expires-in 3600
aws ec2 describe-instances --filters "Name=tag:Ambiente,Values=prod" --query "Reservations[].Instances[].InstanceId"
aws lambda invoke --function-name gerar-relatorio --payload '{"mes": 12}' --cli-binary-format raw-in-base64-out saida.json
aws logs tail /aws/lambda/gerar-relatorio --follow
aws ecr get-login-password --region sa-east-1 | docker login --username AWS --password-stdin 123456789012.dkr.ecr.sa-east-1.amazonaws.com
```

## Inteligência artificial e análise de dados na AWS

- **Amazon Bedrock:** acesso por API a modelos de fundação de vários fornecedores (incluindo Amazon Nova, Llama e Mistral), com bases de conhecimento para RAG, agentes, guardrails e avaliação.
- **Amazon SageMaker AI:** construção, treinamento, ajuste e implantação de modelos de machine learning.
- **Serviços de IA prontos:** Rekognition (imagens e vídeo), Textract (extração de texto e formulários de documentos), Transcribe (fala para texto), Polly (texto para fala), Translate, Comprehend (análise de texto) e Amazon Q (assistente de IA para empresas e desenvolvedores).
- **Análise de dados:** Athena (SQL sobre o S3), Glue (catálogo e ETL), EMR (Spark e Hadoop), Lake Formation (governança de data lake), QuickSight (BI) e Redshift.

## AWS Well-Architected Framework

O AWS Well-Architected Framework reúne boas práticas para projetar e operar sistemas na nuvem, organizadas em seis pilares:

| Pilar | Foco | Exemplos de práticas |
|---|---|---|
| Excelência operacional | Executar e monitorar sistemas e melhorar continuamente | Infraestrutura como código, mudanças pequenas e reversíveis, observabilidade, runbooks, aprender com falhas |
| Segurança | Proteger dados, sistemas e ativos | Identidades com menor privilégio, rastreabilidade, segurança em todas as camadas, criptografia em trânsito e em repouso, preparo para incidentes |
| Confiabilidade | Executar a função corretamente e se recuperar de falhas | Multi-AZ, recuperação automática, escalar horizontalmente, gerenciar mudanças com automação, testar a recuperação |
| Eficiência de desempenho | Usar recursos de forma eficiente conforme a demanda muda | Serviços gerenciados e serverless, experimentar com frequência, escolher o tipo de recurso certo |
| Otimização de custos | Entregar valor de negócio pelo menor custo | Modelo de consumo, medir eficiência, rightsizing, instâncias reservadas e spot, atribuir custos |
| Sustentabilidade | Minimizar o impacto ambiental | Maximizar utilização, usar instâncias mais eficientes (Graviton), reduzir dados desnecessários |

A AWS oferece a ferramenta gratuita AWS Well-Architected Tool para revisar cargas de trabalho e lentes específicas (Serverless, SaaS, IA generativa, dados).

## Modelos de preço

- **Sob demanda (On-Demand):** paga por segundo ou hora, sem compromisso.
- **Savings Plans:** desconto em troca de compromisso de gasto por hora por 1 ou 3 anos (Compute Savings Plans valem para EC2, Fargate e Lambda).
- **Instâncias reservadas:** desconto por compromisso de 1 ou 3 anos com um tipo de instância (também para RDS, ElastiCache, Redshift).
- **Instâncias spot:** capacidade ociosa com grande desconto, que pode ser interrompida com aviso de 2 minutos; ideal para processamento em lote, CI e cargas tolerantes a falhas.
- **Hosts dedicados:** servidores físicos exclusivos, para licenciamento e conformidade.
- **Nível gratuito (Free Tier):** créditos e cotas gratuitas para novos clientes e serviços com uso gratuito contínuo (como certos limites de Lambda e DynamoDB).
- **Transferência de dados:** a entrada na AWS é gratuita; a saída para a internet e entre regiões é cobrada, e transferências entre zonas também têm custo.

## Correspondência entre AWS, Azure e Google Cloud

| Categoria | AWS | Microsoft Azure | Google Cloud |
|---|---|---|---|
| Máquinas virtuais | EC2 | Virtual Machines | Compute Engine |
| Escala automática | Auto Scaling | Virtual Machine Scale Sets | Managed Instance Groups |
| Funções serverless | Lambda | Azure Functions | Cloud Run functions |
| Contêineres serverless | Fargate, App Runner | Container Apps, Container Instances | Cloud Run |
| Kubernetes gerenciado | EKS | AKS | GKE |
| PaaS web | Elastic Beanstalk | App Service | App Engine |
| Armazenamento de objetos | S3 | Blob Storage | Cloud Storage |
| Disco em bloco | EBS | Managed Disks | Persistent Disk |
| Arquivos compartilhados | EFS, FSx | Azure Files | Filestore |
| Relacional gerenciado | RDS, Aurora | Azure SQL Database, Azure Database for PostgreSQL/MySQL | Cloud SQL, AlloyDB, Spanner |
| NoSQL chave-valor/documentos | DynamoDB | Cosmos DB | Firestore, Bigtable |
| Cache | ElastiCache | Azure Cache for Redis / Azure Managed Redis | Memorystore |
| Data warehouse | Redshift | Synapse Analytics, Microsoft Fabric | BigQuery |
| Rede virtual | VPC | Virtual Network (VNet) | VPC |
| Balanceador | ELB (ALB, NLB) | Load Balancer, Application Gateway | Cloud Load Balancing |
| DNS | Route 53 | Azure DNS | Cloud DNS |
| CDN | CloudFront | Azure Front Door, Azure CDN | Cloud CDN |
| API gateway | API Gateway | API Management | Apigee, API Gateway |
| Filas | SQS | Queue Storage, Service Bus | Pub/Sub, Cloud Tasks |
| Pub/sub e eventos | SNS, EventBridge | Service Bus topics, Event Grid | Pub/Sub, Eventarc |
| Streaming | Kinesis, MSK | Event Hubs | Pub/Sub, Managed Service for Apache Kafka |
| Orquestração de fluxos | Step Functions | Logic Apps, Durable Functions | Workflows |
| Identidade e acesso | IAM, IAM Identity Center | Microsoft Entra ID, Azure RBAC | Cloud IAM |
| Segredos | Secrets Manager | Key Vault | Secret Manager |
| Chaves de criptografia | KMS | Key Vault | Cloud KMS |
| Monitoramento | CloudWatch, X-Ray | Azure Monitor, Application Insights | Cloud Monitoring, Cloud Logging, Cloud Trace |
| Auditoria | CloudTrail | Activity Log | Cloud Audit Logs |
| IaC nativa | CloudFormation, CDK | ARM Templates, Bicep | Infrastructure Manager (Terraform) |
| IA generativa | Bedrock | Microsoft Foundry (antes Azure AI Foundry), Azure OpenAI | Vertex AI |
| Registro de contêineres | ECR | Azure Container Registry | Artifact Registry |

## Certificações AWS

As certificações da AWS são organizadas em níveis: Foundational (Cloud Practitioner e AI Practitioner), Associate (Solutions Architect, Developer, SysOps Administrator, Data Engineer, Machine Learning Engineer), Professional (Solutions Architect Professional e DevOps Engineer Professional) e Specialty (Security, Advanced Networking, entre outras). Microsoft (AZ-900, AZ-104, AZ-204, AZ-305) e Google Cloud (Cloud Digital Leader, Associate Cloud Engineer, Professional Cloud Architect) têm trilhas equivalentes.

## Perguntas frequentes sobre AWS

### Qual a diferença entre security group e NACL?

O security group é um firewall com estado, aplicado à interface de rede de cada recurso, só com regras de permissão; o tráfego de resposta é liberado automaticamente. A NACL é um firewall sem estado aplicado à sub-rede inteira, com regras de permissão e negação avaliadas em ordem; é preciso liberar o tráfego de resposta (portas efêmeras) explicitamente.

### Qual a diferença entre EC2 e Lambda?

O EC2 oferece máquinas virtuais que ficam ligadas e cobram por tempo ligado, com controle total do sistema. O Lambda executa funções sob demanda, cobrando por invocação e duração, escala automaticamente e não exige gerenciar servidores, mas tem limite de 15 minutos por execução e cold start.

### Qual a diferença entre SQS e SNS?

O SQS é uma fila: as mensagens ficam guardadas até um consumidor processá-las, e cada mensagem é processada por um consumidor. O SNS é pub/sub: cada mensagem publicada em um tópico é enviada imediatamente a todos os assinantes. É comum combinar os dois (fan-out): o SNS distribui para várias filas SQS.

### Qual a diferença entre RDS Multi-AZ e réplica de leitura?

Multi-AZ é para alta disponibilidade: uma cópia síncrona em outra zona assume automaticamente se o primário falhar, e normalmente não atende leituras. A réplica de leitura é assíncrona e serve para distribuir consultas de leitura e escalar o banco; pode ser promovida manualmente.

### Como dar acesso a um arquivo privado do S3 por tempo limitado?

Gere uma URL pré-assinada (presigned URL) com o SDK ou a CLI (`aws s3 presign`). Ela permite baixar ou enviar aquele objeto específico por um tempo determinado, sem tornar o bucket público e sem compartilhar credenciais.

### Onde guardar senhas e chaves de API na AWS?

No AWS Secrets Manager, que criptografa com KMS, controla o acesso por IAM e faz rotação automática, ou no SSM Parameter Store para configurações e segredos mais simples. Nunca guarde segredos no código, em variáveis de ambiente versionadas ou em imagens de contêiner.

### Quais são os pilares do AWS Well-Architected Framework?

São seis: excelência operacional, segurança, confiabilidade, eficiência de desempenho, otimização de custos e sustentabilidade.

### O que é uma zona de disponibilidade?

É um ou mais datacenters isolados dentro de uma região da AWS, com energia, refrigeração e rede independentes, ligados às outras zonas da região por rede de baixa latência. Distribuir recursos entre zonas protege a aplicação contra a falha de um datacenter.
