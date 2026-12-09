# Inteligência artificial, métodos de trabalho e glossário
> Conceitos de machine learning, modelos de linguagem, embeddings, RAG e agentes; metodologias ágeis e práticas de engenharia; e um glossário com os termos mais usados em programação e nuvem.

## Machine learning

Inteligência artificial (IA) é o campo que busca fazer máquinas executarem tarefas que exigem inteligência. Machine learning (aprendizado de máquina) é a parte da IA em que o sistema aprende padrões a partir de dados, em vez de seguir regras escritas à mão. Deep learning (aprendizado profundo) usa redes neurais com muitas camadas.

| Tipo de aprendizado | Como aprende | Exemplos |
|---|---|---|
| Supervisionado | Exemplos com a resposta certa (rótulos) | Classificação (spam ou não), regressão (prever preço) |
| Não supervisionado | Dados sem rótulos, encontra estrutura | Agrupamento (clustering de clientes), redução de dimensionalidade |
| Por reforço | Recompensas e punições ao agir em um ambiente | Jogos, robótica, ajuste de modelos por preferências humanas (RLHF) |
| Autossupervisionado | Cria os próprios rótulos a partir dos dados | Pré-treinamento de modelos de linguagem (prever a próxima palavra) |

Conceitos essenciais: conjunto de treino, validação e teste (o teste nunca é usado para ajustar o modelo); características (features) e rótulos (labels); sobreajuste (overfitting, o modelo decora o treino e generaliza mal) e subajuste (underfitting); regularização; validação cruzada; vazamento de dados (data leakage); métricas de classificação (acurácia, precisão, revocação ou recall, F1, AUC-ROC, matriz de confusão) e de regressão (MAE, RMSE, R²). Precisão responde "dos que o modelo marcou como positivos, quantos eram?" e recall responde "dos positivos reais, quantos o modelo encontrou?". Ferramentas: scikit-learn, XGBoost, PyTorch, TensorFlow e Keras, JAX, Hugging Face e MLflow para rastrear experimentos.

## Modelos de linguagem (LLMs)

Um LLM (Large Language Model, grande modelo de linguagem) é uma rede neural treinada com enormes volumes de texto para prever o próximo token. A arquitetura dominante é o Transformer (artigo "Attention Is All You Need", Google, 2017), baseado no mecanismo de atenção, que relaciona cada token com os demais do contexto. Após o pré-treinamento, os modelos passam por ajuste fino com instruções e por técnicas de alinhamento com feedback humano para seguirem instruções e serem úteis e seguros. Exemplos de famílias de modelos: GPT (OpenAI), Gemini (Google), Llama (Meta), Mistral, Qwen (Alibaba) e DeepSeek.

- **Token:** pedaço de texto (parte de uma palavra, palavra ou pontuação) que o modelo processa; o custo e os limites são medidos em tokens.
- **Janela de contexto:** quantidade máxima de tokens (entrada mais saída) que o modelo considera de uma vez.
- **Temperatura:** controla a aleatoriedade; valores baixos geram respostas mais determinísticas.
- **Prompt de sistema:** instruções gerais que definem o comportamento do modelo na aplicação.
- **Alucinação:** resposta fluente, mas falsa ou sem base. Reduz-se com RAG, instruções para responder só com base no contexto, citação de fontes e verificação.
- **Saídas estruturadas:** respostas em JSON validado por esquema.
- **Chamada de ferramentas (tool use / function calling):** o modelo decide chamar funções definidas pela aplicação (buscar dados, executar ações) e usa os resultados.
- **Modelos de raciocínio:** modelos que geram uma etapa de raciocínio antes da resposta final, melhorando tarefas complexas ao custo de mais tokens e latência.
- **Modelos locais:** modelos de pesos abertos executados no próprio computador ou servidor com ferramentas como Ollama, llama.cpp, LM Studio e vLLM, muitas vezes quantizados (pesos com menos bits, como 4 bits no formato GGUF) para caber em menos memória. O Nexo usa a IA local por meio do Ollama.
- **Ajuste fino (fine-tuning):** continuar o treinamento com dados próprios; técnicas eficientes como LoRA e QLoRA ajustam só uma pequena parte dos parâmetros. Para incluir conhecimento que muda, RAG costuma ser mais barato e fácil de manter que ajuste fino.

### Engenharia de prompt

Boas práticas: ser claro e específico sobre a tarefa, o público e o formato; dar contexto e exemplos (few-shot); separar instruções de dados com delimitadores ou tags; pedir para pensar passo a passo em problemas complexos; definir o que fazer quando a informação não estiver disponível; quebrar tarefas grandes em etapas encadeadas; e avaliar os prompts com um conjunto de casos de teste, versionando-os como código.

## Embeddings e RAG

Um embedding é um vetor numérico que representa o significado de um texto (ou imagem): textos com significados parecidos ficam próximos no espaço vetorial, mesmo sem palavras em comum. Modelos de embeddings comuns incluem os da OpenAI, Cohere, Voyage, Google e modelos abertos como E5, BGE e Nomic.

RAG (Retrieval-Augmented Generation, geração aumentada por recuperação) combina busca e geração: em vez de depender só do que o modelo aprendeu no treinamento, a aplicação busca trechos relevantes em uma base de conhecimento e os entrega ao modelo junto com a pergunta, pedindo uma resposta baseada nesses trechos e com citações. É assim que o Nexo responde com base nos documentos de cada base de conhecimento.

### Etapas de um pipeline de RAG

1. **Ingestão:** extrair o texto dos documentos (PDF, Word, HTML, planilhas), limpando cabeçalhos repetidos e preservando a estrutura.
2. **Divisão em trechos (chunking):** dividir o texto em pedaços de tamanho adequado (por exemplo, algumas centenas de tokens), respeitando seções e parágrafos, com sobreposição entre trechos vizinhos para não cortar ideias.
3. **Embeddings e indexação:** gerar o vetor de cada trecho e guardá-lo em um banco vetorial com metadados (documento, página, seção, permissões); manter também um índice de palavras-chave (BM25) para busca híbrida.
4. **Recuperação:** transformar a pergunta (às vezes reescrevendo-a ou expandindo com sinônimos), buscar os trechos mais próximos por similaridade e por palavras-chave, fundir os resultados (por exemplo, com Reciprocal Rank Fusion) e filtrar pelas permissões do usuário.
5. **Reordenação (reranking):** um modelo de reordenação (cross-encoder) avalia pergunta e trecho juntos e reordena os candidatos, melhorando a precisão.
6. **Geração:** montar o prompt com instruções, os trechos recuperados e a pergunta, pedindo resposta fundamentada e com citações; quando o contexto não tiver a resposta, o modelo deve dizer que não encontrou.
7. **Avaliação e observabilidade:** medir a qualidade da recuperação (os trechos certos foram encontrados?), a fidelidade da resposta ao contexto, a relevância, a latência e o custo, com conjuntos de perguntas de teste (ferramentas como Ragas, DeepEval e promptfoo).

Dicas para documentos que alimentam um RAG: títulos e seções claros, parágrafos que façam sentido sozinhos (repetindo o assunto em vez de usar "isso" ou "o anterior"), termos e sinônimos explícitos, perguntas frequentes com respostas diretas, tabelas simples e texto pesquisável em vez de imagens com texto.

### Agentes de IA

Um agente de IA é um sistema em que o modelo de linguagem decide, em um ciclo, quais ferramentas usar (buscar, consultar APIs, executar código, ler arquivos) até cumprir um objetivo. O MCP (Model Context Protocol), um padrão aberto, padroniza como aplicações expõem ferramentas e dados aos modelos. Frameworks como LangChain, LangGraph, LlamaIndex, Semantic Kernel e os SDKs de agentes dos provedores ajudam a construir agentes. Boas práticas: preferir fluxos determinísticos quando o caminho é conhecido, dar ao agente só as ferramentas e permissões necessárias, exigir confirmação humana para ações irreversíveis, limitar passos, tempo e custo, registrar cada ação e tratar todo conteúdo externo como dado, por causa da injeção de prompt.

## Metodologias e práticas de engenharia

### Métodos ágeis

O Manifesto Ágil (2001) valoriza indivíduos e interações mais que processos e ferramentas, software funcionando mais que documentação abrangente, colaboração com o cliente mais que negociação de contratos e responder a mudanças mais que seguir um plano.

- **Scrum:** trabalho em sprints de uma a quatro semanas. Papéis: Product Owner (prioriza o backlog e maximiza valor), Scrum Master (facilita e remove impedimentos) e Developers. Eventos: Sprint Planning, Daily Scrum, Sprint Review e Sprint Retrospective. Artefatos: Product Backlog, Sprint Backlog e Incremento, com Definição de Pronto (Definition of Done).
- **Kanban:** fluxo contínuo visualizado em um quadro com colunas e limites de trabalho em andamento (WIP); métricas como lead time e cycle time.
- **XP (Extreme Programming):** práticas técnicas como TDD, programação em par, integração contínua, refatoração, design simples e propriedade coletiva do código.
- **Histórias de usuário:** "Como [papel], quero [objetivo] para [benefício]", com critérios de aceitação; o acrônimo INVEST descreve boas histórias (independente, negociável, valiosa, estimável, pequena e testável).
- **Estimativas:** pontos de história, planning poker e, cada vez mais, previsão por fluxo (throughput).
- **Métodos tradicionais:** o modelo cascata (waterfall) executa fases sequenciais; ainda é usado em contextos com requisitos estáveis e forte regulação. Guias como o PMBOK organizam a gestão de projetos.

### Práticas de engenharia no dia a dia

- **Revisão de código** com pull requests pequenos e checklists de correção, segurança, testes e legibilidade.
- **Programação em par e em grupo (mob programming)** para compartilhar conhecimento.
- **Registros de decisões de arquitetura (ADRs):** documentos curtos com contexto, decisão e consequências.
- **Documentação como código:** README, guias e diagramas versionados junto com o código (Markdown, Mermaid, PlantUML, MkDocs, Docusaurus).
- **Dívida técnica:** atalhos que aceleram agora e custam depois; deve ser registrada, priorizada e paga aos poucos.
- **Post-mortems sem culpados:** análise de incidentes com foco em causas sistêmicas e ações de melhoria.
- **Feature flags** para separar implantação de lançamento.
- **Observabilidade e SLOs** desde o início do projeto.

## Glossário

| Termo | Significado |
|---|---|
| ACID | Atomicidade, Consistência, Isolamento e Durabilidade: garantias de transações em bancos |
| API | Interface de Programação de Aplicações: contrato para um software usar outro |
| Artefato | Resultado de um build pronto para implantar (binário, pacote, imagem de contêiner) |
| Backend | Parte do sistema que roda no servidor: regras de negócio, dados e integrações |
| Backlog | Lista priorizada de trabalho a fazer |
| Big-O | Notação que descreve como o custo de um algoritmo cresce com a entrada |
| Branch | Linha de desenvolvimento independente no Git |
| Build | Processo de compilar, empacotar e preparar o software para execução |
| Cache | Cópia temporária de dados em local de acesso mais rápido |
| CDN | Rede de distribuição de conteúdo com servidores próximos dos usuários |
| CI/CD | Integração contínua e entrega ou implantação contínua |
| CLI | Interface de linha de comando |
| Cluster | Conjunto de máquinas que trabalham juntas como um sistema |
| Cold start | Atraso na primeira execução de uma função ou contêiner que estava parado |
| Commit | Registro de um conjunto de mudanças no histórico do Git |
| Contêiner | Processo isolado empacotado com suas dependências, compartilhando o kernel |
| CORS | Mecanismo do navegador que controla chamadas entre origens diferentes |
| CRUD | Create, Read, Update, Delete: as quatro operações básicas sobre dados |
| CVE | Identificador público de uma vulnerabilidade conhecida |
| Daemon | Processo que roda em segundo plano |
| Deadlock | Impasse em que tarefas esperam umas pelas outras para sempre |
| Deploy | Implantação: colocar uma versão do software em um ambiente |
| DevOps | Cultura e práticas que unem desenvolvimento e operações |
| DNS | Sistema que traduz nomes de domínio em endereços IP |
| DTO | Objeto simples para transferir dados entre camadas ou sistemas |
| Embedding | Vetor numérico que representa o significado de um texto ou imagem |
| Endpoint | Endereço (URL e método) de uma operação de uma API |
| Escalabilidade | Capacidade de atender mais carga adicionando recursos |
| Framework | Estrutura que define a arquitetura da aplicação e chama o código do desenvolvedor |
| Frontend | Parte do sistema que roda no navegador ou aplicativo, a interface com o usuário |
| Full stack | Profissional ou sistema que abrange front-end e back-end |
| Garbage collector | Mecanismo que libera automaticamente a memória não usada |
| Hash | Resumo de tamanho fixo gerado por uma função de mão única |
| Hotfix | Correção urgente aplicada diretamente em produção |
| IaC | Infraestrutura como código |
| IDE | Ambiente de desenvolvimento integrado (VS Code, IntelliJ, Visual Studio) |
| Idempotente | Operação que tem o mesmo efeito se repetida várias vezes |
| JSON | Formato de texto para dados estruturados, padrão em APIs web |
| JWT | Token assinado com informações (claims), usado em autenticação |
| Kernel | Núcleo do sistema operacional |
| Latência | Tempo de resposta de uma operação |
| Linter | Ferramenta que aponta erros e problemas de estilo no código |
| LLM | Grande modelo de linguagem |
| Load balancer | Balanceador que distribui requisições entre servidores |
| Merge | Junção de mudanças de branches diferentes |
| Microsserviço | Serviço pequeno e independente que implementa uma capacidade de negócio |
| Middleware | Camada intermediária que processa requisições (logs, autenticação) |
| Migração | Alteração versionada do esquema do banco de dados |
| Mock | Dublê de teste que verifica as interações esperadas |
| Monólito | Aplicação implantada como uma única unidade |
| ORM | Mapeamento objeto-relacional entre classes e tabelas |
| Payload | Conteúdo útil de uma mensagem ou requisição |
| Pipeline | Sequência automatizada de etapas (build, testes, deploy) |
| Pull request | Proposta de mudança revisada antes do merge |
| Race condition | Erro causado pela ordem imprevisível de acesso concorrente a dados |
| RAG | Geração aumentada por recuperação: o modelo responde com trechos buscados em documentos |
| Refatoração | Melhorar a estrutura do código sem mudar o comportamento |
| Repositório | Local onde o código e seu histórico são guardados |
| REST | Estilo arquitetural para APIs baseado em recursos e no HTTP |
| Rollback | Voltar para a versão anterior após um problema |
| Runtime | Ambiente que executa o programa (JVM, Node.js, CLR) |
| SDK | Kit de desenvolvimento com bibliotecas e ferramentas para uma plataforma |
| Serverless | Modelo em que o provedor gerencia os servidores e cobra pelo uso |
| SLA / SLO / SLI | Acordo, objetivo e indicador de nível de serviço |
| Snapshot | Cópia do estado de dados em um momento |
| SQL | Linguagem de consulta para bancos relacionais |
| Stack | Conjunto de tecnologias usadas em um projeto; também a pilha de execução |
| Stateless | Sem estado: cada requisição é independente |
| Throughput | Vazão: quantidade de trabalho processada por unidade de tempo |
| Token | Credencial de acesso; em LLMs, unidade de texto processada pelo modelo |
| Transpilar | Traduzir código de uma linguagem para outra de nível parecido |
| Webhook | Chamada HTTP enviada automaticamente quando ocorre um evento |
| YAML | Formato de texto legível para configurações (Kubernetes, Compose, CI) |

## Perguntas frequentes sobre IA e métodos

### O que é RAG?

É a técnica de responder perguntas com um modelo de linguagem usando trechos buscados em uma base de documentos: o sistema recupera os trechos mais relevantes para a pergunta e os entrega ao modelo, que responde com base neles e cita as fontes. Isso reduz alucinações e permite usar conhecimento privado e atualizado sem treinar o modelo de novo.

### Qual a diferença entre RAG e fine-tuning?

O RAG busca o conhecimento em documentos na hora da pergunta, é fácil de atualizar (basta trocar os documentos) e permite citar fontes. O fine-tuning altera os pesos do modelo com dados de treinamento e é mais indicado para ensinar estilo, formato ou tarefas específicas do que para incluir fatos que mudam.

### O que é uma alucinação de IA?

É quando o modelo gera uma resposta convincente, mas incorreta ou inventada. Acontece porque o modelo produz o texto mais provável, não necessariamente o verdadeiro. Para reduzir: fornecer contexto confiável (RAG), instruir a responder apenas com base nele, pedir citações, validar números e permitir que o modelo diga que não sabe.

### Qual a diferença entre Scrum e Kanban?

O Scrum organiza o trabalho em sprints com duração fixa, papéis definidos (Product Owner, Scrum Master, Developers) e eventos regulares. O Kanban é um fluxo contínuo, sem sprints, que visualiza o trabalho em um quadro e limita o trabalho em andamento para melhorar o fluxo. Muitas equipes combinam elementos dos dois.
