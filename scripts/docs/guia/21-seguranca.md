# Segurança de aplicações
> Princípios de segurança, OWASP Top 10 de 2025 e de 2021, OWASP API Security Top 10, vulnerabilidades comuns e como evitá-las, criptografia, senhas, cadeia de suprimentos de software, segurança em IA e LGPD.

## Princípios de segurança

- **Tríade CIA:** Confidencialidade (só quem pode acessa), Integridade (os dados não são alterados indevidamente) e Disponibilidade (o sistema funciona quando necessário). Autenticidade e não repúdio complementam a tríade.
- **Menor privilégio:** cada usuário, serviço e processo recebe só as permissões necessárias.
- **Defesa em profundidade:** várias camadas de proteção, para que a falha de uma não comprometa tudo.
- **Seguro por padrão (secure by default):** a configuração padrão é a mais segura.
- **Falhar de forma segura:** em caso de erro, negar o acesso, não liberar.
- **Separação de funções e minimização da superfície de ataque.**
- **Zero Trust:** nunca confiar por estar "dentro da rede"; verificar explicitamente identidade, dispositivo e contexto em cada acesso.
- **Não confie na entrada:** todo dado externo (usuário, API, arquivo, cabeçalho) é potencialmente malicioso.
- **Segurança por obscuridade não é segurança:** esconder detalhes pode ajudar, mas não substitui controles reais.

### Modelagem de ameaças

Modelagem de ameaças é analisar o sistema na fase de design para identificar o que pode dar errado e como mitigar. O modelo STRIDE, da Microsoft, classifica ameaças em: Spoofing (falsificação de identidade, mitigada por autenticação), Tampering (adulteração, mitigada por integridade e assinaturas), Repudiation (negar uma ação, mitigada por logs de auditoria), Information disclosure (vazamento, mitigado por criptografia e controle de acesso), Denial of service (negação de serviço, mitigada por limites e escalabilidade) e Elevation of privilege (escalonamento de privilégio, mitigado por autorização correta).

## OWASP Top 10

O OWASP (Open Worldwide Application Security Project) é uma fundação sem fins lucrativos que publica guias e ferramentas abertos de segurança de aplicações. O OWASP Top 10 é o documento de conscientização sobre os riscos mais críticos de segurança em aplicações web. A edição de 2025 foi apresentada em novembro de 2025, a primeira desde 2021, com base em dados de testes de milhões de aplicações e em uma pesquisa com profissionais.

### OWASP Top 10 de 2025

| Posição | Categoria | Resumo |
|---|---|---|
| A01:2025 | Broken Access Control (quebra de controle de acesso) | Usuários agem fora de suas permissões; agora inclui SSRF |
| A02:2025 | Security Misconfiguration (configuração incorreta de segurança) | Padrões inseguros, serviços e recursos desnecessários, erros verbosos, permissões de nuvem abertas |
| A03:2025 | Software Supply Chain Failures (falhas na cadeia de suprimentos de software) | Dependências vulneráveis ou maliciosas, pipelines e ferramentas de build comprometidos |
| A04:2025 | Cryptographic Failures (falhas criptográficas) | Dados sensíveis sem criptografia ou com algoritmos e chaves fracos |
| A05:2025 | Injection (injeção) | SQL, NoSQL, comandos do sistema, LDAP e XSS |
| A06:2025 | Insecure Design (design inseguro) | Falhas de concepção que nenhuma implementação perfeita corrige |
| A07:2025 | Authentication Failures (falhas de autenticação) | Senhas fracas, força bruta, sessões mal gerenciadas, MFA ausente |
| A08:2025 | Software or Data Integrity Failures (falhas de integridade de software ou dados) | Atualizações e dados sem verificação de integridade, desserialização insegura |
| A09:2025 | Security Logging and Alerting Failures (falhas de registro e alerta) | Ataques não detectados por falta de logs, monitoramento e alertas |
| A10:2025 | Mishandling of Exceptional Conditions (tratamento inadequado de condições excepcionais) | Erros e situações anormais tratados de forma insegura (falhar aberto, vazar informações em erros) |

### OWASP Top 10 de 2021

A edição de 2021, ainda muito citada, era: A01 Broken Access Control, A02 Cryptographic Failures, A03 Injection, A04 Insecure Design, A05 Security Misconfiguration, A06 Vulnerable and Outdated Components, A07 Identification and Authentication Failures, A08 Software and Data Integrity Failures, A09 Security Logging and Monitoring Failures e A10 Server-Side Request Forgery (SSRF). Na edição de 2025, componentes vulneráveis foram ampliados para falhas na cadeia de suprimentos, o SSRF foi incorporado ao controle de acesso e surgiu a categoria de condições excepcionais.

### Como prevenir cada risco do OWASP Top 10

- **Controle de acesso:** negar por padrão; verificar a autorização no servidor em cada requisição, inclusive a posse do recurso (evitar IDOR: trocar o id na URL e acessar dados de outro usuário); não confiar em campos ocultos ou papéis enviados pelo cliente; limitar CORS; registrar falhas de acesso.
- **Configuração:** processo de endurecimento (hardening) repetível e automatizado; remover contas, páginas e recursos padrão; desligar listagem de diretórios e mensagens de erro detalhadas em produção; cabeçalhos de segurança; revisar permissões de nuvem (buckets, security groups).
- **Cadeia de suprimentos:** inventário de dependências (SBOM), atualização contínua, fontes confiáveis, lock files, verificação de assinaturas, proteção do pipeline de CI/CD.
- **Criptografia:** TLS em todo tráfego, criptografia em repouso de dados sensíveis, algoritmos atuais, gerenciamento adequado de chaves, não guardar o que não precisa.
- **Injeção:** consultas parametrizadas, ORMs, validação por lista de permissões (allowlist), escape de saída conforme o contexto.
- **Design inseguro:** modelagem de ameaças, padrões de design seguros, limites de negócio (quantidade de tentativas, valores máximos) e testes de casos de abuso.
- **Autenticação:** MFA, senhas fortes verificadas contra listas de senhas vazadas, bloqueio progressivo ou atraso após falhas, sessões seguras com expiração, sem credenciais padrão.
- **Integridade:** assinaturas digitais em atualizações e artefatos, não desserializar dados não confiáveis com formatos que executam código, revisão de mudanças no pipeline.
- **Logs e alertas:** registrar logins, falhas de acesso e erros de validação com contexto, proteger os logs contra adulteração, alertar e ter plano de resposta a incidentes.
- **Condições excepcionais:** tratar todos os erros explicitamente, falhar de forma fechada (negar), não expor detalhes internos em mensagens, liberar recursos e manter transações consistentes em erros.

## OWASP API Security Top 10 (2023)

| Posição | Risco |
|---|---|
| API1:2023 | Broken Object Level Authorization (BOLA): acessar objetos de outros usuários trocando o identificador |
| API2:2023 | Broken Authentication: falhas na autenticação |
| API3:2023 | Broken Object Property Level Authorization: expor ou permitir alterar propriedades indevidas (mass assignment e exposição excessiva de dados) |
| API4:2023 | Unrestricted Resource Consumption: ausência de limites de requisições, tamanho, paginação e custo |
| API5:2023 | Broken Function Level Authorization: acessar funções administrativas sem permissão |
| API6:2023 | Unrestricted Access to Sensitive Business Flows: automatizar fluxos de negócio sensíveis (compra em massa, criação de contas) |
| API7:2023 | Server Side Request Forgery (SSRF) |
| API8:2023 | Security Misconfiguration |
| API9:2023 | Improper Inventory Management: versões antigas e endpoints esquecidos expostos |
| API10:2023 | Unsafe Consumption of APIs: confiar cegamente em dados de APIs de terceiros |

Para evitar mass assignment, nunca vincule o corpo da requisição diretamente à entidade do banco; use DTOs com apenas os campos permitidos. Para evitar exposição excessiva, devolva só os campos necessários, nunca o objeto inteiro do banco.

## Vulnerabilidades comuns em detalhe

### SQL injection

SQL injection ocorre quando dados do usuário são concatenados em uma consulta SQL, permitindo alterar a consulta. Com a entrada `' OR '1'='1`, uma consulta de login montada por concatenação retorna todos os usuários; com `'; DROP TABLE usuarios; --`, pode apagar dados.

```python
cursor.execute(f"SELECT * FROM usuarios WHERE email = '{email}'")

cursor.execute("SELECT * FROM usuarios WHERE email = %s", (email,))
```

A primeira linha é vulnerável; a segunda usa parâmetro e é segura, porque o driver envia o valor separado do comando. O mesmo vale em qualquer linguagem: `PreparedStatement` no Java, parâmetros no ADO.NET e no Dapper, placeholders em Node.js, e ORMs. Nomes de tabelas e colunas não podem ser parametrizados: valide-os contra uma lista fixa.

### Cross-Site Scripting (XSS)

XSS ocorre quando a aplicação inclui dados não confiáveis em uma página sem tratamento, permitindo que um atacante execute JavaScript no navegador de outros usuários (roubar sessões, agir em nome da vítima). Tipos: refletido (o script vem na requisição), armazenado (o script fica salvo, como em um comentário) e baseado em DOM (o próprio JavaScript da página insere o dado inseguro). Prevenção: escapar a saída conforme o contexto (HTML, atributo, JavaScript, URL), usar frameworks que escapam por padrão (React, Angular, Vue), evitar `innerHTML`, `dangerouslySetInnerHTML` e `v-html` com dados externos (ou sanitizar com DOMPurify), aplicar Content-Security-Policy e marcar cookies de sessão como `HttpOnly`.

### Cross-Site Request Forgery (CSRF)

CSRF faz o navegador da vítima, autenticado por cookie, enviar uma requisição indesejada a outro site (por exemplo, um formulário oculto que transfere dinheiro). Prevenção: tokens anti-CSRF em formulários, cookies com `SameSite=Lax` ou `Strict`, verificação do cabeçalho `Origin`, e não usar `GET` para ações que alteram estado. APIs autenticadas por cabeçalho `Authorization` (não por cookie) não são vulneráveis a CSRF clássico.

### Server-Side Request Forgery (SSRF)

SSRF ocorre quando o servidor busca uma URL informada pelo usuário (pré-visualização de links, importação por URL, webhooks) e o atacante faz o servidor acessar recursos internos, como o serviço de metadados da nuvem (`169.254.169.254`, que pode devolver credenciais), serviços administrativos ou a rede interna. Prevenção: lista de permissões de destinos, bloquear faixas de IP privadas e de link-local depois de resolver o DNS (e a cada redirecionamento), desabilitar redirecionamentos automáticos, isolar a rede do serviço que faz as buscas e usar IMDSv2 na AWS.

### Outras vulnerabilidades importantes

- **Injeção de comandos:** passar entrada do usuário a um shell (`os.system(f"ping {host}")`). Use APIs sem shell com lista de argumentos (`subprocess.run(["ping", "-c", "1", host])`) e valide a entrada.
- **Path traversal:** usar `../` em nomes de arquivos para ler arquivos fora da pasta permitida. Normalize o caminho e verifique que continua dentro da pasta base; não use nomes de arquivos vindos do usuário diretamente.
- **IDOR (Insecure Direct Object Reference):** acessar `/faturas/1002` sendo dono só da 1001. Verifique a posse em cada acesso; identificadores aleatórios (UUID) dificultam a adivinhação, mas não substituem a autorização.
- **Desserialização insegura:** desserializar dados não confiáveis com formatos que instanciam objetos arbitrários (`pickle` do Python, `BinaryFormatter` do .NET, serialização nativa do Java) pode executar código. Use JSON com esquemas.
- **XXE (XML External Entity):** parsers XML que processam entidades externas podem ler arquivos do servidor; desabilite DTD e entidades externas (em Python, use `defusedxml`).
- **Upload de arquivos:** valide tipo pelo conteúdo, tamanho e extensão, renomeie, guarde fora da pasta pública (de preferência em armazenamento de objetos), verifique com antivírus quando necessário e nunca execute o que foi enviado.
- **Open redirect:** redirecionar para uma URL vinda do usuário permite phishing; aceite só caminhos relativos ou destinos de uma lista.
- **Clickjacking:** carregar o site em um iframe invisível para enganar cliques; impeça com `frame-ancestors` na CSP ou `X-Frame-Options`.
- **ReDoS:** expressões regulares com retrocesso catastrófico travam o servidor com entradas maliciosas; evite quantificadores aninhados e limite o tamanho da entrada.
- **Condições de corrida em regras de negócio:** usar um cupom duas vezes com requisições simultâneas; resolva com transações, restrições únicas no banco e bloqueios.
- **Exposição de segredos:** chaves no código, em repositórios, em logs ou no front-end; use cofres e varredura de segredos.

## Autenticação e senhas

- **Armazenamento de senhas:** nunca guarde senhas em texto puro nem com hash rápido (MD5, SHA-1, SHA-256 puro). Use funções lentas e com sal próprias para senhas: Argon2id (recomendado), scrypt, bcrypt ou PBKDF2 com muitas iterações. O sal (salt) é um valor aleatório único por senha que impede ataques com tabelas pré-computadas (rainbow tables); a pimenta (pepper) é um segredo extra guardado fora do banco.
- **Políticas de senha (NIST SP 800-63B):** priorizar comprimento (frases-senha), permitir todos os caracteres, verificar contra listas de senhas vazadas e comuns, não exigir trocas periódicas sem motivo e não usar perguntas de segurança.
- **MFA (autenticação multifator):** combinar algo que você sabe (senha), algo que você tem (aplicativo autenticador com TOTP, chave de segurança) e algo que você é (biometria). SMS é o fator mais fraco por causa de ataques de troca de chip (SIM swap).
- **Passkeys (WebAuthn/FIDO2):** autenticação sem senha com criptografia de chave pública, vinculada ao domínio e resistente a phishing; é a recomendação moderna.
- **Proteções:** limitar tentativas por conta e por IP, atraso progressivo, CAPTCHA após falhas, notificação de logins novos, mensagens de erro genéricas ("usuário ou senha inválidos") para não revelar quais contas existem.
- **Sessões:** identificadores longos e aleatórios, regenerados após o login (evita fixação de sessão), expiração por inatividade e absoluta, invalidação no logout, cookies `HttpOnly`, `Secure` e `SameSite`.

## Criptografia

| Conceito | O que é | Exemplos |
|---|---|---|
| Criptografia simétrica | A mesma chave cifra e decifra; rápida | AES-256-GCM, ChaCha20-Poly1305 |
| Criptografia assimétrica | Par de chaves: pública cifra ou verifica, privada decifra ou assina | RSA (2048 bits ou mais), curvas elípticas (ECDSA P-256, Ed25519, X25519) |
| Hash criptográfico | Resumo de tamanho fixo, de mão única | SHA-256, SHA-3, BLAKE2/BLAKE3 |
| HMAC | Hash com chave, garante integridade e autenticidade | HMAC-SHA256 em webhooks e JWT HS256 |
| Assinatura digital | Prova autoria e integridade com a chave privada | RSA-PSS, ECDSA, Ed25519 |
| Derivação de chave de senha | Hash lento para senhas | Argon2id, scrypt, bcrypt, PBKDF2 |
| TLS | Protocolo que protege dados em trânsito | TLS 1.2 e TLS 1.3 (versões antigas devem ser desativadas) |

Codificação não é criptografia: Base64 e URL encoding apenas representam dados e podem ser revertidos por qualquer um. Hash não é criptografia: não se "descriptografa" um hash. Boas práticas: não invente algoritmos nem implemente criptografia por conta própria (use bibliotecas consolidadas, como libsodium, a biblioteca `cryptography` do Python e as APIs padrão das plataformas), use modos autenticados (GCM), nunca reutilize o par chave e nonce, gere números aleatórios com geradores criptograficamente seguros (`secrets` no Python, `crypto.randomUUID` e `crypto.getRandomValues`, `SecureRandom`, `RandomNumberGenerator`), guarde chaves em KMS ou HSM e faça rotação. Algoritmos obsoletos: MD5, SHA-1 para assinaturas, DES, 3DES, RC4, ECB e RSA com menos de 2048 bits. A criptografia pós-quântica (como o ML-KEM padronizado pelo NIST em 2024) começa a ser adotada em TLS para se proteger de computadores quânticos futuros.

### Certificados e PKI

Um certificado X.509 associa uma chave pública a uma identidade (um domínio), assinado por uma Autoridade Certificadora (CA). O navegador confia na cadeia de certificados até uma CA raiz instalada no sistema. Let's Encrypt emite certificados gratuitos e automatizados pelo protocolo ACME (usado pelo cert-manager, pelo Caddy e pelo Certbot). O HSTS obriga o navegador a usar sempre HTTPS no domínio.

## Cabeçalhos de segurança HTTP

| Cabeçalho | Função |
|---|---|
| `Strict-Transport-Security` | Força HTTPS no domínio por um período (HSTS) |
| `Content-Security-Policy` | Restringe de onde scripts, estilos, imagens e frames podem ser carregados; principal defesa extra contra XSS |
| `X-Content-Type-Options: nosniff` | Impede o navegador de adivinhar o tipo do conteúdo |
| `X-Frame-Options` ou CSP `frame-ancestors` | Impede que o site seja carregado em iframes de outros domínios |
| `Referrer-Policy` | Controla quanta informação da URL de origem é enviada |
| `Permissions-Policy` | Restringe acesso a recursos do navegador (câmera, geolocalização) |
| `Cross-Origin-Opener-Policy` e `Cross-Origin-Resource-Policy` | Isolamento entre origens |

## Segurança da cadeia de suprimentos de software

Aplicações modernas são feitas majoritariamente de dependências de terceiros, o que as expõe a bibliotecas vulneráveis (como o Log4Shell em 2021), pacotes maliciosos (typosquatting, com nomes parecidos com pacotes populares; confusão de dependências entre repositórios internos e públicos; contas de mantenedores comprometidas) e pipelines de build comprometidos. Práticas de defesa:

- Inventário de componentes com SBOM (Software Bill of Materials) nos formatos SPDX ou CycloneDX.
- Análise de composição de software (SCA) e atualização contínua (Dependabot, Renovate, Snyk, osv-scanner).
- Lock files e instalação reprodutível (`npm ci`, `uv sync --frozen`), com fixação por hash quando possível.
- Repositórios privados e proxies de pacotes (Artifactory, Nexus, CodeArtifact) e escopo de pacotes internos para evitar confusão de dependências.
- Assinatura e verificação de artefatos e imagens (Sigstore e Cosign) e procedência de build (SLSA).
- Proteção do CI/CD: permissões mínimas, credenciais temporárias por OIDC, actions fixadas por hash, revisão de mudanças nos pipelines.
- OpenSSF Scorecard para avaliar a saúde de projetos de código aberto antes de adotá-los.

## Testes e ferramentas de segurança

| Técnica | O que faz | Ferramentas |
|---|---|---|
| SAST (teste estático) | Analisa o código-fonte em busca de padrões vulneráveis | Semgrep, CodeQL, SonarQube, Bandit (Python), Brakeman (Rails) |
| DAST (teste dinâmico) | Ataca a aplicação em execução de fora | OWASP ZAP, Burp Suite, Nuclei |
| SCA | Encontra dependências com vulnerabilidades conhecidas (CVEs) | Dependabot, Snyk, Trivy, Grype, npm audit, pip-audit |
| Varredura de segredos | Encontra chaves e senhas em código e histórico | gitleaks, TruffleHog, GitHub secret scanning |
| Varredura de IaC e contêineres | Configurações inseguras em Terraform, Kubernetes e imagens | Checkov, Trivy, KICS, Kubescape |
| Teste de intrusão (pentest) | Especialistas simulam ataques reais | Equipes internas ou terceirizadas, bug bounty |

Vulnerabilidades públicas são catalogadas como CVE (Common Vulnerabilities and Exposures) e classificadas por gravidade pelo CVSS (de 0 a 10). O CWE (Common Weakness Enumeration) cataloga tipos de fraqueza, como CWE-79 (XSS) e CWE-89 (SQL injection). O catálogo KEV da CISA lista vulnerabilidades que estão sendo exploradas ativamente, úteis para priorizar correções. O OWASP ASVS (Application Security Verification Standard) é uma lista detalhada de requisitos verificáveis de segurança, e o OWASP Cheat Sheet Series traz guias práticos por tema.

## Segurança em aplicações com IA

O OWASP mantém um Top 10 específico para aplicações com modelos de linguagem (LLMs). Riscos principais: injeção de prompt (instruções maliciosas no texto do usuário ou em documentos, páginas e e-mails processados pelo modelo, a injeção indireta), vazamento de informações sensíveis, cadeia de suprimentos de modelos e dados, envenenamento de dados e modelos, tratamento inadequado da saída (usar a resposta do modelo sem validação em SQL, HTML ou comandos), agência excessiva (dar ao agente ferramentas e permissões demais), vazamento do prompt de sistema, fraquezas em vetores e embeddings (acesso a documentos indevidos no RAG), desinformação (alucinações) e consumo ilimitado de recursos. Mitigações: tratar todo conteúdo externo como dado, não como instrução; validar e escapar a saída do modelo; menor privilégio e confirmação humana para ações sensíveis dos agentes; filtrar documentos do RAG pelas permissões do usuário; limites de uso e custo; e testes adversariais (red teaming).

## Privacidade e LGPD

A LGPD (Lei Geral de Proteção de Dados Pessoais, Lei nº 13.709/2018) regula o tratamento de dados pessoais no Brasil, fiscalizada pela ANPD. Conceitos: dado pessoal (informação que identifica ou pode identificar uma pessoa), dado pessoal sensível (origem racial ou étnica, convicção religiosa, opinião política, saúde, vida sexual, dado genético ou biométrico, entre outros), titular, controlador, operador e encarregado (DPO). O tratamento precisa de uma base legal (consentimento, cumprimento de obrigação legal, execução de contrato, legítimo interesse, entre outras) e deve seguir princípios como finalidade, adequação, necessidade (minimização), transparência e segurança. Os titulares têm direitos de acesso, correção, eliminação, portabilidade e informação. Na prática, para desenvolvedores: coletar só o necessário, mascarar e anonimizar dados em logs e ambientes de teste, criptografar dados sensíveis, controlar acessos, definir prazos de retenção e exclusão, registrar operações de tratamento e ter um plano de resposta a incidentes, que devem ser comunicados à ANPD e aos titulares quando houver risco relevante. O GDPR é a regulação equivalente na União Europeia, que inspirou a LGPD.

## Perguntas frequentes sobre segurança

### Qual é o risco número 1 do OWASP Top 10?

Na edição de 2025, assim como na de 2021, o risco número 1 é Broken Access Control (quebra de controle de acesso): usuários conseguindo ver ou alterar dados e executar funções sem permissão. Na edição de 2025 ele passou a incluir o SSRF.

### Quais são as categorias do OWASP Top 10 2025?

A01 Broken Access Control, A02 Security Misconfiguration, A03 Software Supply Chain Failures, A04 Cryptographic Failures, A05 Injection, A06 Insecure Design, A07 Authentication Failures, A08 Software or Data Integrity Failures, A09 Security Logging and Alerting Failures e A10 Mishandling of Exceptional Conditions.

### Como evitar SQL injection?

Use sempre consultas parametrizadas (prepared statements) ou um ORM, nunca concatene entradas do usuário no SQL, valide nomes dinâmicos de tabelas e colunas contra uma lista fixa e conecte com um usuário de banco de permissões mínimas.

### Qual a diferença entre criptografia e hash?

Criptografia é reversível: com a chave certa, o dado original é recuperado. Hash é de mão única: gera um resumo de tamanho fixo do qual não se recupera o original. Senhas devem ser guardadas com hash lento e com sal (Argon2id, bcrypt), nunca criptografadas de forma reversível.

### Qual a diferença entre XSS e CSRF?

No XSS, o atacante consegue executar o próprio script dentro do site vulnerável, no navegador da vítima. No CSRF, o atacante faz o navegador da vítima enviar uma requisição legítima, mas indesejada, ao site, aproveitando os cookies de sessão. XSS se combate tratando a saída e com CSP; CSRF, com tokens anti-CSRF e cookies `SameSite`.

### Onde guardar segredos da aplicação?

Em um cofre de segredos (AWS Secrets Manager, Azure Key Vault, Google Secret Manager, HashiCorp Vault), injetados em tempo de execução por variáveis de ambiente ou arquivos. Nunca no código, no repositório, em imagens de contêiner ou no front-end. Se um segredo vazar, troque-o imediatamente, além de removê-lo do histórico.

### O que é injeção de prompt?

É um ataque a aplicações com modelos de linguagem em que um texto malicioso (enviado pelo usuário ou escondido em um documento, página ou e-mail que o modelo lê) tenta fazer o modelo ignorar suas instruções, revelar dados ou executar ações indevidas. A defesa combina tratar conteúdo externo como dado, limitar as ferramentas e permissões do modelo, validar saídas e exigir confirmação humana para ações sensíveis.
