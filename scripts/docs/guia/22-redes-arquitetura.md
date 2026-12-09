# Redes, protocolos e design de sistemas
> O que todo desenvolvedor precisa saber de redes (modelos OSI e TCP/IP, IP, DNS, TCP, UDP, TLS, proxies e CDN) e os blocos usados para projetar sistemas escaláveis: cache, balanceamento, filas, particionamento e estimativas de capacidade.

## Modelos de camadas

### Modelo OSI

O modelo OSI (Open Systems Interconnection) descreve a comunicação em rede em sete camadas, usadas como referência conceitual:

| Camada | Nome | Função | Exemplos |
|---|---|---|---|
| 7 | Aplicação | Serviços para as aplicações | HTTP, DNS, SMTP, FTP, SSH, gRPC |
| 6 | Apresentação | Formato, codificação e criptografia | TLS, JSON, UTF-8 |
| 5 | Sessão | Controle de sessões | Sessões TLS, RPC |
| 4 | Transporte | Comunicação fim a fim entre processos (portas) | TCP, UDP, QUIC |
| 3 | Rede | Endereçamento e roteamento entre redes | IP, ICMP, roteadores |
| 2 | Enlace | Transmissão no mesmo segmento de rede | Ethernet, Wi-Fi, endereços MAC, switches |
| 1 | Física | Sinais e meios físicos | Cabos, fibra, rádio |

### Modelo TCP/IP

O modelo TCP/IP, usado na prática na internet, tem quatro camadas: aplicação (OSI 5 a 7), transporte (TCP, UDP), internet (IP) e acesso à rede (enlace e física). Balanceadores "de camada 4" decidem por IP e porta; balanceadores "de camada 7" entendem HTTP (caminho, cabeçalhos, cookies).

## Endereçamento IP

O IPv4 usa endereços de 32 bits (`192.168.0.10`), cerca de 4,3 bilhões, já esgotados; o IPv6 usa 128 bits (`2001:db8::1`). A notação CIDR indica quantos bits formam a rede: `10.0.0.0/16` tem 65.536 endereços e `10.0.1.0/24` tem 256. Faixas privadas (RFC 1918), que não são roteadas na internet: `10.0.0.0/8`, `172.16.0.0/12` e `192.168.0.0/16`. `127.0.0.1` é o loopback (a própria máquina, `localhost`). O NAT (Network Address Translation) permite que várias máquinas privadas saiam para a internet com um IP público. Portas identificam processos: de 0 a 1023 são bem conhecidas (22 SSH, 25 SMTP, 53 DNS, 80 HTTP, 443 HTTPS), e portas comuns de serviços incluem 3306 (MySQL), 5432 (PostgreSQL), 1433 (SQL Server), 6379 (Redis), 27017 (MongoDB), 5672 (RabbitMQ), 9092 (Kafka) e 9200 (Elasticsearch).

## DNS

O DNS (Domain Name System) traduz nomes (`api.exemplo.com`) em endereços IP. A resolução passa pelo cache local, pelo resolvedor recursivo (do provedor, 1.1.1.1, 8.8.8.8), pelos servidores raiz, pelos servidores do domínio de topo (`.com`, `.br`) e pelos servidores autoritativos do domínio. Cada registro tem um TTL (tempo em cache).

| Registro | Função |
|---|---|
| A / AAAA | Nome para endereço IPv4 / IPv6 |
| CNAME | Apelido para outro nome |
| MX | Servidores de e-mail do domínio |
| TXT | Texto livre: verificações de domínio, SPF, DKIM, DMARC |
| NS | Servidores autoritativos do domínio |
| SOA | Informações de autoridade da zona |
| SRV | Localização de serviços (host e porta) |
| CAA | Quais autoridades podem emitir certificados para o domínio |
| ALIAS / ANAME | Apelido no topo do domínio (recurso de provedores como Route 53) |

Ferramentas de diagnóstico: `dig`, `nslookup`, `host` e `Resolve-DnsName` no PowerShell. Mudanças de DNS demoram até o TTL antigo expirar; reduza o TTL antes de migrações.

## TCP, UDP e QUIC

| TCP | UDP |
|---|---|
| Orientado a conexão (aperto de mão de três vias: SYN, SYN-ACK, ACK) | Sem conexão |
| Entrega confiável e em ordem, com retransmissão | Sem garantia de entrega ou ordem |
| Controle de fluxo e de congestionamento | Sem controle; o aplicativo decide |
| Mais latência inicial | Menor sobrecarga e latência |
| HTTP/1.1, HTTP/2, bancos de dados, SSH, e-mail | DNS, vídeo e voz em tempo real, jogos, QUIC |

QUIC é um protocolo de transporte sobre UDP, criado pelo Google e padronizado pela IETF, que integra TLS 1.3, multiplexa fluxos sem bloqueio de cabeça de fila e estabelece conexões em menos idas e voltas; é a base do HTTP/3.

## TLS e HTTPS

TLS (Transport Layer Security), sucessor do SSL, protege a comunicação com confidencialidade, integridade e autenticação do servidor (e, no mTLS, também do cliente). No aperto de mão (handshake), cliente e servidor combinam a versão e as cifras, o servidor apresenta o certificado, e os dois derivam chaves de sessão com troca de chaves efêmera (ECDHE), que garante sigilo futuro (forward secrecy). O TLS 1.3 simplificou o handshake (uma ida e volta, ou zero com retomada) e removeu algoritmos fracos. SNI (Server Name Indication) permite vários certificados no mesmo IP. A terminação TLS costuma acontecer no balanceador, proxy reverso ou CDN.

## O que acontece ao digitar um endereço no navegador

1. O navegador interpreta a URL e verifica caches (inclusive HSTS).
2. O DNS resolve o nome para um IP.
3. É aberta uma conexão TCP (ou QUIC) com o servidor, normalmente na porta 443.
4. O handshake TLS autentica o servidor e estabelece as chaves.
5. O navegador envia a requisição HTTP (método, caminho, cabeçalhos, cookies).
6. A requisição pode passar por CDN, balanceador, proxy reverso e API gateway até chegar à aplicação, que consulta cache e banco de dados.
7. A resposta HTTP volta com status, cabeçalhos e corpo (HTML).
8. O navegador analisa o HTML, monta o DOM, baixa CSS, JavaScript, imagens e fontes, monta o CSSOM, calcula o layout, pinta e compõe a página, e executa o JavaScript.

## Proxies, balanceadores e CDN

- **Proxy direto (forward proxy):** intermediário que age em nome dos clientes para sair para a internet (filtro corporativo, anonimato).
- **Proxy reverso:** intermediário à frente dos servidores, recebendo as requisições em nome deles: terminação TLS, roteamento, compressão, cache, limites e proteção. NGINX, HAProxy, Envoy, Traefik e Caddy.
- **Balanceador de carga:** distribui requisições entre servidores. Algoritmos: round robin, round robin ponderado, menos conexões, hash por IP ou chave (afinidade), menor tempo de resposta. Usa health checks para retirar servidores com problema. Sessões "grudadas" (sticky sessions) prendem o usuário a um servidor, mas atrapalham a escala; prefira aplicações sem estado.
- **CDN (Content Delivery Network):** rede de servidores de borda espalhados pelo mundo que guardam em cache conteúdo estático (e às vezes dinâmico) perto dos usuários, reduzindo latência e carga na origem, além de absorver ataques DDoS. Exemplos: CloudFront, Cloudflare, Akamai, Fastly, Azure Front Door.
- **WAF (Web Application Firewall):** filtra requisições maliciosas na camada de aplicação.

## Design de sistemas escaláveis

### Como abordar um problema de design de sistemas

1. Esclarecer requisitos funcionais (o que o sistema faz) e não funcionais (escala, latência, disponibilidade, consistência, segurança, custo).
2. Estimar a capacidade: usuários ativos, requisições por segundo, volume de dados e crescimento.
3. Definir a API e o modelo de dados.
4. Desenhar a arquitetura de alto nível: clientes, balanceador, serviços, cache, banco, filas, armazenamento de objetos, CDN.
5. Aprofundar os componentes críticos: particionamento, replicação, consistência, índices, cache.
6. Identificar gargalos e pontos únicos de falha e discutir trade-offs.
7. Planejar observabilidade, segurança e evolução.

### Estimativas rápidas de capacidade

Um dia tem 86.400 segundos; para estimativas, use cerca de 100.000. Um milhão de requisições por dia dá cerca de 12 por segundo em média; o pico costuma ser de 2 a 10 vezes a média. Um sistema com 10 milhões de usuários ativos por dia, cada um fazendo 20 requisições, recebe 200 milhões de requisições por dia, cerca de 2.300 por segundo em média. Ordens de grandeza de latência úteis: acesso à memória RAM leva cerca de 100 nanossegundos; ler 1 MB sequencial da memória, dezenas de microssegundos; uma leitura aleatória em SSD, cerca de 100 microssegundos; uma ida e volta dentro do mesmo datacenter, cerca de 0,5 milissegundo; uma ida e volta entre continentes, de 100 a 200 milissegundos. Por isso cache em memória e proximidade geográfica fazem tanta diferença.

### Blocos de construção

- **Cache em várias camadas:** navegador, CDN, proxy reverso, cache da aplicação (em memória ou Redis) e cache do banco. Defina TTL e estratégia de invalidação.
- **Replicação de leitura:** réplicas do banco para consultas, mantendo as escritas no primário.
- **Particionamento (sharding):** dividir dados por chave para escalar escritas e armazenamento. Hash consistente (consistent hashing) distribui chaves entre nós de modo que adicionar ou remover um nó mova só uma fração das chaves; é usado em caches distribuídos, Cassandra e DynamoDB.
- **Filas e processamento assíncrono:** para tarefas demoradas (envio de e-mails, geração de relatórios, processamento de imagens, indexação de documentos), responda rápido ao usuário e processe em workers.
- **Armazenamento de objetos e CDN:** arquivos e mídias fora do banco e do servidor de aplicação.
- **Busca:** um índice de busca (Elasticsearch, OpenSearch) alimentado por eventos ou CDC.
- **Limitação de taxa e backpressure:** proteger o sistema de sobrecarga.
- **Identificadores únicos distribuídos:** UUID v4 (aleatório), UUID v7 e ULID (ordenáveis por tempo, melhores para índices de banco) e Snowflake IDs (formato do Twitter com carimbo de tempo, máquina e sequência).
- **Idempotência e reprocessamento** em todas as operações que podem ser repetidas.

### Exemplos clássicos

- **Encurtador de URLs:** gerar um código curto único (codificação Base62 de um contador ou hash), guardar o mapeamento em um banco chave-valor, servir redirecionamentos 301 ou 302 com cache agressivo e contar cliques de forma assíncrona.
- **Feed de rede social:** distribuição na escrita (fan-out on write, copiar o post para a linha do tempo de cada seguidor, ótimo para leitura) ou na leitura (montar a linha do tempo ao abrir, melhor para contas com milhões de seguidores), normalmente um híbrido.
- **Chat em tempo real:** conexões WebSocket mantidas por servidores de conexão, um barramento pub/sub para entregar mensagens entre servidores, armazenamento de mensagens particionado por conversa e confirmações de entrega e leitura.
- **Sistema de perguntas e respostas com RAG, como o Nexo:** ingestão assíncrona de documentos (extração de texto, divisão em trechos, embeddings), banco vetorial com busca híbrida, cache de respostas, chamadas ao modelo de linguagem com limites de tempo e custo e citação das fontes.

## Perguntas frequentes sobre redes e design de sistemas

### Qual a diferença entre TCP e UDP?

O TCP estabelece conexão e garante entrega confiável e ordenada, com retransmissões e controle de congestionamento, ao custo de mais latência. O UDP envia datagramas sem conexão e sem garantias, com menos sobrecarga, sendo usado em DNS, streaming em tempo real, jogos e como base do QUIC.

### O que é um proxy reverso?

É um servidor que fica na frente dos servidores de aplicação e recebe as requisições dos clientes em nome deles, cuidando de HTTPS, roteamento, balanceamento, cache, compressão e proteção. NGINX, Traefik, Caddy, HAProxy e Envoy são exemplos.

### O que é uma CDN?

É uma rede de servidores distribuídos geograficamente que guarda cópias de conteúdo perto dos usuários, reduzindo a latência e a carga na origem e ajudando a absorver picos e ataques.

### O que é CIDR?

É a notação que indica o tamanho de uma rede IP pelo número de bits fixos do prefixo: `/24` tem 256 endereços, `/16` tem 65.536 e `/32` é um único endereço. É usada para definir VPCs, sub-redes e regras de firewall.

### Qual a diferença entre balanceador de camada 4 e de camada 7?

O balanceador de camada 4 distribui conexões olhando apenas IP e porta (TCP ou UDP), com altíssimo desempenho. O de camada 7 entende o protocolo de aplicação (HTTP) e pode rotear por caminho, domínio, cabeçalhos e cookies, além de terminar TLS e aplicar regras de WAF.
