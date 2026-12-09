# Docker e Docker Compose
> Contêineres, imagens, Dockerfile, multi-stage build, volumes, redes, comandos essenciais, boas práticas de segurança e a orquestração local de vários serviços com Docker Compose.

## Contêineres

Um contêiner é um processo (ou grupo de processos) isolado que roda com seu próprio sistema de arquivos, rede e limites de recursos, compartilhando o kernel do sistema operacional hospedeiro. O contêiner empacota a aplicação com todas as dependências (bibliotecas, runtime, configuração), o que garante que ela rode igual no computador do desenvolvedor, no CI e em produção, resolvendo o clássico "na minha máquina funciona".

### Contêiner versus máquina virtual

| Aspecto | Máquina virtual | Contêiner |
|---|---|---|
| Virtualiza | O hardware, por meio de um hipervisor | O sistema operacional |
| Sistema operacional | Cada VM tem um SO completo | Compartilha o kernel do hospedeiro |
| Tamanho | Gigabytes | Megabytes |
| Tempo de inicialização | Minutos | Segundos ou menos |
| Isolamento | Forte (hardware virtual) | Bom, mas compartilha o kernel |
| Densidade | Dezenas por servidor | Centenas por servidor |

Contêineres Linux usam recursos do kernel: namespaces (isolam o que o processo enxerga: processos, rede, pontos de montagem, usuários, hostname, IPC), cgroups (limitam e contabilizam CPU, memória e I/O) e sistemas de arquivos em camadas (OverlayFS). No Windows e no macOS, o Docker Desktop roda os contêineres Linux dentro de uma máquina virtual leve (no Windows, pelo WSL 2).

### O que é o Docker

Docker é a plataforma que popularizou os contêineres a partir de 2013, com uma experiência simples de construir, distribuir e executar imagens. Componentes: Docker Engine (o daemon `dockerd`), Docker CLI (`docker`), containerd e runc (runtimes de baixo nível, padronizados pela OCI, Open Container Initiative), BuildKit (motor de build), Docker Desktop (aplicação para Windows, macOS e Linux, com licença paga para empresas acima de certo porte) e Docker Hub (registro público de imagens). Alternativas compatíveis: Podman (sem daemon e sem root, da Red Hat), nerdctl com containerd, Rancher Desktop, OrbStack e Colima.

## Imagens, contêineres e registros

- **Imagem:** modelo somente leitura com o sistema de arquivos e os metadados para executar a aplicação, formado por camadas empilhadas. Cada instrução do Dockerfile que altera arquivos gera uma camada, e camadas iguais são compartilhadas e reaproveitadas do cache.
- **Contêiner:** instância em execução de uma imagem, com uma camada gravável por cima. Ao remover o contêiner, essa camada se perde; dados que devem persistir ficam em volumes.
- **Registro (registry):** servidor que armazena e distribui imagens: Docker Hub, GitHub Container Registry (`ghcr.io`), Amazon ECR, Azure Container Registry, Google Artifact Registry, GitLab Container Registry, Harbor.
- **Tag:** nome de versão da imagem (`postgres:17`, `minha-api:1.4.2`). A tag `latest` é só o padrão quando nenhuma é informada e não significa "mais recente"; não use `latest` em produção.
- **Digest:** identificador imutável do conteúdo (`sha256:...`), que garante exatamente a mesma imagem.

## Dockerfile

O Dockerfile é o arquivo de texto com as instruções para construir uma imagem.

| Instrução | Função |
|---|---|
| `FROM` | Define a imagem base (obrigatória, normalmente a primeira) |
| `WORKDIR` | Define o diretório de trabalho |
| `COPY` | Copia arquivos do contexto de build para a imagem |
| `ADD` | Como `COPY`, mas também extrai arquivos `.tar` e baixa URLs; prefira `COPY` |
| `RUN` | Executa um comando durante o build, criando uma camada |
| `ENV` | Define variáveis de ambiente na imagem |
| `ARG` | Define variáveis disponíveis só durante o build |
| `EXPOSE` | Documenta a porta em que a aplicação escuta (não publica a porta) |
| `USER` | Define o usuário que executa os comandos seguintes e o contêiner |
| `CMD` | Comando padrão ao iniciar o contêiner (pode ser substituído no `docker run`) |
| `ENTRYPOINT` | Executável principal do contêiner; `CMD` vira seus argumentos padrão |
| `HEALTHCHECK` | Comando para verificar se o contêiner está saudável |
| `VOLUME` | Declara um ponto de montagem para dados persistentes |
| `LABEL` | Metadados (versão, autor, repositório) |
| `SHELL`, `STOPSIGNAL`, `ONBUILD` | Shell padrão, sinal de parada e gatilhos para imagens derivadas |

`CMD` e `ENTRYPOINT` devem usar a forma exec (lista JSON, como `["node", "server.js"]`), para que o processo receba os sinais do sistema (SIGTERM) e encerre de forma graciosa. A forma shell (`CMD node server.js`) roda dentro de `/bin/sh -c` e o processo principal não recebe os sinais.

### Multi-stage build

O multi-stage build usa vários `FROM` no mesmo Dockerfile: um estágio com as ferramentas de build compila a aplicação e o estágio final copia só o resultado para uma imagem mínima. Isso reduz muito o tamanho e a superfície de ataque.

```dockerfile
FROM node:22-alpine AS dependencias
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci

FROM node:22-alpine AS build
WORKDIR /app
COPY --from=dependencias /app/node_modules ./node_modules
COPY . .
RUN npm run build && npm prune --omit=dev

FROM node:22-alpine AS final
ENV NODE_ENV=production
WORKDIR /app
RUN addgroup -S app && adduser -S app -G app
COPY --from=build --chown=app:app /app/dist ./dist
COPY --from=build --chown=app:app /app/node_modules ./node_modules
COPY --from=build --chown=app:app /app/package.json ./
USER app
EXPOSE 3000
HEALTHCHECK --interval=30s --timeout=3s --retries=3 CMD wget -qO- http://localhost:3000/saude || exit 1
CMD ["node", "dist/server.js"]
```

```dockerfile Dockerfile (Python)
FROM python:3.13-slim AS build
WORKDIR /app
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"
COPY requirements.txt .
RUN --mount=type=cache,target=/root/.cache/pip pip install -r requirements.txt
COPY . .

FROM python:3.13-slim
RUN useradd --create-home --uid 10001 app
WORKDIR /app
COPY --from=build /opt/venv /opt/venv
COPY --from=build --chown=app:app /app /app
ENV PATH="/opt/venv/bin:$PATH" PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
USER app
EXPOSE 8000
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Cache de camadas

O Docker reaproveita do cache cada camada cujo comando e arquivos de entrada não mudaram; a partir da primeira camada alterada, todas as seguintes são refeitas. Por isso copie primeiro os arquivos de dependências (`package.json` e lock, `requirements.txt`, `pom.xml`, `go.mod`), instale as dependências e só depois copie o restante do código: alterações no código não invalidam a instalação das dependências. O BuildKit oferece cache montado (`RUN --mount=type=cache,target=/root/.cache/pip pip install ...`), segredos de build (`RUN --mount=type=secret,id=npmrc`) que não ficam gravados na imagem, e builds para várias arquiteturas com `docker buildx build --platform linux/amd64,linux/arm64`.

### .dockerignore

O arquivo `.dockerignore` exclui arquivos do contexto de build, deixando o build mais rápido e evitando vazar segredos para a imagem. Itens comuns: `.git`, `node_modules`, `.venv`, `__pycache__`, `dist`, `build`, `.env`, `*.log`, `coverage`, arquivos de IDE e o próprio `Dockerfile` quando não é necessário.

## Comandos essenciais do Docker

| Comando | O que faz |
|---|---|
| `docker build -t minha-api:1.0 .` | Constrói uma imagem a partir do Dockerfile da pasta atual |
| `docker images` / `docker image ls` | Lista imagens locais |
| `docker run -d --name api -p 8080:3000 minha-api:1.0` | Cria e inicia um contêiner em segundo plano, publicando a porta 3000 do contêiner na 8080 do host |
| `docker run --rm -it ubuntu bash` | Contêiner interativo removido ao sair |
| `docker ps` / `docker ps -a` | Lista contêineres em execução / todos |
| `docker logs -f api` | Acompanha os logs |
| `docker exec -it api sh` | Abre um terminal dentro do contêiner em execução |
| `docker stop api` / `docker start api` / `docker restart api` | Para, inicia e reinicia |
| `docker rm api` / `docker rmi minha-api:1.0` | Remove contêiner / imagem |
| `docker inspect api` | Mostra detalhes em JSON (rede, montagens, variáveis) |
| `docker stats` | Uso de CPU e memória em tempo real |
| `docker cp api:/app/log.txt .` | Copia arquivos entre contêiner e host |
| `docker tag minha-api:1.0 ghcr.io/org/minha-api:1.0` | Cria outro nome para a imagem |
| `docker login` / `docker push` / `docker pull` | Autentica, envia e baixa imagens do registro |
| `docker volume ls` / `docker network ls` | Lista volumes e redes |
| `docker system df` / `docker system prune` | Espaço usado / limpa o que não está em uso |
| `docker scout cves minha-api:1.0` | Lista vulnerabilidades conhecidas da imagem |

Opções úteis do `docker run`: `-e VAR=valor` e `--env-file .env` (variáveis), `-v` ou `--mount` (volumes), `--network` (rede), `--restart unless-stopped` (política de reinício), `--memory 512m` e `--cpus 1.5` (limites), `--read-only` (sistema de arquivos somente leitura), `--user` (usuário), `--cap-drop ALL` (remove capacidades do kernel).

## Armazenamento: volumes e bind mounts

- **Volume nomeado:** gerenciado pelo Docker (`docker volume create dados-pg`, `-v dados-pg:/var/lib/postgresql/data`). É a forma recomendada de persistir dados de bancos e aplicações.
- **Bind mount:** monta uma pasta do host no contêiner (`-v ./src:/app/src`). Útil em desenvolvimento para editar o código e ver a mudança sem rebuild; depende da estrutura de pastas do host.
- **tmpfs:** montagem em memória, apagada ao parar o contêiner, para dados temporários sensíveis.

## Redes no Docker

| Driver | Comportamento |
|---|---|
| `bridge` | Padrão: rede privada no host; publique portas com `-p` para acesso externo |
| Rede bridge definida pelo usuário | Igual à bridge, mas com DNS interno: os contêineres se encontram pelo nome |
| `host` | O contêiner usa a rede do host diretamente, sem isolamento de rede |
| `none` | Sem rede |
| `overlay` | Rede entre vários hosts (Docker Swarm) |
| `macvlan` | O contêiner recebe um endereço MAC próprio na rede física |

Dentro de uma rede definida pelo usuário (como a criada pelo Docker Compose), um contêiner acessa outro pelo nome do serviço: a API conecta ao banco em `postgres:5432`, não em `localhost`. Dentro de um contêiner, `localhost` é o próprio contêiner. Para acessar um serviço do host a partir do contêiner no Docker Desktop, use `host.docker.internal`.

## Boas práticas e segurança de imagens

1. Use imagens base oficiais e mínimas (`-slim`, `-alpine`, distroless, Chainguard, `scratch` para binários estáticos de Go e Rust) e fixe a versão (ou o digest).
2. Use multi-stage build para não levar compiladores e ferramentas para a imagem final.
3. Execute como usuário não root (`USER`), com sistema de arquivos somente leitura quando possível.
4. Um processo principal por contêiner; para tarefas auxiliares, use outros contêineres.
5. Não guarde segredos na imagem (nem em `ENV`, nem em camadas intermediárias): injete em tempo de execução com variáveis de ambiente vindas de um cofre, secrets do orquestrador ou arquivos montados.
6. Ordene as instruções para aproveitar o cache e junte comandos `RUN` relacionados, limpando caches do gerenciador de pacotes na mesma camada (`apt-get install -y --no-install-recommends ... && rm -rf /var/lib/apt/lists/*`).
7. Varra vulnerabilidades no CI (Trivy, Grype, Docker Scout, Snyk) e reconstrua as imagens periodicamente para receber correções da base.
8. Gere SBOM (lista de componentes) e assine imagens (Cosign, Sigstore) para garantir a procedência.
9. Configure `HEALTHCHECK` e encerramento gracioso (tratar SIGTERM).
10. Escreva logs na saída padrão (stdout e stderr), não em arquivos dentro do contêiner.
11. Valide o Dockerfile com o linter Hadolint.

## Docker Compose

Docker Compose define e executa aplicações com vários contêineres a partir de um arquivo YAML (`compose.yaml`, ou o nome antigo `docker-compose.yml`). É ideal para ambientes de desenvolvimento, testes de integração, demonstrações e implantações simples em um único servidor. A versão atual é o Compose V2, integrado à CLI como `docker compose` (com espaço); o comando antigo `docker-compose` (com hífen, V1) foi descontinuado. O arquivo segue a Compose Specification, e o campo `version:` no topo é obsoleto e ignorado.

### Exemplo completo de compose.yaml

```yaml
name: loja

services:
  api:
    build:
      context: ./api
      target: final
    image: ghcr.io/empresa/loja-api:${VERSAO:-dev}
    ports:
      - "8080:3000"
    environment:
      DATABASE_URL: postgresql://loja:${POSTGRES_PASSWORD}@postgres:5432/loja
      REDIS_URL: redis://redis:6379/0
      NODE_ENV: production
    depends_on:
      postgres:
        condition: service_healthy
      redis:
        condition: service_started
    restart: unless-stopped
    deploy:
      resources:
        limits:
          cpus: "1.0"
          memory: 512M
    networks: [interna, publica]

  postgres:
    image: postgres:17-alpine
    environment:
      POSTGRES_DB: loja
      POSTGRES_USER: loja
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD:?defina POSTGRES_PASSWORD no .env}
    volumes:
      - dados-postgres:/var/lib/postgresql/data
      - ./db/init:/docker-entrypoint-initdb.d:ro
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U loja -d loja"]
      interval: 5s
      timeout: 3s
      retries: 10
    networks: [interna]

  redis:
    image: redis:7-alpine
    command: ["redis-server", "--appendonly", "yes"]
    volumes:
      - dados-redis:/data
    networks: [interna]

  web:
    build: ./web
    ports:
      - "80:80"
    depends_on: [api]
    networks: [publica]

  adminer:
    image: adminer
    ports:
      - "8081:8080"
    profiles: [ferramentas]
    networks: [interna]

volumes:
  dados-postgres:
  dados-redis:

networks:
  interna:
  publica:
```

### Elementos do arquivo Compose

- `services`: cada contêiner da aplicação, com `image` ou `build`, `ports`, `environment` ou `env_file`, `volumes`, `depends_on`, `command`, `entrypoint`, `healthcheck`, `restart`, `networks`, `deploy` (recursos e réplicas), `profiles` e `secrets`.
- `depends_on` com `condition: service_healthy` espera o healthcheck do serviço dependente passar antes de iniciar; sem condição, só garante a ordem de inicialização, não que o serviço esteja pronto.
- Variáveis `${VAR}` são lidas do ambiente e do arquivo `.env` na pasta do projeto; `${VAR:-padrao}` define um valor padrão e `${VAR:?mensagem}` exige a variável. O `.env` não deve ir para o Git; versione um `.env.example`.
- `profiles` ativa serviços opcionais só quando pedido (`docker compose --profile ferramentas up`).
- `volumes` e `networks` no nível superior declaram volumes nomeados e redes.
- Arquivos de sobreposição: `compose.override.yaml` é aplicado automaticamente em desenvolvimento; outros são combinados com `-f compose.yaml -f compose.prod.yaml`.
- `include` e `extends` reaproveitam definições de outros arquivos.
- `develop.watch` sincroniza arquivos e reconstrói serviços automaticamente durante o desenvolvimento (`docker compose watch`).

### Comandos do Docker Compose

| Comando | O que faz |
|---|---|
| `docker compose up -d` | Cria e inicia todos os serviços em segundo plano |
| `docker compose up -d --build` | Reconstrói as imagens antes de iniciar |
| `docker compose down` | Para e remove contêineres e redes (os volumes ficam) |
| `docker compose down -v` | Remove também os volumes (apaga os dados) |
| `docker compose ps` | Lista os serviços e o estado |
| `docker compose logs -f api` | Acompanha os logs de um serviço |
| `docker compose exec postgres psql -U loja` | Executa um comando em um serviço em execução |
| `docker compose run --rm api npm test` | Executa um comando em um contêiner novo e temporário |
| `docker compose build` / `pull` / `push` | Constrói, baixa ou envia imagens |
| `docker compose restart api` | Reinicia um serviço |
| `docker compose config` | Mostra o arquivo final resolvido (útil para conferir variáveis) |
| `docker compose up -d --scale worker=3` | Executa várias réplicas de um serviço |
| `docker compose watch` | Sincroniza alterações de código automaticamente |

### Docker Compose em produção

O Compose funciona bem para produção em um único servidor (pequenas aplicações, ferramentas internas), com `restart: unless-stopped`, volumes com backup, um proxy reverso com HTTPS (Traefik, Caddy ou NGINX) e atualizações por `docker compose pull && docker compose up -d`. Para alta disponibilidade em vários servidores, escala automática e atualizações sem indisponibilidade, use um orquestrador: Kubernetes, Amazon ECS, Docker Swarm (mais simples, com suporte a arquivos Compose por `docker stack deploy`) ou Nomad.

## Perguntas frequentes sobre Docker

### Qual a diferença entre imagem e contêiner?

A imagem é o modelo imutável, como uma classe ou um instalador. O contêiner é a instância em execução criada a partir da imagem, como um objeto. Uma mesma imagem pode gerar vários contêineres.

### Qual a diferença entre CMD e ENTRYPOINT?

`ENTRYPOINT` define o executável principal, que normalmente não muda. `CMD` define o comando padrão ou os argumentos padrão do `ENTRYPOINT` e pode ser substituído facilmente no `docker run`. Usados juntos: `ENTRYPOINT ["python", "app.py"]` e `CMD ["--porta", "8000"]`.

### Qual a diferença entre COPY e ADD?

Os dois copiam arquivos para a imagem. `ADD` também descompacta arquivos `.tar` locais e baixa URLs remotas. Use `COPY` por ser explícito e previsível, e `ADD` apenas quando precisar extrair um arquivo compactado.

### Como persistir os dados de um banco em contêiner?

Monte um volume nomeado no diretório de dados do banco (por exemplo, `-v dados-pg:/var/lib/postgresql/data` no PostgreSQL). Os dados ficam no volume e sobrevivem à remoção e recriação do contêiner. `docker compose down -v` apaga os volumes, então use com cuidado.

### Por que a API não conecta ao banco em localhost dentro do Docker?

Porque, dentro de um contêiner, `localhost` é o próprio contêiner. Na mesma rede do Docker Compose, use o nome do serviço como host (`postgres:5432`). Para acessar um serviço que roda no computador hospedeiro, use `host.docker.internal` no Docker Desktop.

### O que é multi-stage build?

É um Dockerfile com vários estágios `FROM`: os primeiros têm as ferramentas para compilar ou instalar dependências e o último copia apenas o necessário para executar. O resultado é uma imagem final menor, mais rápida de distribuir e mais segura.

### Qual a diferença entre docker compose e docker-compose?

`docker compose` (com espaço) é o Compose V2, integrado à CLI do Docker como plugin, e é a versão atual. `docker-compose` (com hífen) é o Compose V1, um programa separado em Python que foi descontinuado.

### Docker ou Kubernetes?

Docker constrói e executa contêineres e, com o Compose, orquestra vários contêineres em um único host. Kubernetes orquestra contêineres em um cluster de várias máquinas, com escala automática, autorrecuperação, atualizações progressivas e descoberta de serviços. Eles se complementam: as imagens construídas com Docker rodam no Kubernetes.
