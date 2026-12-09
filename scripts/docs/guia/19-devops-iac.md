# DevOps, Git, CI/CD e infraestrutura como código
> Cultura DevOps, Git e fluxos de trabalho, versionamento semântico, pipelines de integração e entrega contínuas com GitHub Actions, e infraestrutura como código com Terraform, OpenTofu, Ansible, Pulumi e CloudFormation.

## Cultura DevOps

DevOps é um conjunto de práticas, ferramentas e cultura que aproxima desenvolvimento (Dev) e operações (Ops) para entregar software com mais frequência e confiabilidade. Princípios: responsabilidade compartilhada pelo software em produção ("você constrói, você opera"), automação de build, testes, implantação e infraestrutura, entregas pequenas e frequentes, feedback rápido por monitoramento, e aprendizado contínuo com falhas (post-mortems sem culpados). O acrônimo CALMS resume os pilares: Culture, Automation, Lean, Measurement, Sharing.

### Métricas DORA

As métricas DORA (DevOps Research and Assessment) medem o desempenho da entrega de software:

| Métrica | O que mede |
|---|---|
| Frequência de implantação | Com que frequência o código vai para produção |
| Tempo de espera para mudanças (lead time) | Tempo entre o commit e a mudança rodando em produção |
| Taxa de falha de mudanças | Porcentagem de implantações que causam falha em produção |
| Tempo de recuperação de implantações com falha | Quanto tempo leva para restaurar o serviço após uma falha |

As duas primeiras medem velocidade e as duas últimas estabilidade. As pesquisas da DORA mostram que equipes de alto desempenho são, ao mesmo tempo, rápidas e estáveis.

### DevSecOps, SRE e engenharia de plataforma

DevSecOps integra segurança ao longo de todo o ciclo ("shift left"), com análise estática, varredura de dependências e de imagens, verificação de segredos e de infraestrutura como código dentro do pipeline. SRE (Site Reliability Engineering) aplica engenharia de software à operação, com SLOs, orçamento de erros, automação para eliminar trabalho manual repetitivo (toil) e gestão de incidentes. Engenharia de plataforma cria plataformas internas de desenvolvimento (IDPs, como as construídas com Backstage) com caminhos padronizados (golden paths) para que as equipes criem, implantem e operem serviços com autonomia.

## Git

### Conceitos do Git

Git é um sistema de controle de versão distribuído criado por Linus Torvalds em 2005 para o desenvolvimento do kernel Linux. Cada clone tem o histórico completo. O Git guarda o projeto como uma sequência de commits, cada um com um retrato (snapshot) dos arquivos, autor, data, mensagem e referência aos commits pais, identificado por um hash.

Áreas do Git: diretório de trabalho (os arquivos editados), área de preparação (staging area ou index, o que vai entrar no próximo commit), repositório local (os commits) e repositórios remotos (como `origin` no GitHub). `HEAD` aponta para o commit atual. Uma branch é apenas um ponteiro móvel para um commit; uma tag é um ponteiro fixo, normalmente para versões.

### Comandos essenciais do Git

```bash
git init
git clone https://github.com/org/projeto.git
git status
git add arquivo.py
git add -A
git commit -m "feat: adiciona cálculo de frete expresso"
git log --oneline --graph --all
git diff
git diff --staged
git switch -c feature/frete-expresso
git switch main
git pull --rebase origin main
git push -u origin feature/frete-expresso
git merge feature/frete-expresso
git rebase main
git stash push -m "ajustes temporários"
git stash pop
git restore arquivo.py
git restore --staged arquivo.py
git revert a1b2c3d
git reset --soft HEAD~1
git cherry-pick a1b2c3d
git tag -a v1.4.0 -m "Versão 1.4.0"
git push origin v1.4.0
git blame servico.py
git bisect start
git reflog
```

- `git merge` junta duas branches criando um commit de merge (ou avançando o ponteiro, fast-forward, quando possível) e preserva o histórico real.
- `git rebase` reaplica os commits da branch atual sobre outra base, gerando histórico linear; não faça rebase de commits já compartilhados com outras pessoas.
- `git revert` cria um novo commit que desfaz outro, seguro para histórico público; `git reset` move a branch para trás (`--soft` mantém as mudanças preparadas, `--mixed` as mantém no diretório, `--hard` as descarta).
- `git reflog` registra para onde `HEAD` apontou e permite recuperar commits "perdidos".
- `git bisect` faz busca binária no histórico para achar o commit que introduziu um bug.
- `.gitignore` lista arquivos que o Git deve ignorar (dependências, builds, `.env`, segredos, logs).
- Conflitos de merge aparecem marcados nos arquivos; resolva editando, adicione com `git add` e conclua o merge ou o rebase.

### Fluxos de trabalho (branching)

| Fluxo | Como funciona | Indicado para |
|---|---|---|
| Trunk-based development | Todos integram na branch principal (`main`) com frequência, com branches de vida muito curta e feature flags | Entrega contínua, equipes maduras com bons testes |
| GitHub Flow | Branch por funcionalidade a partir de `main`, pull request com revisão e CI, merge e implantação | Aplicações web com implantação contínua |
| Git Flow | Branches `main`, `develop`, `feature/*`, `release/*` e `hotfix/*` | Software com versões planejadas e suporte a várias versões |
| GitLab Flow | GitHub Flow com branches de ambiente ou de release | Implantações por ambiente |

### Pull requests e revisão de código

Um pull request (merge request no GitLab) propõe mergear uma branch em outra, com discussão, revisão de código, execução do CI e aprovação. Boas práticas: PRs pequenos e focados, descrição com contexto e como testar, revisão que olha correção, legibilidade, segurança e testes, regras de proteção de branch (exigir aprovação e CI verde, impedir push direto na `main`) e o arquivo `CODEOWNERS` para revisores obrigatórios por área.

### Mensagens de commit e Conventional Commits

O padrão Conventional Commits estrutura mensagens como `tipo(escopo opcional): descrição`, com tipos como `feat` (nova funcionalidade), `fix` (correção), `docs`, `style`, `refactor`, `perf`, `test`, `build`, `ci` e `chore`. `BREAKING CHANGE:` no rodapé ou `!` após o tipo (`feat!:`) indica mudança incompatível. O padrão permite gerar changelogs e calcular a próxima versão automaticamente (semantic-release, release-please).

### Versionamento semântico (SemVer)

O versionamento semântico usa o formato `MAIOR.MENOR.CORREÇÃO` (MAJOR.MINOR.PATCH):

- **MAIOR:** muda quando há alterações incompatíveis na API pública.
- **MENOR:** muda quando funcionalidades são adicionadas de forma compatível.
- **CORREÇÃO:** muda quando há correções de bugs compatíveis.
- Versões de pré-lançamento e metadados: `2.0.0-beta.1`, `1.4.0+build.57`.
- Versões `0.y.z` são de desenvolvimento inicial: qualquer coisa pode mudar.

## Integração contínua e entrega contínua (CI/CD)

- **Integração contínua (CI):** cada mudança enviada ao repositório é construída e testada automaticamente, para detectar problemas cedo e manter a branch principal sempre funcionando.
- **Entrega contínua (Continuous Delivery):** toda mudança que passa no pipeline está pronta para ir para produção; a implantação em produção é disparada por uma decisão humana.
- **Implantação contínua (Continuous Deployment):** toda mudança que passa no pipeline vai automaticamente para produção.

Etapas típicas de um pipeline: checkout do código, instalação de dependências com cache, lint e formatação, verificação de tipos, testes unitários, build, testes de integração, análise de segurança (SAST, dependências, segredos, IaC), build e publicação da imagem de contêiner, implantação em homologação, testes de ponta a ponta e smoke tests, aprovação e implantação em produção, verificação pós-implantação. Princípios: o pipeline deve ser rápido, reproduzível, definido como código no repositório, e o mesmo artefato (a mesma imagem) deve ser promovido entre ambientes, sem reconstruir.

Ferramentas de CI/CD: GitHub Actions, GitLab CI/CD, Jenkins, Azure Pipelines, Bitbucket Pipelines, CircleCI, Buildkite, AWS CodePipeline, Google Cloud Build, Tekton e Argo Workflows; para entrega em Kubernetes, Argo CD e Flux (GitOps).

### GitHub Actions

GitHub Actions executa workflows definidos em YAML na pasta `.github/workflows`. Um workflow é disparado por eventos (`push`, `pull_request`, `schedule`, `workflow_dispatch` para execução manual, `release`), tem jobs que rodam em runners (máquinas hospedadas pelo GitHub com Linux, Windows ou macOS, ou runners próprios), e cada job tem passos que executam comandos (`run`) ou actions reutilizáveis (`uses`). Jobs rodam em paralelo por padrão e `needs` cria dependências entre eles; `strategy.matrix` executa o mesmo job em várias combinações (versões e sistemas).

```yaml
name: ci

on:
  push:
    branches: [main]
  pull_request:

permissions:
  contents: read

concurrency:
  group: ci-${{ github.ref }}
  cancel-in-progress: true

jobs:
  testes:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        python: ["3.12", "3.13"]
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: ${{ matrix.python }}
          cache: pip
      - run: pip install -r requirements-dev.txt
      - run: ruff check .
      - run: pytest --cov=app --cov-report=xml

  imagem:
    needs: testes
    if: github.ref == 'refs/heads/main'
    runs-on: ubuntu-latest
    permissions:
      contents: read
      packages: write
      id-token: write
    steps:
      - uses: actions/checkout@v4
      - uses: docker/setup-buildx-action@v3
      - uses: docker/login-action@v3
        with:
          registry: ghcr.io
          username: ${{ github.actor }}
          password: ${{ secrets.GITHUB_TOKEN }}
      - uses: docker/build-push-action@v6
        with:
          push: true
          tags: ghcr.io/${{ github.repository }}:${{ github.sha }}
          cache-from: type=gha
          cache-to: type=gha,mode=max
```

Boas práticas no GitHub Actions: permissões mínimas no `GITHUB_TOKEN` (`permissions:`), segredos em `secrets` e variáveis em `vars` por ambiente (environments, com aprovação obrigatória para produção), autenticação na nuvem por OIDC (`id-token: write`) em vez de chaves de acesso fixas, fixar actions de terceiros por hash do commit, cache de dependências, `concurrency` para cancelar execuções antigas e workflows reutilizáveis (`workflow_call`) e actions compostas para evitar repetição. O Dependabot e o Renovate abrem PRs de atualização de dependências automaticamente.

## Infraestrutura como código (IaC)

Infraestrutura como código é gerenciar servidores, redes, bancos e serviços de nuvem por arquivos de definição versionados, em vez de configurações manuais em consoles. Benefícios: reprodutibilidade (ambientes idênticos), revisão por pull request, histórico e auditoria, automação no CI/CD, recuperação de desastres e documentação viva. Abordagens: declarativa (descreve o estado final desejado: Terraform, CloudFormation, Kubernetes) e imperativa (descreve os passos: scripts, parte do Ansible); ferramentas de provisionamento (criam infraestrutura: Terraform, CloudFormation, Pulumi) e de gerenciamento de configuração (configuram servidores existentes: Ansible, Chef, Puppet, Salt).

## Terraform

### O que é o Terraform

Terraform é a ferramenta de infraestrutura como código da HashiCorp (empresa adquirida pela IBM em 2025), lançada em 2014. Usa a linguagem declarativa HCL (HashiCorp Configuration Language) e funciona com praticamente qualquer plataforma por meio de providers: AWS, Azure, Google Cloud, Kubernetes, GitHub, Cloudflare, Datadog, bancos de dados e centenas de outros, publicados no Terraform Registry. Em agosto de 2023, a HashiCorp mudou a licença do Terraform de MPL 2.0 para BSL 1.1 (Business Source License), que restringe o uso em produtos concorrentes. Em resposta, a comunidade criou o OpenTofu, um fork de código aberto (MPL 2.0) mantido sob a Linux Foundation, compatível com a maior parte das configurações do Terraform e acionado pelo comando `tofu`.

### Conceitos do Terraform

- **Provider:** plugin que traduz recursos HCL em chamadas de API de uma plataforma.
- **Resource:** um objeto de infraestrutura gerenciado (`aws_s3_bucket`, `azurerm_resource_group`).
- **Data source:** consulta informações de algo que já existe, sem gerenciar (`data "aws_ami"`).
- **Variable (input):** parâmetro de entrada (`variable "regiao"`), com tipo, padrão, descrição, validação e `sensitive`.
- **Output:** valor exportado ao final (`output "url_api"`), visível no terminal e usável por outras configurações.
- **Local:** valor calculado reutilizável dentro do módulo (`locals { ... }`).
- **Module:** conjunto reutilizável de recursos com entradas e saídas; a pasta raiz é o módulo raiz.
- **State (estado):** arquivo (`terraform.tfstate`) que mapeia os recursos do código para os objetos reais, com seus atributos. É a memória do Terraform.
- **Backend:** onde o estado é guardado: local ou remoto (S3 com travamento, Azure Storage, Google Cloud Storage, HCP Terraform/Terraform Cloud).
- **Workspace:** várias instâncias de estado para a mesma configuração.
- **Grafo de dependências:** o Terraform calcula a ordem de criação a partir das referências entre recursos e cria o que é independente em paralelo.

### Fluxo de trabalho do Terraform

| Comando | O que faz |
|---|---|
| `terraform init` | Baixa providers e módulos e configura o backend |
| `terraform fmt` | Formata os arquivos no estilo padrão |
| `terraform validate` | Verifica a sintaxe e a consistência |
| `terraform plan` | Compara código, estado e mundo real e mostra o que será criado (+), alterado (~) e destruído (-) |
| `terraform apply` | Aplica as mudanças (pede confirmação, ou aplica um plano salvo com `plan -out`) |
| `terraform destroy` | Remove todos os recursos gerenciados |
| `terraform output` | Mostra as saídas |
| `terraform state list` / `state show` / `state mv` / `state rm` | Inspeciona e manipula o estado |
| `terraform import` ou bloco `import` | Traz um recurso já existente para o gerenciamento |
| `terraform refresh` (ou `plan -refresh-only`) | Atualiza o estado com o mundo real |
| `terraform console` | Testa expressões interativamente |
| `terraform workspace new/select` | Gerencia workspaces |
| `terraform test` | Executa testes de configuração escritos em arquivos `.tftest.hcl` |

### Exemplo de configuração Terraform

```hcl
terraform {
  required_version = ">= 1.10"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
  }
  backend "s3" {
    bucket       = "empresa-terraform-estado"
    key          = "loja/prod/terraform.tfstate"
    region       = "sa-east-1"
    encrypt      = true
    use_lockfile = true
  }
}

provider "aws" {
  region = var.regiao
  default_tags {
    tags = {
      Projeto   = "loja"
      Ambiente  = var.ambiente
      Gerenciado = "terraform"
    }
  }
}

variable "regiao" {
  type    = string
  default = "sa-east-1"
}

variable "ambiente" {
  type = string
  validation {
    condition     = contains(["dev", "hml", "prod"], var.ambiente)
    error_message = "Use dev, hml ou prod."
  }
}

variable "filas" {
  type    = set(string)
  default = ["pedidos", "pagamentos", "notificacoes"]
}

locals {
  prefixo = "loja-${var.ambiente}"
}

resource "aws_s3_bucket" "uploads" {
  bucket = "${local.prefixo}-uploads"
}

resource "aws_s3_bucket_public_access_block" "uploads" {
  bucket                  = aws_s3_bucket.uploads.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_s3_bucket_versioning" "uploads" {
  bucket = aws_s3_bucket.uploads.id
  versioning_configuration {
    status = "Enabled"
  }
}

resource "aws_sqs_queue" "dlq" {
  for_each = var.filas
  name     = "${local.prefixo}-${each.key}-dlq"
}

resource "aws_sqs_queue" "fila" {
  for_each                   = var.filas
  name                       = "${local.prefixo}-${each.key}"
  visibility_timeout_seconds = 60
  redrive_policy = jsonencode({
    deadLetterTargetArn = aws_sqs_queue.dlq[each.key].arn
    maxReceiveCount     = 5
  })
}

module "vpc" {
  source  = "terraform-aws-modules/vpc/aws"
  version = "~> 6.0"

  name            = local.prefixo
  cidr            = "10.20.0.0/16"
  azs             = ["sa-east-1a", "sa-east-1b"]
  private_subnets = ["10.20.1.0/24", "10.20.2.0/24"]
  public_subnets  = ["10.20.101.0/24", "10.20.102.0/24"]
  enable_nat_gateway = true
  single_nat_gateway = var.ambiente != "prod"
}

output "bucket_uploads" {
  value = aws_s3_bucket.uploads.bucket
}

output "urls_filas" {
  value = { for nome, fila in aws_sqs_queue.fila : nome => fila.url }
}
```

### Recursos da linguagem HCL

- **Tipos:** `string`, `number`, `bool`, `list(...)`, `set(...)`, `map(...)`, `object({...})`, `tuple([...])`, `any`.
- **`count`:** cria N cópias de um recurso (`count = var.criar ? 1 : 0` para recurso condicional); referências com índice `[0]`.
- **`for_each`:** cria uma cópia por item de um mapa ou conjunto, com chaves estáveis (prefira a `count` para coleções, porque remover um item do meio não recria os outros).
- **Expressões `for`:** `[for s in var.lista : upper(s)]` e `{ for k, v in mapa : k => v }`.
- **Blocos `dynamic`:** geram blocos aninhados repetidos.
- **Funções embutidas:** `jsonencode`, `templatefile`, `lookup`, `merge`, `concat`, `cidrsubnet`, `try`, `coalesce`, `format`, `file`.
- **`depends_on`:** dependência explícita quando não há referência.
- **`lifecycle`:** `create_before_destroy` (cria o novo antes de destruir o antigo), `prevent_destroy` (impede destruição acidental), `ignore_changes` (ignora mudanças feitas fora do Terraform em certos atributos) e `replace_triggered_by`.
- **Blocos `moved`, `import` e `removed`:** refatorar endereços de recursos, importar recursos existentes e deixar de gerenciar recursos, tudo de forma declarativa e revisável no plano.
- **Validações, pré-condições e pós-condições:** `validation`, `precondition` e `postcondition`, além de blocos `check`.
- **Restrições de versão:** `~> 5.0` aceita 5.x (não 6.0); o arquivo `.terraform.lock.hcl` trava as versões exatas dos providers e deve ser versionado.

### Estado remoto, travamento e segurança

O estado deve ficar em um backend remoto compartilhado e com travamento (lock), para que duas pessoas ou pipelines não apliquem mudanças ao mesmo tempo e corrompam o estado. No S3, versões recentes do Terraform fazem o travamento com um arquivo de lock no próprio bucket (`use_lockfile`), dispensando a tabela do DynamoDB usada antigamente. O arquivo de estado pode conter segredos em texto puro (senhas geradas, chaves), por isso: criptografe o backend, restrinja o acesso, ative o versionamento do bucket e nunca versione `terraform.tfstate` no Git. Marque variáveis e saídas sensíveis com `sensitive = true` (isso esconde do terminal, mas não do estado) e prefira gerar e guardar segredos em um cofre (Secrets Manager, Key Vault, Vault).

### Organização e boas práticas no Terraform

1. Separe o estado por ambiente e por componente (rede, dados, aplicação), reduzindo o raio de impacto de cada `apply`.
2. Use módulos para padronizar e reutilizar, com versões fixas; não crie módulos para tudo.
3. Estrutura comum de arquivos: `main.tf`, `variables.tf`, `outputs.tf`, `versions.tf`, `providers.tf` e um arquivo `terraform.tfvars` por ambiente (sem segredos).
4. Rode `fmt`, `validate`, linters (TFLint) e varreduras de segurança (Checkov, Trivy, KICS) no CI.
5. Gere o `plan` no pull request para revisão e aplique só o plano aprovado, pelo pipeline, não da máquina de alguém.
6. Detecte desvios (drift) periodicamente com `plan` agendado.
7. Evite mudanças manuais no console em recursos gerenciados.
8. Fixe versões do Terraform, dos providers e dos módulos.
9. Use `prevent_destroy` em recursos críticos, como bancos de produção.
10. Ferramentas de orquestração: Terragrunt, Atlantis (plan e apply por comentários em PRs), HCP Terraform, Spacelift, env0.

## Outras ferramentas de infraestrutura e configuração

### Ansible

Ansible (Red Hat) automatiza configuração de servidores, implantação de aplicações e tarefas operacionais. Não exige agente: conecta-se por SSH (ou WinRM no Windows) e executa módulos. Conceitos: inventário (lista de hosts e grupos), playbooks (arquivos YAML com plays e tarefas), módulos (`apt`, `yum`, `copy`, `template` com Jinja2, `service`, `user`, `git`, `docker_container`), handlers (executados quando uma tarefa muda algo, como reiniciar um serviço), roles (pacotes reutilizáveis, compartilhados no Ansible Galaxy), variáveis, facts e Ansible Vault (criptografia de segredos). As tarefas devem ser idempotentes: rodar o playbook de novo não muda o que já está no estado desejado.

```yaml
- name: Configurar servidores web
  hosts: web
  become: true
  vars:
    porta_app: 3000
  tasks:
    - name: Instalar NGINX
      ansible.builtin.apt:
        name: nginx
        state: present
        update_cache: true
    - name: Publicar configuração do site
      ansible.builtin.template:
        src: site.conf.j2
        dest: /etc/nginx/sites-enabled/site.conf
        mode: "0644"
      notify: Recarregar NGINX
    - name: Garantir NGINX ativo
      ansible.builtin.service:
        name: nginx
        state: started
        enabled: true
  handlers:
    - name: Recarregar NGINX
      ansible.builtin.service:
        name: nginx
        state: reloaded
```

### Pulumi, CloudFormation, CDK e Bicep

| Ferramenta | Linguagem | Plataformas | Estado |
|---|---|---|---|
| Terraform / OpenTofu | HCL | Multinuvem e centenas de serviços | Arquivo de estado em backend |
| Pulumi | TypeScript, Python, Go, C#, Java, YAML | Multinuvem | Pulumi Cloud ou backend próprio |
| AWS CloudFormation | YAML ou JSON | Somente AWS | Gerenciado pela AWS (stacks) |
| AWS CDK | TypeScript, Python, Java, C#, Go | AWS (gera CloudFormation); CDKTF para Terraform | Pelo CloudFormation |
| Azure Bicep / ARM | Bicep (DSL) ou JSON | Somente Azure | Gerenciado pelo Azure |
| Crossplane | YAML no Kubernetes | Multinuvem | No próprio cluster |

### Gerenciamento de segredos

Segredos (senhas, tokens, chaves privadas, certificados) devem ficar em cofres: HashiCorp Vault (segredos dinâmicos com expiração, criptografia como serviço, PKI), AWS Secrets Manager, Azure Key Vault, Google Secret Manager, Doppler, 1Password e Infisical. Nunca versione segredos no Git; use ferramentas como gitleaks, TruffleHog e o secret scanning do GitHub para detectar vazamentos, e troque imediatamente qualquer segredo exposto. Para segredos que precisam ficar no repositório, use criptografia com SOPS (com KMS ou age) ou Sealed Secrets.

## Perguntas frequentes sobre DevOps e infraestrutura como código

### Qual a diferença entre CI, entrega contínua e implantação contínua?

Integração contínua (CI) é construir e testar automaticamente cada mudança integrada ao repositório. Entrega contínua é manter cada versão aprovada sempre pronta para produção, com a implantação disparada por uma pessoa. Implantação contínua é levar automaticamente para produção toda mudança que passa no pipeline.

### Qual a diferença entre git merge e git rebase?

O merge junta duas branches preservando o histórico como aconteceu e cria um commit de merge. O rebase reescreve os commits da branch atual sobre a ponta da outra, gerando um histórico linear. Use rebase para atualizar sua branch local antes de abrir o PR e evite reescrever commits já publicados e usados por outras pessoas.

### O que é o arquivo de estado do Terraform?

É o arquivo `terraform.tfstate`, que registra quais recursos reais correspondem a cada recurso do código e seus atributos. O Terraform o usa para calcular o plano de mudanças. Deve ficar em um backend remoto, criptografado, com travamento e acesso restrito, porque pode conter segredos.

### Qual a diferença entre terraform plan e terraform apply?

O `plan` mostra, sem alterar nada, quais recursos serão criados, alterados ou destruídos para que a infraestrutura fique igual ao código. O `apply` executa essas mudanças. A boa prática é revisar o plano no pull request e aplicar exatamente o plano aprovado.

### Qual a diferença entre Terraform e OpenTofu?

O OpenTofu é um fork do Terraform criado em 2023, depois que a HashiCorp mudou a licença do Terraform para a BSL. O OpenTofu continua com licença de código aberto MPL 2.0 sob a Linux Foundation e é compatível com a maioria das configurações e providers do Terraform, além de ter recursos próprios, como criptografia do estado.

### Qual a diferença entre Terraform e Ansible?

O Terraform é declarativo e especializado em provisionar infraestrutura (redes, máquinas, bancos, serviços de nuvem) e mantém um estado. O Ansible é focado em configurar servidores e implantar aplicações executando tarefas idempotentes por SSH, sem arquivo de estado. É comum usar os dois juntos: Terraform cria as máquinas e Ansible as configura.

### Qual a diferença entre count e for_each no Terraform?

`count` cria cópias numeradas por índice e `for_each` cria cópias identificadas por chave de um mapa ou conjunto. Com `count`, remover um item do meio da lista muda os índices e faz o Terraform recriar recursos; com `for_each`, cada recurso mantém sua chave, por isso `for_each` é a escolha mais segura para coleções.

### O que é versionamento semântico?

É o padrão `MAIOR.MENOR.CORREÇÃO`: incrementa-se a MAIOR em mudanças incompatíveis, a MENOR em novas funcionalidades compatíveis e a CORREÇÃO em correções de bugs compatíveis. Ele comunica aos usuários o risco de atualizar.
