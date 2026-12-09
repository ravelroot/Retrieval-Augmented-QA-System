import re

from base import RAIZ, VERSAO, Documento
from banco import ER_DIAGRAMA

ESTILO_FLUXO = """
classDef escuro fill:#000000,stroke:#000000,color:#FFFFFF
classDef claro fill:#FFFFFF,stroke:#BAB7B6,color:#000000
classDef cinza fill:#F5F4F4,stroke:#E8E7E6,color:#000000
"""


def contar_testes():
    total = 0
    for arq in (RAIZ / "tests").glob("test_*.py"):
        total += len(re.findall(r"^\s*(?:async\s+)?def test_", arq.read_text(encoding="utf-8"), flags=re.M))
    return total


def no(titulo, detalhe=""):
    d = f"<br/><span style='font-family:Plex Mono;font-size:11px'>{detalhe}</span>" if detalhe else ""
    return f'"<b>{titulo}</b>{d}"'


def visao_geral(d):
    d.capitulo("Visão geral",
               "O Nexo é um aplicativo para Windows em que você cria agentes de IA, cada um com a própria base de "
               "conhecimento, e conversa com eles ou deixa que atendam clientes pelo WhatsApp. As respostas usam "
               "só o que está nos documentos, textos e arquivos da base. Cada resposta mostra os trechos usados, "
               "com documento e página. Quando a informação não está na base, o Nexo diz isso em vez de inventar.")
    d.tela("tela-chat.png", "Conversa com a resposta limpa e o painel de trechos usados aberto por Ver 3 trechos, com os "
           "termos da pergunta destacados, o link para o PDF na página e o botão Refazer no rodapé de cada resposta.",
           altura_max_mm=120)

    d.secao("Para que serve")
    d.lista([
        "Consultar manuais de equipamentos, normas, procedimentos internos e livros técnicos sem folhear centenas de páginas.",
        "Criar agentes especializados, como Suporte técnico, Comercial ou RH, cada um respondendo só com a base dele.",
        "Atender clientes pelo WhatsApp com um agente que responde com fonte e passa a conversa para uma pessoa quando não sabe.",
        "Dar a uma equipe um ponto único de consulta, em que cada resposta pode ser conferida no documento original.",
        "Estudar um livro complexo fazendo perguntas e indo direto à página que trata do assunto.",
    ])

    d.secao(f"O que há de novo na {VERSAO}")
    d.p(f"A {VERSAO} deixa a conversa mais natural e a IA local mais inteligente e mais rápida. O Nexo entende gírias e "
        "jeitos de falar de cada região e responde ao \"tudo bem?\" como gente. A IA local raciocina nas perguntas difíceis, "
        "responde no formato que a pergunta pede, confere os valores que escreveu contra os documentos e escolhe sozinha o tamanho da "
        "resposta, o contexto e o modelo para tentar responder em até 35 segundos (veja IA local automática, no capítulo "
        "de arquitetura).")
    d.cartoes([
        ("Tempo-alvo de 35 s", "pela velocidade medida",
         "Mede o computador ao abrir e a cada resposta e ajusta resposta, contexto e modelo; se não couber, passa um "
         "pouco, sem cortar."),
        ("Raciocínio nas difíceis", "perfil Completo",
         "Contas, comparações e perguntas com várias partes ligam o modo de pensar do Qwen quando cabe no tempo-alvo."),
        ("Resposta no formato certo", "por tipo de pergunta",
         "Valor primeiro em “quanto”, Sim ou Não em “posso”, passos em “como”, lado a lado em comparações e a conta em uma "
         "linha."),
        ("Conferência anti-invenção", "valores e citações",
         "Um valor que não está nos trechos troca a resposta pelas frases dos documentos; citações inexistentes saem."),
        ("Mais contexto só quando precisa", "perfil Completo",
         "Perguntas difíceis recebem até 2 trechos a mais e 5.200 caracteres; as simples vão enxutas, com 2.600."),
        ("Resposta limpa", "trechos só no painel",
         "Sem números de citação no texto; os trechos abrem na barra lateral só ao clicar em Ver N trechos."),
        ("Pergunta primeiro", "indexação em pausa",
         "Enquanto o Nexo responde, a indexação pausa entre lotes de 32 trechos e volta quando a resposta termina."),
        ("Respostas focadas e completas", "listas, recomendações, definições",
         "Listas vêm completas, recomendações trazem a opção indicada e as alternativas, e trechos de outro assunto saem."),
        ("Continuação de verdade", "“e no Python?”",
         "Troca só o assunto principal da pergunta anterior e busca de novo, sem ficar preso no tema antigo."),
        ("IA local mais rápida", "Qwen sem pensar escondido",
         "Qwen 3 e 3.5 respondem com o pensamento desligado no prompt; perguntas simples têm limite de 400 tokens."),
        ("Reindexação incremental", "vetores reaproveitados",
         "Ao reindexar, só os trechos novos ou alterados passam pelo modelo de embeddings."),
        ("Leitura de PDF mais limpa", "cabeçalhos e rodapés fora",
         "Linhas repetidas em quase todas as páginas saem do texto; C#, C++ e .NET viram termos de busca."),
        ("Nexo no menu Iniciar", "pelo Nexo.exe",
         "O Nexo.exe cria o atalho no menu Iniciar e o Nexo aparece na pesquisa do Windows."),
        ("Ícone do Nexo", "pelo Nexo.exe",
         "A janela aberta pelo código-fonte e a barra de tarefas mostram o ícone do Nexo, e não o do Python."),
        ("Conversa como gente", "“tudo bem?”",
         "Responde como está sem repetir a apresentação, entende insistência, não repete frases e acompanha o tom."),
        ("Gírias e regionalismos", "“coé”, “bah”, “uai”",
         "Cumprimentos de todo o Brasil, elogios, reclamações e risadas; “50 conto” e “busão” viram reais e ônibus."),
    ])
    d.p("Na 3.3.0, um cumprimento como \"olá bom dia\" passou a receber um cumprimento de volta, sem busca e sem misturar "
        "assuntos dos documentos; mensagens sem assunto passaram a pedir a dúvida; a IA local ganhou os perfis Automático, "
        "Leve e Completo (seção 2.2), com o modelo completo baixado em segundo plano; e o `Nexo.exe` ganhou uma janela de "
        "instalação própria, sem terminal (seção 2.8).")
    d.p("Na 3.2.0, chegou o `Nexo.exe` na raiz do projeto: um inicializador que abre o Nexo direto da pasta do "
        "código-fonte, sem instalador e sem digitar comandos. Na primeira vez, ele cria o `.venv`, instala as "
        "dependências e compila a interface numa janela de progresso; nas próximas, abre direto e só refaz a etapa "
        "que mudou (seção 2.8).")
    d.p("Na 3.1.1, a logo foi corrigida: o traço fino do N passou a fechar os cantos, encostando no topo da haste "
        "esquerda e na base da direita, e a haste direita deixou de ser cortada na tela. O restante desta seção resume "
        "o que chegou na 3.1.")
    d.p("A versão 3.1 muda como o Nexo entende as perguntas e como alimenta os agentes. O alvo são pessoas comuns: "
        "quem escreve com gíria, abreviação, erro de digitação e sem usar as palavras do documento. A configuração "
        "também ficou automática: basta abrir o Nexo, enviar os arquivos e perguntar.")
    d.cartoes([
        ("Entende o jeito de falar", "gíria, abreviação, erro",
         "“qto custa a 2 via do boleto?”, “minha net caiu” e “vcs atende sabado?” viram a pergunta certa antes da busca."),
        ("Busca híbrida", "significado + palavras",
         "A busca por significado e a busca por palavras (BM25) rodam juntas e são somadas por Reciprocal Rank Fusion."),
        ("Corrige erros de digitação", "pelo vocabulário da base",
         "“mensalidadi”, “multta” e “reembolço” são corrigidos para palavras que existem nos documentos."),
        ("Sinônimos do atendimento", "dicionário de conceitos",
         "“pagar” acha boleto e fatura, “cancelar” acha rescisão, “chefe” acha gestor."),
        ("Confere antes de responder", "cobertura da pergunta",
         "O Nexo mede quanto da pergunta os trechos cobrem e só recusa quando o assunto de fato não está na base."),
        ("IA local automática", "sem instalar nada à mão",
         "Escolhe um modelo leve (Qwen) pelo computador, liga o Ollama, baixa o modelo e instala o Ollama se faltar."),
        ("Respostas rápidas", "prompt enxuto",
         "Trechos menores (300) e contexto de 4096 tokens; sem IA, a resposta sai dos documentos em milissegundos."),
        ("Sempre responde", "plano B extrativo",
         "Se o modelo falhar, demorar ou não existir, o Nexo monta a resposta com as frases certas dos documentos."),
        ("Pasta do Nexo", "Documentos\\Nexo",
         "Arquivos colocados na pasta entram sozinhos; cada subpasta vira uma base com o próprio assistente."),
        ("Arrastar para a janela", "qualquer tela",
         "Solte arquivos em qualquer lugar do Nexo: vão para a base aberta, a do chat ou o Acervo geral."),
        ("Trechos por seção", "títulos respeitados",
         "A divisão respeita títulos e seções, e cada trecho guarda a seção de onde veio."),
        ("Pergunta de seguimento", "“e no sábado?”",
         "Perguntas curtas usam o assunto da anterior sem chamada extra ao modelo."),
        ("Cache de respostas", "perguntas repetidas",
         "A mesma pergunta na mesma base volta na hora; enviar ou retirar arquivos limpa o cache."),
        ("Reindexa sozinho", "na abertura",
         "Documentos indexados pela versão anterior são refeitos em segundo plano, sem sair do ar."),
        ("Teste de chatbots", "scripts/testar_chatbots.py",
         "139 perguntas simples, intermediárias e complexas, com gíria e erro, em três bases de exemplo."),
    ])
    d.p("**Na 3.0.0**, o Nexo virou um aplicativo para Windows: instalador `Nexo-Setup.exe` por usuário, janela própria "
        "sobre o WebView2, painel só na janela, base e agente de teste prontos, PDFs abertos na página citada, "
        "restauração de backup pela tela, instância única, dados em `%LOCALAPPDATA%\\Nexo`, release automática, tema "
        "claro e escuro, zoom de 75%, respostas com uma chamada ao modelo e conversa natural (oi, obrigado).")
    d.p("**Na 2.4.0**, vieram o assistente de configuração, o provedor de IA e as chaves pela tela com teste de conexão, a "
        "troca segura de embeddings, o widget para sites, a API compatível com OpenAI, o backup automático e a lista de "
        "primeiros passos.")
    d.p("**Na 2.3.0**, vieram os ajustes pela tela, o diagnóstico, a manutenção e o backup, o registro de atividades, a "
        "base de teste, a importação por link, os trechos indexados, as conversas fixadas, as perguntas sugeridas, as "
        "respostas prontas do WhatsApp, o painel por agente, as chaves com permissão e validade, o limite de perguntas, "
        "o CORS, os logs em JSON, as métricas do Prometheus e o Docker.")
    d.p("**Na 2.2.0**, as respostas passaram a aparecer enquanto são escritas, com Parar e Refazer; vieram as contas pela "
        "tela, as sessões encerradas na troca de senha, os formatos EPUB, PPTX, XLSX e ODT, as ações em lote, a busca no "
        "conteúdo das conversas, o CSV do painel e os webhooks com nova tentativa.")
    d.p("**Na 2.1.0**, o Nexo virou uma plataforma de agentes: agentes com instruções próprias, bases de conhecimento, "
        "textos digitados direto na base, chats com vários agentes em abas ou lado a lado, atendimento pelo WhatsApp "
        "(Evolution API, API oficial ou simulador), a aba Integrar de cada base, o tutorial de primeiro acesso e a "
        "migração automática dos bancos da 2.0.")

    d.secao("O que o projeto entrega")
    d.p("O Nexo é entregue como estrutura pronta: interfaces, arquitetura, banco de dados e documentação. Quem instala "
        "decide quais arquivos enviar, quais modelos usar, qual número de WhatsApp conectar e onde hospedar. Nenhum "
        "documento real ou dado pessoal vem no repositório; o único PDF incluído é um manual fictício para testes.")
    d.tabela(["Camada", "Tecnologia", "Papel"], [
        ("Aplicativo", "pywebview sobre o WebView2, PyInstaller, Inno Setup", "Janela do Windows, servidor interno em "
         "127.0.0.1, instância única, instalador com menu Iniciar, pesquisa do Windows e desinstalador"),
        ("Interface", "React 19, TypeScript, Vite", "Telas de entrada, tutorial, conversas, chats com agentes, agentes, "
         "bases, WhatsApp, busca, documentos, painel, integrações e sistema"),
        ("API", "Python 3.11+, FastAPI, Uvicorn", "Rotas REST, respostas em streaming (SSE), autenticação por sessão ou "
         "chave de API, envio de arquivos, fila de indexação e webhook do WhatsApp"),
        ("Pipeline de dados", "LlamaIndex, pypdf", "Leitura dos arquivos, divisão em trechos, busca e montagem das respostas"),
        ("Banco vetorial", "ChromaDB (padrão) ou Qdrant", "Embeddings dos trechos e metadados de origem"),
        ("Embeddings", "HuggingFace, OpenAI ou Ollama", "Transformam texto em vetores para a busca semântica"),
        ("Reranking", "Cross-encoder HuggingFace ou Cohere Rerank", "Reordenam os candidatos antes de chegarem ao modelo"),
        ("Modelo de linguagem", "Ollama (local), OpenAI ou serviços compatíveis (Groq, OpenRouter, Gemini, LM Studio)",
         "Redige a resposta a partir dos trechos, seguindo as instruções do agente"),
        ("Banco relacional", "SQLAlchemy com SQLite (padrão), PostgreSQL, MySQL ou SQL Server", "Bases, documentos, "
         "agentes, conversas, mensagens, fontes, avaliações, chaves, webhooks e WhatsApp"),
        ("Contas", "Arquivo JSON com bcrypt, sessões JWT com versão", "Login pré-definido, cadastro próprio, gestão pelo "
         "administrador, encerramento de sessões e tutorial visto"),
        ("Integrações", "Widget para sites, API compatível com OpenAI, chaves nxk_ com permissão e validade, webhooks com "
         "HMAC-SHA256", "O agente no site, em ferramentas de automação e em outros sistemas, e avisos de eventos"),
        ("Operação", "Assistente, ajustes e segredos em data/, backup automático, restauração pela tela, auditoria, logs "
         "JSON, Prometheus e CLI", "Configurar sem reiniciar, diagnosticar, manter, fazer backup e acompanhar o Nexo"),
        ("WhatsApp", "Evolution API v2, WhatsApp Cloud API da Meta ou simulador", "Receber mensagens de clientes e "
         "responder pelo agente ou por uma pessoa"),
    ], larguras=["20%", "33%", "47%"])

    d.secao("Funcionalidades")
    d.lista([
        "Assistente de configuração no primeiro acesso: senha nova, inteligência com teste de conexão, acesso, "
        "backup e lista de próximos passos.",
        "Provedor de IA, modelos, endereços e chaves escolhidos pela tela, com teste de conexão e troca de embeddings com "
        "reindexação automática.",
        "Widget para sites e API compatível com OpenAI para levar os agentes a qualquer site e ferramenta.",
        "Backup automático com rotação e download pela tela.",
        "Bases de conhecimento com PDF, DOCX, ODT, EPUB, PPTX, XLSX, TXT, MD, CSV, JSON e HTML, enviados por arrastar e "
        "soltar, vários de uma vez, com limite de tamanho e bloqueio de duplicados por SHA-256 dentro de cada base.",
        "Textos digitados direto na base, editáveis a qualquer hora; ao salvar, o texto é reindexado.",
        "Mover um item de uma base para outra sem reindexar; excluir apaga o arquivo e todos os vetores dele. Na tela "
        "Documentos, as três ações também valem para vários itens selecionados.",
        "Agentes com instruções próprias, saudação, resposta quando não souber, cor e opção de citar as fontes no WhatsApp.",
        "Chats com vários agentes ao mesmo tempo, em abas ou lado a lado, cada um consultando só a própria base.",
        "Respostas escritas ao vivo, com o botão Parar, e Refazer em cada resposta.",
        "Caixa de entrada do WhatsApp com filtros, resposta automática do agente, passagem para atendente, sugestão de "
        "resposta e simulador.",
        "Indexação em segundo plano com os estados Na fila, Indexando, Pronto e Falhou. A tela se atualiza sozinha.",
        "Conversas salvas por usuário, com título automático, renomeação, exclusão, filtro pelo título e pelo conteúdo "
        "e exportação em Markdown ou JSON.",
        "Citações [n] clicáveis que abrem o trecho usado, com os termos da pergunta destacados, e o PDF na página certa.",
        "Resposta padrão quando nada relevante é encontrado, que cada agente pode trocar pela própria frase.",
        "Busca direta nos trechos, de todo o acervo ou de uma base, sem o modelo de linguagem.",
        "Avaliação de cada resposta e painel de qualidade com as perguntas que ficaram sem resposta e exportação em CSV.",
        "Integrações por chave de API, pergunta direta em `/api/ask` (também para um agente) e webhooks assinados, com "
        "eventos do WhatsApp e nova tentativa automática.",
        "Contas com troca de senha que encerra as outras sessões, Sair dos outros dispositivos, nome editável e, para "
        "administradores, criação de contas e redefinição de senha.",
        "Tutorial no primeiro acesso, paleta de comandos `Ctrl + K`, tema claro ou escuro em todas as telas e layout para celular.",
        "Ajustes do pipeline pela tela, diagnóstico, manutenção, backup e registro de atividades para administradores, "
        "também pela linha de comando `python -m nexo`.",
        "Importação de páginas e arquivos por link, visualização dos trechos indexados e uma base de teste pronta.",
        "Conversas fixadas, rascunho guardado, impressão da conversa e comentário na avaliação \"não ajudou\".",
        "Perguntas sugeridas e duplicação de agentes, respostas prontas no WhatsApp e painel de qualidade por agente.",
        "Chaves de API com permissão e validade, limite de perguntas por minuto, CORS e métricas para o Prometheus.",
    ])

    d.secao("Identidade visual")
    d.p(f"A {VERSAO} mantém a identidade \"caixa única\", a mesma do painel Bento (Data-Driven-Admin-Panel), adotada na "
        "1.5.0. As telas novas (as abas de Sistema e conta, os trechos indexados, as respostas prontas e os atalhos) "
        "usam os mesmos materiais: tampa preta para os resumos, paredes finas, pontos de cor para a situação.")
    d.tabela(["Elemento", "Como ficou"], [
        ("Mesa", "Fundo, menu lateral e cabeçalhos no mesmo tom #F5F4F4, sem bordas"),
        ("Caixa", "Conversas, listas e painéis dividem paredes finas de 1 px dentro de caixas brancas de cantos arredondados"),
        ("Tampa", "Os resumos (acervo, base escolhida, caixa de entrada do WhatsApp, números do painel) e a lateral da "
         "tela de entrada ficam no bloco preto"),
        ("Tipografia", "Títulos e números em Bricolage Grotesque fina e condensada, textos em Instrument Sans, código em "
         "IBM Plex Mono"),
        ("Agentes", "Cada agente tem uma cor de destaque, usada só no selo com a inicial; o resto da tela continua em "
         "preto e branco"),
        ("Status", "Um ponto de cor e o texto neutro: verde para Pronto, azul para Indexando, cinza para Na fila, "
         "vermelho para Falhou"),
        ("Temas", "Claro ou escuro, com o botão em todas as telas (inclusive a entrada); sem escolha, segue o Windows. O escuro usa os mesmos materiais em tons escuros"),
        ("Paleta", "#FFFFFF, #4D4B4B, #000000, #333232 e #BAB7B6; a logo é sempre em preto e branco"),
        ("Logo", "Um N numa caixa de cantos arredondados: duas hastes largas ligadas por um traço diagonal fino, que "
         "sai do topo da haste esquerda e chega à base da direita com os cantos fechados. Branco sobre preto no tema "
         "claro e o inverso no escuro"),
    ], larguras=["20%", "80%"])


def instalacao(d):
    d.capitulo("Instalação",
               "Este capítulo leva do instalador à primeira pergunta respondida. O Nexo é um aplicativo para Windows: "
               "instala por usuário, abre numa janela própria e já vem com uma base e um agente de teste.")
    d.secao("Pré-requisitos")
    d.tabela(["Item", "Versão", "Para quê"], [
        ("Windows", "10 (1809) ou 11, 64 bits", "O aplicativo e o instalador"),
        ("Microsoft Edge WebView2", "Já vem no Windows 11 e nos Windows 10 atualizados", "Mostrar a janela do Nexo"),
        ("Ollama", "Ligado e configurado pelo Nexo; instalado com um clique se faltar", "A IA local e gratuita que "
         "escreve as respostas, com um modelo Qwen leve escolhido e baixado pelo Nexo"),
        ("Espaço em disco", "Cerca de 6 GB", "Aplicativo, modelos de embeddings e reranking e o modelo da IA local"),
        ("Memória", "8 GB ou mais", "Com 16 GB e 8 núcleos, o Nexo usa um modelo um pouco maior"),
        ("Internet", "Na primeira abertura", "Baixar o modelo da IA local e os modelos de embeddings e reranking"),
        ("WhatsApp (opcional)", "Evolution API v2 ou conta Meta", "Atender clientes pelo WhatsApp (capítulo 6)"),
    ], larguras=["23%", "30%", "47%"])
    d.nota("Sem placa de vídeo?", "Não precisa. A IA local usa um modelo pequeno, feito para rodar no processador, e "
           "os embeddings e o reranker também rodam bem em CPU. Enquanto a IA local não está pronta, o Nexo responde "
           "com as frases dos próprios documentos. Para usar OpenAI, Groq, OpenRouter, Gemini ou outro serviço, troque "
           "no assistente de configuração (seção 3.7).")

    d.secao("Caminho rápido")
    d.passos([
        "Baixe o `Nexo-Setup-<versão>.exe` em **Releases** no GitHub e abra. Se aparecer \"O Windows protegeu o "
        "computador\", clique em **Mais informações › Executar assim mesmo**: o instalador não tem assinatura digital.",
        "Siga o instalador. Ele não pede administrador, instala em `%LOCALAPPDATA%\\Programs\\Nexo` e termina abrindo o Nexo.",
        "Abra o Nexo pela pesquisa do Windows (digite **Nexo**), pelo menu Iniciar ou por `Win + R` › `nexo`.",
        "Entre com `admin` / `Nexo@2026` e escolha uma senha nova.",
        "Abra **Chats com agentes**, escolha o **Agente de teste** e pergunte do seu jeito, por exemplo, \"qto tempo "
        "dura a garantia?\".",
        "Para os seus documentos, arraste os arquivos para a janela do Nexo ou coloque-os em **Documentos\\Nexo**.",
    ])
    d.p("Na primeira abertura, o Nexo cria a pasta de dados, a **Base de teste** com os arquivos de exemplo (PDF, Markdown, "
        "HTML, CSV, TXT e JSON) e o **Agente de teste**, coloca os arquivos na fila de indexação e marca o assistente de "
        "configuração como concluído, com a **IA local automática** como modelo. O modelo de embeddings é baixado do "
        "HuggingFace na primeira indexação e o reranker na primeira pergunta; depois, tudo roda offline. O assistente "
        "continua em Sistema e conta › Visão geral › **Abrir o assistente**.")
    d.sub("A IA local se configura sozinha [[novo]]")
    d.passos([
        "Ao abrir, o Nexo procura o Ollama em `http://localhost:11434`. Se ele estiver instalado e desligado, o Nexo o "
        "liga em segundo plano, sem janela.",
        "Escolhe o modelo pelo perfil da IA local. No **Automático** (padrão), decide pelo computador: `qwen3.5:4b` com "
        "16 GB de memória e 8 núcleos ou mais; `qwen3.5:2b` nos demais. No **Leve**, usa o `qwen3.5:2b`; no "
        "**Completo**, o `qwen3.5:4b`. Se um deles já estiver baixado, ou outro modelo leve conhecido, usa esse.",
        "No **Completo**, se o `qwen3.5:4b` ainda não estiver baixado, o Nexo o baixa em segundo plano e continua "
        "respondendo com o modelo atual até terminar; se o download falhar, tenta de novo em 30 minutos.",
        "Se nenhum servir, baixa o modelo escolhido, com o progresso na bolinha do menu e em Sistema e conta › "
        "**Inteligência das respostas**. Se o download falhar, tenta `qwen2.5:3b` ou `qwen2.5:1.5b`.",
        "Se o Ollama não estiver instalado, o administrador clica em **Instalar a IA local**: o Nexo baixa o instalador "
        "oficial, confere a assinatura digital da Ollama e instala sem perguntas.",
        "Enquanto isso, e sempre que o modelo falhar ou demorar, as respostas saem direto dos documentos, com fonte.",
    ])
    d.p("Quem já usava o Llama 3.1 na 3.0 passa sozinho para a IA local automática, que responde em poucos segundos "
        "num computador comum. Um modelo escolhido à mão em Ajustes, diferente do `llama3.1`, é mantido.")

    d.secao("Onde ficam os arquivos")
    d.tabela(["Pasta", "Conteúdo"], [
        ("`%LOCALAPPDATA%\\Programs\\Nexo`", "O aplicativo: `Nexo.exe` e as bibliotecas em `_internal`. Atualizar "
         "substitui só esta pasta"),
        ("`%LOCALAPPDATA%\\Nexo\\data`", "Banco, contas, ajustes, segredos, arquivos enviados, vetores e backups "
         "automáticos (a pasta `data` do Banco-de-Dados-Nexo.pdf)"),
        ("`%LOCALAPPDATA%\\Nexo\\modelos`", "Modelos baixados do HuggingFace"),
        ("`%LOCALAPPDATA%\\Nexo\\logs`", "`nexo.log`, com os registros do aplicativo e do servidor interno"),
        ("`%LOCALAPPDATA%\\Nexo\\.env`", "Opcional: variáveis avançadas, no formato do `.env.example`"),
        ("`%LOCALAPPDATA%\\Nexo\\janela`", "Dados da janela (WebView2): preferências e cache da interface"),
        ("`%LOCALAPPDATA%\\Nexo\\janela.json`", "Tema escolhido, usado na tela de abertura e na barra de título"),
    ], larguras=["40%", "60%"])
    d.p("Desinstalar, em Configurações › Aplicativos, remove o programa e pergunta se os dados também devem ser apagados; "
        "a resposta padrão é manter.")

    d.secao("Primeiro acesso")
    d.p("O login pré-definido é criado quando não há nenhum administrador, como na primeira abertura. Ao entrar com ele, o "
        "Nexo exige uma senha nova antes de qualquer outra tela: até a troca, a API recusa as ações dessa sessão "
        "com 403 `PASSWORD_CHANGE_REQUIRED`. Depois, o tutorial mostra o caminho: base de conhecimento, agente, chats e "
        "WhatsApp.")
    d.lado(["A tela de senha pede só a senha nova e a confirmação. A senha precisa ter de 8 a 72 caracteres, "
            "com letras e números, sem conter o nome de usuário.",
            "A sessão vale enquanto a janela estiver aberta: ao fechar e abrir o Nexo, entre de novo."],
           "tela-assistente-senha.png", "A senha nova do administrador no primeiro acesso.")
    d.tabela(["Usuário", "Senha", "Perfil", "Pode"], [
        ("`admin`", "`Nexo@2026`", "Administrador", "Tudo: excluir conteúdo de outras pessoas, ver o painel de todos, "
         "criar e gerenciar contas, redefinir senhas, restaurar backups, webhooks e conexões do WhatsApp"),
        ("contas novas", "definida no cadastro ou pelo administrador", "Usuário", "Criar bases e agentes, enviar arquivos, "
         "conversar, atender no WhatsApp, buscar, ver o próprio painel e criar as próprias chaves"),
    ], larguras=["16%", "19%", "15%", "50%"])

    d.secao("Atualizando o aplicativo")
    d.passos([
        "Baixe o instalador da versão nova em Releases.",
        "Feche o Nexo e abra o instalador. Ele fecha o Nexo sozinho se ainda estiver aberto, troca os arquivos do "
        "programa e não mexe em `%LOCALAPPDATA%\\Nexo`.",
        "Abra o Nexo. A migração automática do banco roda na abertura, como nas versões anteriores.",
    ])

    d.secao("Vindo da 2.x")
    d.p("Até a 2.4, o Nexo rodava pelo código-fonte, com os dados na pasta `data` do projeto. Para levar tudo para o "
        "aplicativo:")
    d.passos([
        "Na pasta do projeto antigo, gere um backup: `python -m nexo backup --saida nexo.zip` (ou **Baixar backup** em "
        "Sistema e conta › Manutenção).",
        "Instale e abra o Nexo e entre como administrador.",
        "Em Sistema e conta › Manutenção, clique em **Restaurar backup** e escolha o `nexo.zip`.",
        "Confirme. O Nexo fecha, guarda os dados da primeira abertura numa cópia ao lado da pasta de dados e abre de novo "
        "com o backup. Os documentos são reindexados sozinhos.",
    ])
    d.p("O `.env` antigo não é copiado: os ajustes feitos pela tela vêm no backup (`ajustes.json` e `segredos.json`). Se "
        "o `.env` tinha variáveis próprias, copie as linhas para `%LOCALAPPDATA%\\Nexo\\.env`.")

    d.secao("Gerar o instalador")
    d.p("Publicar uma release no GitHub dispara o workflow `.github/workflows/desktop.yml`, que roda num Windows do GitHub, "
        "gera o instalador e o anexa à release. Para gerar no próprio computador, com Python 3.12 e Node.js 22:")
    d.codigo("powershell -ExecutionPolicy Bypass -File desktop\\build.ps1", rotulo="PowerShell, na pasta do projeto")
    d.tabela(["Etapa", "O que acontece"], [
        ("Ambiente", "Cria `.venv-build` e instala `requirements.txt` e `desktop/requisitos-build.txt` (PyInstaller fixado)"),
        ("Interface", "`npm ci` e `npm run build` em `frontend`"),
        ("Empacotamento", "`desktop/nexo.spec` monta `dist\\Nexo\\Nexo.exe` com a interface, os exemplos, o ícone e a "
         "versão do arquivo"),
        ("Verificação", "`Nexo.exe verificar` confere os módulos, o servidor interno, o painel fechado fora da janela, o "
         "login, a indexação da base de teste, uma resposta com fonte e a abertura de arquivo; qualquer falha para o build"),
        ("Instalador", "`desktop/nexo.iss` gera `desktop\\saida\\Nexo-Setup-<versão>.exe` com o Inno Setup, instalado "
         "pelo winget se faltar"),
    ], larguras=["22%", "78%"])
    d.p("Com `-SemInstalador`, o script para no `Nexo.exe`, que já abre direto, sem instalar.")

    d.secao("Pela pasta do projeto (Nexo.exe)", novo=True)
    d.p("O `Nexo.exe` da raiz do projeto abre o Nexo direto do código-fonte, sem instalar e sem digitar comandos. "
        "Precisa do Python 3.11+ de 64 bits (de preferência o 3.12) e do Node.js 20.19+. Se o Windows mostrar \"O "
        "Windows protegeu o computador\", clique em **Mais informações › Executar assim mesmo**: o executável não é "
        "assinado digitalmente.")
    d.passos([
        "Dê dois cliques no `Nexo.exe` da pasta do projeto.",
        "Na primeira vez, sem abrir nenhum terminal, a janela de instalação do Nexo cria o `.venv`, instala o "
        "`requirements.txt` e compila a interface em `frontend/dist`, mostrando cada etapa, o tempo, a barra de progresso "
        "e o que está acontecendo agora. Leva alguns minutos.",
        "O Nexo abre na janela do aplicativo, com os dados em `data/` e o `.env` da pasta do projeto.",
        "Nas próximas vezes, abre direto. Depois de atualizar o projeto, o inicializador refaz só a etapa necessária.",
        "Já na primeira abertura, o `Nexo.exe` cria o atalho **Nexo** no menu Iniciar do usuário (com o ícone do Nexo), e "
        "o Nexo passa a aparecer na pesquisa do Windows. Se a pasta do projeto mudar de lugar, o atalho é refeito; um "
        "atalho que já aponte para outro Nexo existente, como o instalado, é mantido.",
    ])
    d.tabela(["Situação", "O que o Nexo.exe faz"], [
        ("`.venv` ausente ou `requirements.txt` alterado", "Cria o ambiente (procura `py -3.12`, `py -3.13`, `py -3.11` e "
         "`python`) e instala as dependências"),
        ("`frontend/dist` ausente ou arquivo da interface alterado", "Roda `npm ci` e `npm run build` em `frontend`"),
        ("Falta o Python ou o Node.js", "Mostra **Baixar o Python** ou **Baixar o Node.js** e **Tentar de novo**, que "
         "relê o `PATH` do Windows depois da instalação"),
        ("Falha de internet ou de compilação", "Mostra o motivo, **Ver detalhes** com o registro e **Tentar de novo**"),
        ("O Nexo fechou ao abrir", "Mostra o código de saída e aponta `.venv\\nexo-inicio.log` e "
         "`%LOCALAPPDATA%\\Nexo\\logs\\nexo.log`"),
        ("Fora da raiz do projeto", "Avisa que precisa ficar junto do `requirements.txt` e das pastas `nexo` e `frontend`"),
    ], larguras=["38%", "62%"])
    d.tabela(["Parte da janela", "O que mostra ou faz"], [
        ("Etapas", "Ambiente Python, Dependências do Python, Interface e Abrir o Nexo, com o tempo de cada uma; as que não "
         "precisam ser refeitas aparecem como \"já pronto\""),
        ("Barra e linha de detalhe", "O avanço estimado e o que está acontecendo agora, em português (\"Baixando "
         "torch…\", \"Instalando os pacotes no .venv\"), com o tempo total"),
        ("**Ver detalhes**", "Abre no Bloco de Notas o registro completo, em `%LOCALAPPDATA%\\Nexo\\logs\\instalacao.log`"),
        ("**Cancelar** ou fechar", "Pede confirmação e encerra o pip, o npm e tudo o que eles abriram; o que já foi baixado "
         "fica guardado para a próxima vez"),
        ("Aparência", "Tema claro ou escuro, como no Nexo ou no Windows, nítida em qualquer escala de tela, sem pedir "
         "administrador"),
    ], larguras=["30%", "70%"])
    d.p("O inicializador guarda a assinatura do `requirements.txt` em `.venv\\nexo-python.txt` e a da pasta `frontend` "
        "(sem `node_modules` e `dist`) em `frontend\\dist\\.nexo-interface`. O Nexo instalado e o da pasta do projeto "
        "usam a mesma trava de instância única: abra um de cada vez.")
    d.p("O código fica em `desktop/iniciador.c`, com o ícone, o manifesto e a versão em `desktop/iniciador.rc`. Para gerar "
        "o binário de novo, em qualquer sistema:")
    d.codigo("""
python -m pip install ziglang
python scripts/gerar_iniciador.py
""")

    d.secao("Pelo código-fonte")
    d.codigo("""
python -m venv .venv
.venv\\Scripts\\activate
pip install -r requirements.txt
cd frontend
npm install
npm run build
cd ..
python -m nexo
""")
    d.p("`python -m nexo` abre a mesma janela do aplicativo, com os dados em `data/` (ou na pasta de `NEXO_DATA_DIR`) e o "
        "`.env` da pasta atual. Para mexer na interface com recarga automática, deixe o Nexo aberto e rode `npm run dev` "
        "em `frontend`.")


def configuracao(d):
    d.capitulo("Configuração",
               "Quase tudo se configura pela tela, com o servidor no ar: o assistente de configuração no primeiro acesso e "
               "a aba Sistema e conta › Ajustes depois (seções 3.7 e 3.8). O arquivo .env continua valendo como base, e é "
               "nele que ficam o banco, o banco vetorial e a segurança do servidor interno. No aplicativo instalado, ele fica "
               "em %LOCALAPPDATA%\\Nexo\\.env; pelo código-fonte, na pasta do projeto.")
    d.secao("Modos prontos")
    d.tabela(["Modo", "Linhas no .env", "Quando usar"], [
        ("Automático (padrão)", "`NEXO_LLM_PROVIDER=auto` `NEXO_LLM_MODEL=auto` `NEXO_LOCAL_AI_AUTO=true` "
         "`NEXO_EMBED_PROVIDER=huggingface` `NEXO_RERANKER=huggingface`", "Abrir e usar: o Nexo liga o Ollama, escolhe e "
         "baixa um modelo leve; nada sai da máquina"),
        ("Rápido sem placa de vídeo", "`NEXO_LLM_PROVIDER=compativel` "
         "`NEXO_OPENAI_BASE_URL=https://api.groq.com/openai/v1` `NEXO_LLM_MODEL=openai/gpt-oss-20b` `OPENAI_API_KEY=sua-chave`",
         "Respostas em poucos segundos sem pesar no computador; os trechos relevantes vão para a nuvem do Groq"),
        ("Ollama com modelo fixo", "`NEXO_LLM_PROVIDER=ollama` `NEXO_LLM_MODEL=qwen3.5:4b`",
         "Escolher à mão o modelo local, por exemplo um maior num computador com placa de vídeo"),
        ("OpenAI", "`NEXO_LLM_PROVIDER=openai` `NEXO_LLM_MODEL=gpt-4o-mini` `OPENAI_API_KEY=sua-chave`",
         "Respostas mais elaboradas sem precisar de GPU"),
        ("Compatível com OpenAI", "`NEXO_LLM_PROVIDER=compativel` `NEXO_OPENAI_BASE_URL=https://api.groq.com/openai/v1` "
         "`NEXO_LLM_MODEL=nome-do-modelo` `OPENAI_API_KEY=sua-chave`", "Groq, OpenRouter, Gemini, LM Studio, vLLM ou "
         "LocalAI, com qualquer nome de modelo"),
        ("Embeddings da OpenAI", "`NEXO_EMBED_PROVIDER=openai` `NEXO_EMBED_MODEL=text-embedding-3-small` "
         "`NEXO_EMBED_QUERY_PREFIX=` `NEXO_EMBED_TEXT_PREFIX=`", "Acervos grandes, sem baixar modelos locais"),
        ("Reranking Cohere", "`NEXO_RERANKER=cohere` `COHERE_API_KEY=sua-chave`", "Melhor ordenação em vários idiomas sem "
         "custo de CPU"),
        ("Qdrant", "`NEXO_VECTOR_STORE=qdrant` `NEXO_QDRANT_URL=http://localhost:6333`", "Acervos com muitos milhares de "
         "trechos ou servidor dedicado"),
        ("Teste sem modelos", "`NEXO_EMBED_PROVIDER=hash` `NEXO_LLM_PROVIDER=extrativo` `NEXO_RERANKER=none` "
         "`NEXO_MIN_SIMILARITY=0.1`", "Validar a instalação e rodar os testes automatizados"),
    ], larguras=["20%", "50%", "30%"])
    d.p("Todos esses modos também se escolhem pela tela, sem editar o arquivo: o assistente de configuração e a aba Ajustes "
        "têm os mesmos provedores, com os endereços preenchidos e um botão para testar a conexão.")
    d.nota("Trocou o modelo de embeddings?", "Vetores de modelos diferentes não são comparáveis. O Nexo guarda em "
           "`data/vetores.json` qual modelo gerou os vetores; quando ele muda, pela tela ou pelo `.env`, os vetores antigos "
           "são apagados e o acervo inteiro volta para a fila de indexação sozinho. Enquanto a fila anda, as "
           "respostas ficam incompletas, por isso faça a troca fora do horário de uso.")

    d.secao("Todas as variáveis")
    d.tabela(["Variável", "Padrão", "Descrição"], [
        "Servidor e contas",
        ("`NEXO_HOST` / `NEXO_PORT`", "127.0.0.1 / 8000", "Endereço do servidor. Use 0.0.0.0 para aceitar acessos da rede"),
        ("`NEXO_DATA_DIR`", "data", "Pasta do banco SQLite, arquivos enviados, vetores locais e usuários"),
        ("`NEXO_SECRET`", "gerado", "Chave das sessões. Vazia: o Nexo cria data/.segredo"),
        ("`NEXO_TOKEN_HOURS`", "8", "Duração da sessão em horas (1 a 168)"),
        ("`NEXO_ALLOW_REGISTRATION`", "true", "Permite criar contas na tela de entrada. Desligado, só o administrador "
         "cria contas"),
        ("`NEXO_MAX_UPLOAD_MB`", "100", "Tamanho máximo de cada arquivo (1 a 2048)"),
        ("`NEXO_DATABASE_URL`", "vazio", "URL SQLAlchemy de outro banco relacional. Vazio: data/nexo.db"),
        ("`NEXO_WEBHOOK_TIMEOUT`", "5", "Tempo máximo de cada tentativa de entrega de webhook, em segundos (até 120)"),
        "Operação",
        ("`NEXO_RATE_LIMIT`", "60", "Perguntas e buscas por minuto por conta. Acima disso, HTTP 429 com Retry-After. 0 desliga"),
        ("`NEXO_RETENTION_DAYS`", "0", "Apaga conversas não fixadas sem atividade há mais dias que isso. 0 guarda para sempre"),
        ("`NEXO_LOG_LEVEL` / `_FORMAT`", "INFO / texto", "Nível dos registros e formato: texto ou json (uma linha JSON por evento)"),
        ("`NEXO_CORS_ORIGINS`", "vazio", "Sites liberados a chamar a API pelo navegador, separados por vírgula"),
        ("`NEXO_ALLOW_PRIVATE_URLS`", "false", "Permite importar links da rede interna (localhost, 10.x, 192.168.x)"),
        ("`NEXO_LINK_TIMEOUT`", "20", "Tempo máximo para baixar um link, em segundos"),
        ("`NEXO_REQUIRE_PASSWORD_CHANGE`", "true", "Exige a troca da senha padrão do admin antes de liberar a sessão"),
        ("`NEXO_BACKUP_HOURS` / `_KEEP`", "0 / 7", "Backup automático a cada N horas (0 desliga) e quantos guardar em data/backups"),
        ("`NEXO_WIDGET_RATE_LIMIT`", "10", "Perguntas por minuto de cada visitante em cada widget para sites"),
        "WhatsApp",
        ("`NEXO_PUBLIC_URL`", "vazio", "Endereço público do Nexo (https://…) usado na URL do webhook do WhatsApp e no código do widget"),
        ("`NEXO_WHATSAPP_HISTORY`", "6", "Mensagens anteriores do contato usadas pelo agente para entender a pergunta"),
        ("`NEXO_WHATSAPP_TIMEOUT`", "15", "Tempo máximo de cada chamada ao provedor do WhatsApp, em segundos"),
        "Modelo de linguagem",
        ("`NEXO_LLM_PROVIDER`", "auto", "auto (IA local automática), ollama, openai, compativel ou extrativo"),
        ("`NEXO_LLM_MODEL`", "auto", "Nome do modelo no provedor escolhido. Com ollama, auto também usa a escolha "
         "automática"),
        ("`NEXO_LOCAL_AI_AUTO`", "true", "Liga o Ollama, escolhe e baixa o modelo sozinho. Desligado, usa só o que já "
         "estiver instalado"),
        ("`NEXO_LOCAL_AI_PROFILE`", "auto", "Perfil da IA local: auto (pelo computador), leve (qwen3.5:2b) ou completo "
         "(qwen3.5:4b, com tempo limite de pelo menos 180 s)"),
        ("`NEXO_LOCAL_AI_TARGET`", "35", "Tempo-alvo de cada resposta da IA local, em segundos. O Nexo ajusta resposta, "
         "contexto e modelo pela velocidade medida para tentar caber nele, sem cortar quando passa"),
        ("`NEXO_LOCAL_AI_REASONING`", "true", "No perfil Completo, liga o modo de pensar do Qwen em contas, comparações e "
         "perguntas com várias partes, quando cabe no tempo-alvo"),
        ("`NEXO_LLM_TEMPERATURE`", "0.1", "Criatividade do modelo (0 a 1). Mantenha baixa"),
        ("`NEXO_LLM_TIMEOUT`", "90", "Tempo máximo de resposta do modelo, em segundos (até 600). Passou disso, a resposta "
         "sai dos documentos"),
        ("`NEXO_OLLAMA_URL`", "http://localhost:11434", "Endereço do Ollama. O Nexo só liga e baixa modelos num Ollama "
         "local"),
        ("`NEXO_OLLAMA_CONTEXT`", "automático", "Contexto do Ollama em tokens (num_ctx). Vazio usa de 4096 a 32768, conforme "
         "o tamanho e a quantidade de trechos; o máximo do modelo pede muita memória"),
        ("`NEXO_OLLAMA_KEEP_ALIVE`", "30m", "Tempo que o modelo do Ollama fica na memória depois de responder (30m, "
         "2h, 90s). -1 mantém sempre; 0 libera na hora, mas cada resposta volta a carregar o modelo"),
        ("`OPENAI_API_KEY`", "vazio", "Chave da OpenAI (também aceita NEXO_OPENAI_API_KEY)"),
        ("`NEXO_OPENAI_BASE_URL`", "vazio", "Endereço do serviço compatível (obrigatório com compativel) ou de um proxy da OpenAI"),
        "Embeddings e banco vetorial",
        ("`NEXO_EMBED_PROVIDER`", "huggingface", "huggingface, openai, ollama ou hash"),
        ("`NEXO_EMBED_MODEL`", "intfloat/multilingual-e5-small", "Modelo de embeddings"),
        ("`NEXO_EMBED_QUERY_PREFIX` / `_TEXT_PREFIX`", "\"query: \" / \"passage: \"", "Prefixos exigidos pela família "
         "E5. Deixe vazio em outros modelos"),
        ("`NEXO_VECTOR_STORE`", "chroma", "chroma ou qdrant"),
        ("`NEXO_COLLECTION`", "nexo_trechos", "Nome da coleção vetorial"),
        ("`NEXO_CHROMA_HOST` / `_PORT`", "vazio / 8001", "Servidor ChromaDB. Vazio: arquivos em data/chroma"),
        ("`NEXO_QDRANT_URL` / `_API_KEY`", "vazio", "Servidor Qdrant. Vazio: arquivos em data/qdrant"),
        "Reranking e recuperação",
        ("`NEXO_RERANKER`", "huggingface", "huggingface, cohere ou none"),
        ("`NEXO_RERANK_MODEL`", "cross-encoder/mmarco-mMiniLMv2-L12-H384-v1", "Cross-encoder multilíngue do HuggingFace"),
        ("`NEXO_COHERE_MODEL` / `COHERE_API_KEY`", "rerank-v3.5 / vazio", "Reranking da Cohere"),
        ("`NEXO_CHUNK_SIZE` / `_OVERLAP`", "300 / 40", "Tamanho dos trechos e sobreposição, em tokens. Cada seção do "
         "documento vira trechos próprios"),
        ("`NEXO_TOP_K`", "12", "Candidatos trazidos por cada busca (por significado e por palavras)"),
        ("`NEXO_TOP_N`", "4", "Trechos enviados ao modelo depois do reranking"),
        ("`NEXO_MIN_SIMILARITY`", "0.15", "Corte 1: similaridade de cosseno mínima para um trecho ser considerado"),
        ("`NEXO_MIN_RERANK_SCORE`", "0.1", "Corte 2: nota mínima do reranker, de 0 a 1 (a chance de o trecho responder). "
         "Um trecho abaixo dela ainda vale se cobrir a maior parte da pergunta"),
        ("`NEXO_HISTORY_TURNS`", "2", "Trocas anteriores que o modelo lê quando a pergunta depende delas (0 a 10)"),
        ("`NEXO_VERIFY_ANSWERS`", "false", "Liga a verificação de fidelidade, uma segunda chamada ao modelo"),
        "Pasta do Nexo",
        ("`NEXO_WATCH_DIR`", "auto", "Pasta vigiada. auto usa Documentos\\Nexo no aplicativo; um caminho usa essa pasta; "
         "vazio ou desligado não vigia nada"),
        ("`NEXO_READY_BASES`", "true", "Cria uma vez, na abertura, a base pronta Programação com o Guia de Programação"),
    ], larguras=["37%", "24%", "39%"])

    d.secao("Calibrando a precisão")
    d.lista([
        "**Respostas dizendo que não encontrou, mas a informação existe:** confira as notas na aba Testar. Se o trecho certo "
        "aparece com nota baixa, baixe `NEXO_MIN_RERANK_SCORE` (0.05); se ele nem aparece, aumente `NEXO_TOP_K` ou baixe "
        "`NEXO_MIN_SIMILARITY` (0.1). Escrever no documento a palavra que as pessoas usam (\"boleto\" ao lado de "
        "\"fatura\") também ajuda a busca por palavras.",
        "**Respostas misturando assuntos:** suba `NEXO_MIN_RERANK_SCORE` (0.3) e reduza `NEXO_TOP_N` para 3. Separar os "
        "assuntos em bases e agentes diferentes também ajuda.",
        "**Tabelas e listas longas cortadas:** aumente `NEXO_CHUNK_SIZE` para 512 ou 768 e reindexe.",
        "**Documentos com títulos:** títulos curtos antes de cada assunto (\"Segunda via\", \"Cancelamento\") fazem "
        "cada assunto virar trechos próprios, o que deixa as respostas mais certeiras.",
    ])
    d.nota("Antes de mexer:", "use a aba Testar da base (seção 4.6) ou a Busca nos trechos para ver as notas reais dos "
           "trechos, e o Painel de qualidade para acompanhar a taxa de resposta depois do ajuste. Para medir em vez de "
           "adivinhar, use `scripts/avaliar.py` e `scripts/testar_chatbots.py` (seções 10.2 e 10.3).")

    d.secao("Deixando as respostas mais rápidas")
    d.p("Quase todo o tempo de uma resposta é do modelo de linguagem, e boa parte dele vai em ler o prompt. Na 3.0, o "
        "Llama 3.1 de 8B recebia trechos de 512 tokens num contexto de 8 mil ou mais: num computador sem placa de vídeo, "
        f"cada resposta levava muito tempo e ocupava o processador inteiro. Na {VERSAO}, o Nexo faz a parte dele:")
    d.lista([
        "**Modelo pequeno por padrão:** a IA local automática usa um Qwen de 2B ou 4B, feito para rodar no processador.",
        "**Prompt enxuto:** trechos de 300 tokens, no máximo 2.600 caracteres de contexto, cada trecho resumido nas "
        "frases que tocam a pergunta e contexto de 4.096 tokens no Ollama.",
        "**Uma só chamada ao modelo** por pergunta, sem a etapa de “pensar”, com limite de 512 tokens por resposta e o "
        "modelo carregado antes da primeira pergunta e mantido na memória.",
        "**Cache:** a mesma pergunta na mesma base volta na hora.",
        "**Plano B:** passou de 90 segundos ou deu erro, a resposta sai das frases dos documentos, com fonte.",
        "**Tempo-alvo de 35 segundos:** a IA local mede a velocidade do computador e escolhe o tamanho da resposta, o "
        "contexto e o modelo para tentar caber nele (`NEXO_LOCAL_AI_TARGET`). Quando não cabe, responde do jeito mais "
        "rápido possível, sem cortar a resposta.",
    ])
    d.tabela(["Situação", "O que fazer", "Efeito"], [
        ("Computador comum, nada pode sair da máquina", "Nada: o modo Automático já usa um modelo leve",
         "Respostas em poucos segundos depois que o modelo carrega"),
        ("Sem placa de vídeo e os trechos podem ir para a nuvem", "Groq com `openai/gpt-oss-20b` (plano gratuito)",
         "Respostas em poucos segundos sem pesar no computador"),
        ("Computador fraco ou muito ocupado", "Provedor = sem modelo (extrativo)",
         "Respostas em milissegundos, montadas com as frases dos documentos"),
        ("Placa de vídeo NVIDIA", "Ollama com um modelo maior, como `qwen3.5:4b` ou `qwen3:8b`, em Modelo de linguagem",
         "Respostas mais elaboradas sem perder velocidade"),
        ("Vários usuários na empresa", "Um computador com placa de vídeo rodando o Ollama para todos",
         "Todos usam o mesmo modelo rápido; em cada Nexo, aponte o Endereço do Ollama para ele"),
        ("Memória apertada", "Manter o modelo do Ollama carregado = 0 ou 5m", "Libera a memória mais cedo; a próxima "
         "resposta volta a carregar o modelo"),
    ], larguras=["30%", "38%", "32%"])
    d.nota("Privacidade:", "com o Groq, o Gemini ou outro serviço em nuvem, os arquivos continuam no computador, mas os "
           "trechos relevantes de cada pergunta vão para o provedor. Confira se a política da empresa permite.")

    d.secao("Serviços externos")
    d.p("O Nexo usa ChromaDB local e SQLite por padrão, dentro da pasta de dados. Para usar serviços próprios, instale-os "
        "à parte e aponte o `.env` para eles:")
    d.codigo("""
NEXO_OLLAMA_URL=http://localhost:11434
NEXO_CHROMA_HOST=servidor-chroma
NEXO_VECTOR_STORE=qdrant
NEXO_QDRANT_URL=http://servidor-qdrant:6333
NEXO_DATABASE_URL=postgresql+psycopg://nexo:SENHA@servidor-postgres:5432/nexo
""")
    d.p("Para o PostgreSQL pelo código-fonte, instale `pip install \"psycopg[binary]\"`. A Evolution API, usada para "
        "conectar o próprio número de WhatsApp, roda num servidor próprio; siga a documentação do projeto para subi-la.")

    d.secao("Acesso pela rede")
    d.p("O painel do Nexo abre só na janela do aplicativo. O servidor interno ouve em `127.0.0.1`, numa porta livre a "
        "partir de `NEXO_PORT` (8000), e entrega a interface só para a janela, que recebe um cookie da sessão do "
        "aplicativo; num navegador, o mesmo endereço responde que o painel abre só pelo aplicativo.")
    d.p("A API, o widget, as rotas `/v1` e os webhooks continuam no servidor interno enquanto o Nexo está aberto. Para "
        "que outros sistemas, sites ou o WhatsApp alcancem esse servidor, defina `NEXO_HOST=0.0.0.0` no `.env`, libere a "
        "porta no firewall, publique por um túnel ou proxy com HTTPS e defina `NEXO_PUBLIC_URL` com o endereço público "
        "e `NEXO_SECRET` com um valor longo e aleatório. A API oficial da Meta só entrega webhooks em endereços HTTPS "
        "públicos. Respostas em streaming chegam por Server-Sent Events: no proxy, desligue o buffer da rota de streaming "
        "(`proxy_buffering off` no Nginx).")

    d.secao("Assistente de configuração")
    d.p("O assistente abre sozinho para o administrador enquanto não for concluído ou pulado, e a qualquer momento por "
        "Sistema e conta › Visão geral › **Abrir o assistente** ou pela paleta de comandos. Ele tem até quatro passos:")
    d.tabela(["Passo", "O que pede", "Onde fica guardado"], [
        ("Nova senha", "Só aparece se a conta admin ainda usa Nexo@2026", "`data/usuarios.json`, com bcrypt"),
        ("Inteligência", "**Automática** (recomendado, já escolhida, com o painel da IA local), Ollama com modelo fixo (com "
         "a lista dos modelos instalados), OpenAI, Groq, OpenRouter, Google Gemini, LM Studio, outro serviço compatível ou "
         "sem modelo; endereço, chave e modelo; **Testar conexão**", "`data/ajustes.json` e, as chaves, `data/segredos.json`"),
        ("Acesso e proteção", "Endereço público, backup automático todo dia e cadastro aberto", "`data/ajustes.json`"),
        ("Tudo pronto", "A lista de primeiros passos, **Criar base de teste** e o atalho para a próxima tela", "`data/instalacao.json`"),
    ], larguras=["18%", "52%", "30%"])
    d.tela("tela-assistente-ia.png", "Passo Inteligência: cada provedor num cartão, com a IA local automática primeiro e "
           "o painel que mostra o modelo em uso, o download e o botão para instalar o Ollama.", altura_max_mm=125)
    d.p("**Testar conexão** faz uma chamada curta ao modelo com os valores do formulário, antes de salvar, e mostra a "
        "resposta e o tempo. Nada é gravado até **Salvar e continuar**. **Pular por agora** marca o assistente como visto; "
        "a lista de primeiros passos continua no menu e em Sistema e conta.")
    d.tela("tela-assistente-pronto.png", "Último passo: a lista de primeiros passos, com o que já foi feito e o atalho para "
           "cada pendência.", altura_max_mm=115)

    d.secao("Ajustes pela tela")
    d.p("Em **Sistema e conta › Ajustes**, o administrador muda a configuração com o servidor no ar. O valor vale na "
        "próxima pergunta e fica guardado em `data/ajustes.json`, que tem prioridade sobre o `.env`; as chaves ficam em "
        "`data/segredos.json`. Cada campo alterado mostra o padrão do `.env` e o link **restaurar**; "
        "**Restaurar padrões** desfaz todos. Os campos aparecem conforme o provedor escolhido: o endereço do Ollama só com "
        "o Ollama, a chave da Cohere só com o reranking da Cohere.")
    d.tabela(["Grupo", "Itens", "Observação"], [
        ("Inteligência", "provedor (Automática primeiro), modelo, endereço do Ollama, tempo que o modelo do Ollama fica "
         "carregado, endereço do serviço compatível, chave da API",
         "**Testar o modelo** confere antes de salvar; trocar recarrega o modelo na próxima pergunta"),
        ("Embeddings", "provedor e modelo de embeddings", "Trocar pede confirmação, apaga os vetores e reindexa o "
         "acervo; **Testar os embeddings** mostra as dimensões do vetor"),
        ("Reranking", "provedor, modelo do HuggingFace, modelo e chave da Cohere", "**Testar o reranking** reordena "
         "dois trechos de exemplo"),
        ("Modelo", "temperatura, tempo limite, verificação de fidelidade", "Valem na próxima pergunta"),
        ("Busca", "candidatos, trechos enviados ao modelo, similaridade mínima, nota mínima do reranker, turnos de histórico",
         "Trechos enviados não pode passar dos candidatos"),
        ("Indexação", "tamanho do trecho, sobreposição, tamanho máximo do arquivo, IA local automática, pasta do Nexo",
         "Mudar o trecho marca os documentos como desatualizados; a tela oferece reindexar. Mudar a pasta religa a "
         "vigia na hora"),
        ("Acesso", "endereço público, cadastro aberto, duração da sessão, limite de perguntas por minuto, perguntas "
         "por minuto no widget", "Valem para as próximas entradas e pedidos"),
        ("Manutenção", "backup automático a cada N horas e quantos guardar, dias de retenção das conversas",
         "O backup é conferido a cada 5 minutos; a retenção roda ao subir e a cada 6 horas"),
        ("WhatsApp", "histórico lido pelo agente", "Vale na próxima mensagem"),
    ], larguras=["18%", "48%", "34%"])
    d.p("Ficam só no `.env` o banco relacional, o banco vetorial e a coleção, o segredo das sessões, o CORS, os registros e "
        "os links da rede interna, porque exigem reiniciar; a mesma aba mostra esses valores em **Definidos no .env**. "
        "Toda alteração entra no registro de atividades com o valor novo, e as chaves aparecem só como \"(alterada)\".")

def usando(d):
    d.capitulo("Usando o Nexo",
               "As telas seguem o caminho natural de uso: entrar, montar as bases, criar os agentes, conversar, atender "
               "no WhatsApp, conferir a qualidade e integrar. O menu lateral agrupa as telas em Consulta, Agentes, "
               "Atendimento, Gestão e Conta.")
    d.tabela(["Grupo", "Telas", "Para quê"], [
        ("Consulta", "Conversas, Busca nos trechos, Documentos", "Perguntar a todo o acervo, procurar trechos e ver todos os arquivos"),
        ("Agentes", "Chats com agentes, Agentes, Bases de conhecimento", "Conversar com vários agentes, criá-los e cuidar "
         "dos dados de cada um"),
        ("Atendimento", "WhatsApp", "Caixa de entrada com os clientes e as conexões dos números"),
        ("Gestão", "Painel de qualidade, Integrações", "Acompanhar as respostas e ligar outros sistemas"),
        ("Conta", "Sistema e conta", "Pipeline, acervo, perfil, senha, sessões e tutorial; para administradores, também "
         "ajustes, diagnóstico, manutenção, atividades e contas"),
    ], larguras=["16%", "36%", "48%"])
    d.p("No topo do menu, o botão **Ir para…** (`Ctrl + K`) abre a paleta de comandos. No rodapé ficam o tutorial, os "
        "**Atalhos** (ou a tecla `?`), o botão de tema, **Sair** e o usuário conectado. O item WhatsApp mostra quantos "
        "clientes aguardam atendente, e o título da janela também. Se o servidor sair do ar, uma faixa no topo "
        "avisa e some sozinha quando ele volta.")

    d.secao("Entrada", quebra=True)
    d.tela("tela-login.png", "Entrada, com as abas Entrar e Criar conta e o aviso do login pré-definido enquanto a senha "
           "do admin não for trocada.", altura_max_mm=125)
    d.lista([
        "**Entrar** pede usuário e senha. Cinco erros seguidos bloqueiam o usuário por 5 minutos; o administrador pode "
        "liberar antes redefinindo a senha.",
        "**Criar conta** aparece quando `NEXO_ALLOW_REGISTRATION=true`. O nome de usuário tem de 3 a 32 caracteres "
        "minúsculos; a senha, de 8 a 72 caracteres, com letras e números, sem conter o nome de usuário. Com o cadastro "
        "fechado, as contas são criadas pelo administrador em Sistema e conta.",
        "A sessão dura `NEXO_TOKEN_HOURS` horas e fica só na aba aberta.",
        "Uma sessão encerrada por troca de senha, por **Sair dos outros dispositivos** ou por redefinição feita pelo "
        "administrador volta para a entrada com o aviso de sessão encerrada.",
    ])

    d.secao("Tutorial de primeiro acesso", quebra=True)
    d.tela("tela-tutorial.png", "Tutorial de primeiro acesso: cada passo mostra uma ilustração da tela, o que fazer e o "
           "atalho para começar.", altura_max_mm=120)
    d.p("Na primeira vez que uma conta entra, o Nexo abre um tutorial curto por cima da tela. Ele explica, em poucos "
        "passos, o caminho completo: o que o Nexo faz, como montar uma base de conhecimento, como criar um agente, como "
        "conversar com vários agentes ao mesmo tempo e como ligar o WhatsApp. O último passo traz atalhos para criar a "
        "primeira base, o primeiro agente e conectar o WhatsApp.")
    d.lista([
        "Avance com **Próximo** ou com a seta para a direita; volte com **Voltar** ou a seta para a esquerda. Os pontos no "
        "rodapé mostram em que passo você está e levam direto a qualquer um.",
        "**Pular** fecha o tutorial. Fechando ou concluindo, o Nexo marca o tutorial como visto na sua conta (campo "
        "`tutorial_done_at`), então ele não volta a aparecer, nem em outro computador.",
        "Para rever, use **Ver tutorial** na paleta de comandos ou em Sistema e conta.",
    ])

    d.secao("Conversas", quebra=True)
    d.tela("tela-chat.png", "Duas perguntas na mesma conversa, com os trechos da primeira resposta abertos, os termos "
           "da pergunta destacados e Refazer no rodapé de cada resposta.", altura_max_mm=118)
    d.lista([
        "**Nova** abre uma conversa vazia que consulta todo o acervo, de todas as bases. O campo **Filtrar conversas** "
        "encontra conversas pelo título e pelo conteúdo das perguntas e respostas. As conversas com agentes ficam na tela "
        "Chats com agentes.",
        "O título vem da primeira pergunta. No topo da conversa, o ícone de renomear edita o título e o ícone de exportar "
        "abre o menu Markdown / JSON (seção 5.7).",
        "`Enter` envia, `Shift + Enter` quebra a linha.",
        "A resposta aparece enquanto é escrita: primeiro a etapa de busca nos documentos, depois o texto chegando aos "
        "poucos. **Parar** cancela a resposta; nada é gravado e a pergunta volta para a caixa de texto.",
        "A resposta aparece limpa, sem números de citação nem trechos [[novo]]. Os trechos e as páginas de onde ela saiu "
        "ficam no painel lateral **Trechos usados**, que só abre quando você clica em **Ver N trechos**.",
        "Abaixo de cada resposta ficam **Ver N trechos**, **Refazer**, o ícone de copiar a resposta com as fontes e a "
        "avaliação útil / não ajudou.",
        "**Refazer** responde de novo a mesma pergunta, com o histórico anterior a ela, e troca a resposta no lugar: as "
        "fontes são renovadas e a avaliação anterior é apagada.",
        "Cada trecho mostra a página (ou a parte, em arquivos que não são PDF), a similaridade, a nota do reranker e o "
        "link para abrir o arquivo.",
        "Pergunte do seu jeito: gíria, abreviação (vc, qto, pq, 2ª via), erro de digitação e palavras diferentes das do "
        "documento são entendidos antes da busca (seção 7.4).",
        "Perguntas seguintes podem usar \"isso\", \"e depois?\" ou \"e no sábado?\": o Nexo junta o assunto da pergunta "
        "anterior na busca, com peso menor, e mostra a conversa recente ao modelo, numa chamada só.",
        "Cumprimentos, agradecimentos, despedidas e \"o que você faz?\" são respondidos na hora, sem busca nos documentos, "
        "também escritos como \"eae\", \"vlw\", \"tmj\" ou \"flw\".",
        "**Fixar**: o alfinete no topo da conversa (ou na lista) leva a conversa ao grupo **Fixadas**, no alto da "
        "lista. Conversas fixadas não são apagadas pela retenção automática.",
        "**Rascunho**: o que você digitou e não enviou fica guardado por conversa, mesmo trocando de conversa ou "
        "recarregando a página.",
        "**Imprimir**: o ícone de impressora gera uma versão limpa da conversa, com as fontes, para imprimir ou salvar em PDF.",
        "A tecla `/` volta o cursor para a caixa de pergunta de qualquer ponto da conversa.",
    ])
    d.sub("Conversa como gente [[novo]]")
    d.p("O Nexo reconhece a conversa em qualquer combinação, com gírias e jeitos de falar de todo o Brasil, lembra o que "
        "já disse, não repete a mesma frase em seguida e acompanha o tom de quem escreve. Essas respostas não buscam nos "
        "documentos nem chamam o modelo e aparecem marcadas como `conversa`.")
    d.tabela(["A pessoa escreve", "O Nexo responde"], [
        ("\"opa bom dia\", \"salve\", \"bah, bom dia tchê\"", "O mesmo cumprimento (\"Bom dia!\", \"E aí!\") e, na "
         "primeira vez, a apresentação"),
        ("\"tudo bem?\", \"uai, tudo bão?\", \"coé, beleza?\"", "Como está e pergunta de volta: \"Estou bem, obrigado! E "
         "você, como está?\", sem repetir a apresentação"),
        ("\"eu perguntei se tá tudo bem\"", "\"Ah, desculpe!\" e a resposta"),
        ("\"tudo bem\", \"tô bem, e vc?\", \"tudo certo sim\"", "\"Que bom! No que posso ajudar?\" (e \"Por aqui também\" "
         "quando a pessoa pergunta de volta)"),
        ("\"eae mano, suave?\" ou \"Boa tarde, como vai o senhor?\"", "Tom informal (\"E aí! Tudo tranquilo por aqui!\") ou "
         "formal (\"Tudo ótimo por aqui, obrigado por perguntar!\")"),
        ("\"adorei\", \"não entendi\", \"resposta errada\", \"kkkk\"", "Agradece o elogio, pede desculpas e outra forma de "
         "perguntar, ou responde à risada"),
        ("\"valeu, até mais\", \"flw\", \"bjs\"", "\"Por nada! Até mais!\" ou outra despedida"),
    ], larguras=["42%", "58%"])
    d.p("Nas perguntas, gírias de valor e do dia a dia viram as palavras dos documentos antes da busca: \"50 conto\" e "
        "\"50 pila\" viram reais, \"busão\" vira ônibus, \"trampo\" vira trabalho, \"pgto\" vira pagamento e \"mensa\", "
        "\"matri\" e \"facu\" viram mensalidade, matrícula e faculdade. Quando a pergunta começa com um cumprimento, o "
        "modelo responde ao cumprimento em poucas palavras e segue direto para a resposta.")
    d.sub("Avaliando e dizendo o que faltou")
    d.tela("tela-avaliacao.png", "Depois de \"não ajudou\", o campo O que faltou nesta resposta? envia o comentário ao "
           "painel de qualidade.", altura_max_mm=105)
    d.p("Ao marcar **não ajudou**, abre o campo **O que faltou nesta resposta?**. O comentário é opcional e pode ser "
        "trocado depois; ele aparece no painel de qualidade junto da resposta, entra na coluna `comentario` do CSV e vai no "
        "campo `comment` do webhook `feedback.negative`.")
    d.sub("Escolhendo os documentos consultados")
    d.p("A linha **Consultando** mostra o escopo atual. Clique em **Escolher documentos** e marque os documentos que a "
        "conversa deve usar. Sem nenhum marcado, todos os documentos prontos são consultados, inclusive os que forem "
        "enviados depois.")
    d.sub("Quando a resposta não está nos documentos")
    d.tela("tela-nao-encontrado.png", "Pergunta fora do conteúdo dos documentos: o Nexo responde que não encontrou e "
           "sugere como reformular.", altura_max_mm=105)
    d.p("Se nenhum trecho passar pelos cortes de relevância nem chegar perto deles, o modelo nem é chamado e a resposta "
        "aparece num quadro marcado, com três saídas: **Ver trechos parecidos**, **Consultar todos os documentos** (quando "
        "há escopo) e **Enviar outro arquivo**. A pergunta entra nas lacunas do painel de qualidade e, se houver webhook "
        "inscrito, dispara `question.unanswered`.")
    d.p("Quando os trechos respondem só parte da pergunta, o Nexo responde essa parte, com as citações, e diz em uma "
        "frase o que não está nos documentos. Nas bases dos agentes, o \"não encontrei\" vem com os assuntos que a base "
        "cobre e que mais se parecem com a pergunta (\"Posso ajudar com assuntos como: …\"), para a pessoa saber o que "
        "perguntar.")

    d.secao("Chats com agentes", quebra=True)
    d.tela("tela-chats.png", "Chats com agentes lado a lado: cada coluna conversa com um agente diferente, que responde "
           "só com a própria base.", altura_max_mm=118)
    d.p("É aqui que você conversa com os agentes. A tela tem a lista de agentes e das conversas recentes à esquerda e, à "
        "direita, as conversas abertas em abas.")
    d.passos([
        "Clique num agente da lista (ou em **Conversar** na tela Agentes). Uma conversa nova abre numa aba, com a "
        "saudação do agente.",
        "Escreva a pergunta e tecle `Enter`. O agente responde com base só na base de conhecimento dele, com as citações "
        "[n], e o texto aparece enquanto é escrito. **Parar** cancela sem gravar.",
        "Abra outros agentes: cada um ganha uma aba. Clique numa aba para trazê-la à frente; o × fecha a aba sem apagar "
        "a conversa.",
        "Clique em **Lado a lado** para ver até três conversas abertas ao mesmo tempo, uma por coluna. Clique em "
        "**Em abas** para voltar.",
        "Em cada resposta, **Ver trechos** abre os trechos usados logo abaixo dela, com documento e página, e **Refazer** "
        "pede ao agente uma nova resposta para a mesma pergunta.",
    ])
    d.p("As abas abertas ficam guardadas na janela do Nexo. Conversas antigas de cada agente aparecem abaixo dele na lista e "
        "reabrem numa aba. Um agente cuja base ainda não tem conteúdo pronto avisa isso no lugar da caixa de pergunta.")
    d.p("**Perguntas sugeridas**: numa conversa nova, as perguntas cadastradas no agente aparecem como botões "
        "abaixo da saudação. Um clique envia a pergunta.")

    d.secao("Agentes", quebra=True)
    d.tela("tela-agentes.png", "Agentes: cada cartão mostra a cor, a base de conhecimento, as conversas e se o agente "
           "está pronto para responder.", altura_max_mm=110)
    d.p("Um agente é um assistente com nome, personalidade e uma base de conhecimento própria. Ele segue as regras "
        "estritas do Nexo (responder só com a base e citar as fontes) e, dentro delas, as instruções que você escrever.")
    d.tabela(["Campo", "Para quê"], [
        ("Nome e descrição", "Como o agente aparece nas listas, nos chats e no WhatsApp"),
        ("Base de conhecimento", "A única fonte das respostas. Escolha uma base existente; várias pessoas podem usar o mesmo agente"),
        ("Instruções", "Tom e regras, por exemplo \"Responda de forma curta e cordial; trate o cliente por você\". Não "
         "podem liberar o agente para inventar"),
        ("Saudação", "Mensagem de boas-vindas. Aparece ao abrir um chat e responde a cumprimentos como \"oi\" e \"bom dia\""),
        ("Quando não souber", "Frase usada no lugar da resposta padrão, por exemplo \"Vou chamar alguém da equipe\""),
        ("Cor", "Destaque do selo com a inicial do agente"),
        ("Citar fontes no WhatsApp", "Acrescenta \"Fontes:\" com documento e página no fim das respostas enviadas aos clientes"),
        ("Perguntas sugeridas", "Até 6 perguntas, uma por linha, mostradas como atalhos no começo de cada chat"),
    ], larguras=["27%", "73%"])
    d.tela("tela-agente-editar.png", "Painel de criação do agente: nome, base de conhecimento, instruções, saudação, "
           "frase para quando não souber e cor.", altura_max_mm=110)
    d.passos([
        "Abra **Agentes** e clique em **Criar agente**.",
        "Dê um nome, escolha a base (ou crie uma em Bases de conhecimento antes) e escreva as instruções, a saudação e a "
        "frase para quando não souber.",
        "Salve. O cartão mostra **Pronto** quando a base tem conteúdo indexado. Use **Conversar** para testar e "
        "**Editar** para ajustar.",
    ])
    d.p("**Duplicar** cria uma cópia do agente com o nome \"(cópia)\", a mesma base e as mesmas instruções, "
        "pronta para editar: útil para testar outro tom sem mexer no agente que está no ar.")
    d.p("Excluir um agente apaga as conversas feitas com ele e desliga a resposta automática dos números de WhatsApp que "
        "ele atendia. Só quem criou o agente ou um administrador pode editá-lo ou excluí-lo.")

    d.secao("Bases de conhecimento", quebra=True)
    d.tela("tela-bases.png", "Base de conhecimento aberta: o cartão da Pasta do Nexo no alto, o resumo na tampa preta, "
           "as abas Arquivos, Textos, Testar e Integrar e a área para arrastar arquivos.", altura_max_mm=112)
    d.p("A base de conhecimento é o \"RAG\" de cada agente: o conjunto de documentos, dados e arquivos de onde ele tira as "
        "respostas. A tela mostra todas as bases à esquerda e, à direita, a base escolhida, com o resumo na tampa preta "
        "(itens, prontos, trechos, páginas e agentes que usam a base) e quatro abas.")
    d.tabela(["Aba", "O que dá para fazer"], [
        ("Arquivos", "Arrastar ou escolher arquivos PDF, DOCX, ODT, EPUB, PPTX, XLSX, TXT, MD, CSV, JSON e HTML; importar "
         "de um link; filtrar; abrir, ver os trechos, renomear, reindexar, mover para outra base e excluir"),
        ("Textos", "Escrever ou colar uma informação direto na base, com título; editar e excluir a qualquer hora"),
        ("Testar", "Fazer uma busca só nesta base e ver os trechos que um agente receberia, com as notas"),
        ("Integrar", "Exemplos prontos (curl, Python e JavaScript) para enviar arquivos, criar textos e perguntar ao agente "
         "desta base por outros sistemas, com os ids já preenchidos"),
    ], larguras=["18%", "82%"])
    d.sub("Como cada formato é lido")
    d.tabela(["Formato", "Como vira texto", "Citação"], [
        ("PDF", "Texto de cada página com pypdf (PDF digitalizado precisa de OCR antes)", "página N"),
        ("DOCX", "Parágrafos e tabelas do documento do Word", "parte N"),
        ("ODT", "Parágrafos e tabelas do documento do LibreOffice / OpenDocument", "parte N"),
        ("EPUB", "O livro capítulo a capítulo, na ordem de leitura", "parte N"),
        ("PPTX", "O texto de cada slide, um slide por parte", "parte N"),
        ("XLSX", "As linhas de cada aba, como no CSV, com o nome da aba antes", "parte N"),
        ("TXT e MD", "O texto como está, dividido em partes por parágrafos", "parte N"),
        ("CSV", "Cada linha vira \"coluna: valor\", com o cabeçalho repetido a cada bloco de linhas", "parte N"),
        ("JSON", "Cada valor vira \"caminho: valor\", para que chaves e valores entrem na busca", "parte N"),
        ("HTML", "O texto visível da página, sem scripts e estilos", "parte N"),
        ("Texto da aba Textos", "O texto digitado", "parte N"),
    ], larguras=["19%", "66%", "15%"])
    d.nota("Arquivos compactados.", "DOCX, ODT, EPUB, PPTX e XLSX são pacotes zip por dentro. O envio é recusado se "
           "algum item do pacote passar de 50 MB descompactado, o que protege o servidor de arquivos feitos para "
           "estourar a memória.")
    d.tela("tela-base-textos.png", "Aba Textos: informações escritas direto na base, editáveis a qualquer hora.",
           altura_max_mm=100)
    d.lista([
        "**Acrescentar informação a qualquer hora:** envie arquivos ou crie textos; cada item entra na fila e, ao ficar "
        "Pronto, já é usado pelos agentes da base.",
        "**Retirar informação:** exclua o item. Os vetores dele saem do banco vetorial na hora e os agentes param de usá-lo.",
        "**Mover entre bases:** o ícone de mover troca a base de um item sem reindexar, porque a busca filtra pelos "
        "documentos de cada base.",
        "**Acervo geral:** a base padrão existe sempre, recebe os documentos antigos e os envios feitos pela tela "
        "Documentos sem base escolhida. Pode ser renomeada, mas não excluída.",
        "Uma base usada por algum agente não pode ser excluída; troque a base do agente antes.",
    ])
    d.sub("Arrastar arquivos para a janela [[novo]]")
    d.p("Não precisa abrir a aba Arquivos: arraste um ou mais arquivos de qualquer pasta do Windows e solte em qualquer "
        "tela do Nexo. Aparece o aviso **Solte os arquivos aqui** com o destino, e o Nexo envia cada arquivo para:")
    d.lista([
        "a base aberta, na tela Bases de conhecimento;",
        "a base do agente da conversa, na tela Chats com agentes;",
        "a base principal (o **Acervo geral**), em qualquer outra tela.",
    ])
    d.tela("tela-arrastar.png", "Arquivos arrastados sobre a janela: o aviso mostra para onde eles vão.",
           altura_max_mm=95)
    d.p("Arquivos repetidos na mesma base são ignorados, e formatos não aceitos ou grandes demais recebem um aviso. Em "
        "poucos segundos o item fica Pronto e o agente já responde com ele.")
    d.sub("Pasta do Nexo [[novo]]")
    d.p("No aplicativo, o Nexo cria a pasta **Documentos\\Nexo** e a vigia o tempo todo. É o jeito mais simples de "
        "alimentar os agentes: salve ou copie os arquivos ali, como em qualquer pasta, e eles entram sozinhos.")
    d.tabela(["Na pasta", "No Nexo"], [
        ("Arquivo solto em `Documentos\\Nexo`", "Entra na base **Meus documentos**, com o agente **Assistente Meus "
         "documentos**"),
        ("Subpasta, como `Documentos\\Nexo\\Financeiro`", "Vira a base **Financeiro**, com o agente **Assistente "
         "Financeiro** criado na hora, pronto para conversar"),
        ("Arquivo alterado e salvo de novo", "É reindexado; as respostas passam a usar a versão nova"),
        ("Arquivo apagado ou tirado da pasta", "Sai da base e deixa de ser usado nas respostas"),
        ("Arquivos temporários (`~$…`), ocultos ou que começam com `_` ou `.`", "Ignorados"),
        ("Subpastas dentro de subpastas", "Ignoradas: só o primeiro nível de subpasta vira base"),
    ], larguras=["45%", "55%"])
    d.p("A pasta é lida a cada 10 segundos, e um arquivo só entra depois de 3 segundos sem mudar, para não pegar uma "
        "cópia pela metade. Arquivos iguais (mesmo SHA-256) não são enviados de novo. O Nexo só retira das bases os "
        "documentos que a própria pasta enviou: o que foi enviado pela tela nunca é apagado por ela. O cartão **Pasta do "
        "Nexo**, no alto da tela Bases, mostra o caminho e tem **Abrir a pasta** e, para administradores, **Ler agora**. "
        "Outra pasta pode ser escolhida em Ajustes › Indexação › Pasta do Nexo, ou com `NEXO_WATCH_DIR`; vazio desliga. "
        "Ao trocar de pasta, o que a antiga já enviou continua nas bases.")
    d.sub("Escrevendo documentos que o agente entende [[novo]]")
    d.lista([
        "**Um assunto por seção, com um título curto:** \"Segunda via\", \"Cancelamento\", \"Horário de "
        "atendimento\". Cada seção vira trechos próprios, e a resposta não mistura assuntos.",
        "**As palavras de quem pergunta:** se os clientes dizem \"boleto\" e o documento diz \"fatura\", escreva "
        "\"fatura (boleto)\" uma vez. O dicionário de sinônimos ajuda, mas a palavra no texto é mais certeira.",
        "**Valores, prazos e horários por extenso na frase:** \"A segunda via sai no aplicativo, sem custo, em até 5 "
        "minutos\" responde melhor que uma tabela solta.",
        "**Perguntas frequentes:** um título em forma de pergunta (\"Posso pagar com Pix?\") seguido da resposta é "
        "reconhecido como seção.",
        "**PDF digitalizado:** passe um OCR antes; o Nexo lê o texto do PDF, não a imagem.",
    ])
    d.tela("tela-base-testar.png", "Aba Testar: busca só na base, com os trechos e as notas que o agente receberia.",
           altura_max_mm=100)
    d.tela("tela-base-integrar.png", "Aba Integrar: exemplos prontos com o id da base e do agente para levar dados e "
           "perguntas de outros sistemas.", altura_max_mm=100)
    d.sub("Importar de um link")
    d.tela("tela-importar-link.png", "Importar de um link: o endereço da página ou do arquivo e um título opcional.",
           altura_max_mm=100)
    d.passos([
        "Na aba Arquivos, clique em **Importar de um link**.",
        "Cole o endereço de uma página (HTML) ou de um arquivo publicado (PDF, DOCX, planilha, texto…) e, se quiser, um título.",
        "Clique em **Importar**. O Nexo baixa o conteúdo, guarda o link de origem e indexa como qualquer outro item.",
        "Quando a página mudar, use o ícone **Atualizar do link** do item: o Nexo baixa de novo e só reindexa se o "
        "conteúdo for diferente.",
    ])
    d.p("Por segurança, endereços da rede interna (localhost, 10.x, 172.16-31.x, 192.168.x e afins) são bloqueados, "
        "inclusive quando um site redireciona para eles. Para importar de uma intranet, ligue `NEXO_ALLOW_PRIVATE_URLS`.")
    d.sub("Ver os trechos indexados")
    d.p("O ícone de camadas em cada item abre a gaveta **Trechos indexados**: o texto exato de cada trecho, na ordem, com "
        "a página ou parte e o número de caracteres, uma busca por palavra que destaca os termos e o link para abrir o "
        "arquivo naquela página. É o jeito mais rápido de entender por que um assunto não é encontrado.")
    d.sub("Base de teste")
    d.tela("tela-base-teste.png", "Base de teste criada com um clique: seis arquivos de exemplo e o Agente de teste.",
           altura_max_mm=105)
    d.p("Para experimentar o Nexo sem os seus documentos, clique em **Criar base de teste** no quadro \"Quer "
        "experimentar?\" da lista de bases, ou rode `python -m nexo base-de-teste`. O Nexo cria a **Base de teste** com os "
        "arquivos de `exemplos/base-de-teste` e o **Agente de teste**, já com perguntas sugeridas.")
    d.tabela(["Arquivo", "Formato", "Conteúdo"], [
        ("manual-roteador-rx200.pdf", "PDF", "Manual do Roteador RX-200: instalação, reset, firmware e especificações"),
        ("garantia.md", "Markdown", "Prazo, cobertura e como acionar a garantia"),
        ("perguntas-frequentes.html", "HTML", "Senha do Wi-Fi, aparelhos conectados, operadoras e rede de visitantes"),
        ("planos-de-suporte.csv", "CSV", "Planos Básico, Plus e Empresarial com preço, atendimento e visita técnica"),
        ("horario-de-atendimento.txt", "TXT", "Canais e horários do suporte"),
        ("especificacoes.json", "JSON", "Ficha técnica do aparelho"),
    ], larguras=["32%", "14%", "54%"], cls="compacta")
    d.p("Pergunte, por exemplo, \"Quanto tempo dura a garantia?\" ou \"O suporte atende aos sábados?\". O arquivo "
        "`exemplos/base-de-teste/perguntas-de-teste.jsonl` traz perguntas com a resposta esperada para o `scripts/avaliar.py`. "
        "Rodar de novo não duplica nada; para remover, exclua o agente e a base.")
    d.sub("Base pronta Programação [[novo]]")
    d.p("Na primeira abertura da versão 3.4, o Nexo cria sozinho a base **Programação** com o **Guia de Programação** "
        "(`exemplos/guia-de-programacao/Guia-de-Programacao.pdf`, 159 páginas) e o **Agente de Programação**, e indexa o "
        "guia em segundo plano. O guia cobre fundamentos, C, C++, Java, Kotlin, C#, Python, JavaScript, TypeScript, Go, "
        "Rust, Swift, Bash e PowerShell, frameworks (Node.js, React, Next.js, Angular, Vue, Spring Boot, ASP.NET Core, "
        "Django, FastAPI), orientação a objetos, SOLID e padrões de projeto, UML, bancos relacionais e NoSQL, APIs REST e "
        "RESTful, GraphQL e gRPC, Insomnia e Postman, computação em nuvem, AWS, Docker e Docker Compose, Kubernetes, Git, "
        "CI/CD, Terraform, testes com pytest, segurança (OWASP Top 10 2025), redes, design de sistemas e IA.")
    d.tabela(["Como", "O que acontece"], [
        ("Automático", "Uma vez só, na abertura; a marca fica em `bases_prontas` no `data/instalacao.json`. Se a base for "
         "excluída, ela não volta sozinha"),
        ("Guia atualizado", "Quando uma versão nova traz o PDF do guia mudado, a base existente é reindexada sozinha com o "
         "arquivo novo, no mesmo documento"),
        ("Pela tela", "O quadro **Guia de Programação** em **Bases de conhecimento** › **Adicionar o guia** cria de novo"),
        ("Pelo terminal", "`python -m nexo guia-de-programacao` cria e indexa na hora"),
        ("Desligar", "`NEXO_READY_BASES=false` impede a criação automática"),
    ], larguras=["22%", "78%"], cls="compacta")
    d.p("O guia foi escrito para a busca do Nexo: títulos numerados, parágrafos que citam o assunto em vez de \"isso\", "
        "perguntas frequentes no fim de cada capítulo, exemplos de código em texto pesquisável e nenhum sumário impresso, "
        "que atrapalharia a busca (a navegação fica nos marcadores do PDF). Pergunte, por exemplo, \"Qual a diferença "
        "entre API REST e RESTful?\" ou \"Para que serve o terraform plan?\". O texto fica em `scripts/docs/guia/` e o PDF "
        "é gerado com os outros por `scripts/docs/gerar_pdfs.py`.")

    d.secao("WhatsApp", quebra=True)
    d.tela("tela-whatsapp.png", "Caixa de entrada do WhatsApp: contatos com filtros, a conversa com o cliente, o agente "
           "respondendo e a sugestão de resposta.", altura_max_mm=112)
    d.p("A caixa de entrada reúne as conversas com os clientes de todos os números conectados. Em cima, a tampa preta "
        "resume contatos, não lidas, aguardando atendente e respostas do agente hoje.")
    d.lista([
        "**Contatos:** busca por nome ou número e filtros Todos, Não lidas, Aguardando atendente, Com o agente e Com a "
        "equipe. A lista se atualiza sozinha a cada poucos segundos.",
        "**Conversa:** mensagens do cliente à esquerda, do agente e da equipe à direita, com o autor, o horário e a "
        "situação da entrega (enviada, entregue, lida ou falhou). Mensagens digitadas no próprio celular do número "
        "(Evolution) aparecem como **Pelo celular**.",
        "**Assumir:** escrever e enviar uma mensagem pela tela coloca a equipe no controle daquele contato e pausa o agente nele.",
        "**Devolver ao agente:** religa a resposta automática naquele contato e tira a marca de aguardando atendente.",
        "**Sugerir resposta:** o agente redige uma resposta para a última mensagem do cliente, com as fontes, e coloca no "
        "campo de texto sem enviar. Revise e envie.",
        "**Aguardando atendente:** quando o agente não encontra a resposta na base, ou quando o cliente pede \"atendente\" "
        "ou \"humano\", o contato ganha essa marca, o agente pausa nele e sai o evento `whatsapp.handoff`. Cumprimentos, "
        "agradecimentos e despedidas, como \"obrigado\" e \"tchau\", são respondidos pelo agente e não passam o contato "
        "para a equipe.",
    ])
    d.sub("Respostas prontas")
    d.tela("tela-respostas-prontas.png", "Menu de respostas prontas aberto na caixa de resposta do WhatsApp.",
           altura_max_mm=105)
    d.p("Textos que a equipe repete todo dia (boas-vindas, horário, prazo de entrega) ficam a um clique. Clique no ícone "
        "de raio ao lado da caixa de resposta, ou digite `/` no começo da caixa, e escolha a resposta; ela entra no campo "
        "para revisar antes de enviar. `{nome}` e `{telefone}` são trocados pelos dados do contato. **Gerenciar respostas "
        "prontas** cria, edita e exclui; quem criou ou um administrador pode alterar cada uma.")
    d.tela("tela-whatsapp-conexoes.png", "Aba Conexões: provedor, agente que atende, resposta automática, URL do webhook "
           "e o QR code da Evolution API.", altura_max_mm=112)
    d.p("A aba **Conexões** lista os números conectados e, para administradores, permite criar, editar, pausar e excluir "
        "conexões. O passo a passo de cada provedor está no capítulo 6. Com o provedor Simulador, a própria tela tem o "
        "quadro **Simular mensagem de cliente** para testar o agente sem um número real.")

    d.secao("Busca nos trechos", quebra=True)
    d.tela("tela-busca.png", "Busca nos trechos: resultados em ordem de relevância, com documento, página, similaridade, "
           "nota do reranker e o trecho.", altura_max_mm=115)
    d.p("A busca mostra o que o acervo tem sobre um assunto sem chamar o modelo de linguagem. É rápida, não gasta tokens "
        "e serve para conferir se um assunto está nos documentos antes de perguntar, ou para calibrar os cortes de "
        "relevância. Para buscar dentro de uma base só, use a aba Testar da base.")
    d.passos([
        "Abra **Busca nos trechos** no menu lateral.",
        "Escreva o que procura (até 500 caracteres) e, se quiser, limite a busca a alguns documentos em **Documento**.",
        "Deixe **Reordenar com o reranker** ligado para a ordem mais precisa, ou desligue para ver a ordem da busca vetorial pura.",
        "Escolha em **Resultados** quantos quer ver (1 a 20; o padrão é 8) e clique em **Buscar** ou tecle `Enter`.",
        "Clique num resultado para abrir o arquivo no trecho, ou em **Perguntar sobre isso** para levar o assunto a uma conversa.",
    ])

    d.secao("Documentos", quebra=True)
    d.tela("tela-documentos.png", "Documentos: a lista de todas as bases, com dois itens selecionados para uma ação em "
           "lote e os ícones de cada item.", altura_max_mm=115)
    d.p("A tela Documentos mostra todos os itens de todas as bases numa lista só, com o filtro **Base** para ver uma base "
        "de cada vez. Escolha em **Enviar para** a base onde os arquivos enviados aqui vão entrar; sem escolha, vão para "
        "a base \"Acervo geral\". Cada item entra como Na fila, passa a Indexando e termina em Pronto; se aparecer "
        "Falhou, o motivo fica abaixo do título. Os ícones à direita abrem o arquivo, perguntam a este documento, "
        "renomeiam (reindexa), reindexam e excluem. A barra acima da lista filtra por título, situação e ordem.")
    d.tela("tela-trechos.png", "Gaveta Trechos indexados aberta por cima da lista, com a busca por palavra.",
           altura_max_mm=105)
    d.lista([
        "**Ver trechos**: o ícone de camadas abre a gaveta com os trechos do item (seção 4.6).",
        "**Índice desatualizado**: um item indexado com outro modelo de embeddings ou outro tamanho de trecho "
        "ganha essa marca. A situação **Desatualizados** do filtro lista todos, e o administrador vê o aviso com o botão "
        "para reindexar só eles.",
        "Itens importados de um link mostram o endereço de origem abaixo do título.",
    ])
    d.sub("Ações em lote")
    d.passos([
        "Marque a caixa de seleção dos itens desejados, ou a caixa do cabeçalho para marcar todos os itens filtrados.",
        "Na barra que aparece, escolha **Reindexar**, **Mover para** (com a base de destino) ou **Excluir**. A exclusão "
        "pede confirmação.",
        "O Nexo aplica a ação só aos itens que você pode alterar (os que você enviou, os das suas bases ou todos, para "
        "administradores) e avisa quantos foram pulados.",
    ])

    d.secao("Painel de qualidade", quebra=True)
    d.tela("tela-painel.png", "Painel de qualidade com os números do período na tampa preta, o botão Exportar CSV, as "
           "perguntas por dia e as lacunas do acervo.", altura_max_mm=115)
    d.p("O painel responde a duas perguntas: o Nexo está respondendo bem? E o que falta no acervo? O administrador vê os "
        "números de todas as conversas, inclusive as com agentes; os demais usuários veem só os das próprias conversas. "
        "Escolha o período em 7, 30 ou 90 dias.")
    d.tabela(["Indicador", "Como ler"], [
        "Na tampa preta",
        ("Perguntas", "Total de perguntas feitas no período"),
        ("Taxa de resposta", "Respondidas ÷ perguntas. Caindo, o acervo não cobre o que as pessoas procuram ou os cortes estão altos"),
        ("Tempo médio e p95", "Tempo de resposta típico e o dos 5% mais lentos"),
        ("Avaliações", "Respostas marcadas como úteis e como \"não ajudou\""),
        "Abaixo da tampa",
        ("Perguntas por dia", "Perguntas e perguntas sem resposta de cada dia"),
        ("Documentos mais citados", "Os seis documentos que mais embasaram respostas"),
        ("Lacunas do acervo", "As 10 perguntas sem resposta mais recentes, com Buscar e Abrir"),
        ("Respostas avaliadas como \"não ajudou\"", "As 10 respostas mais recentes marcadas como \"não ajudou\", com a "
         "pergunta e o comentário de quem avaliou"),
        ("Por agente", "Perguntas, respondidas, taxa de resposta, tempo médio e \"não ajudou\" de cada agente e "
         "das conversas gerais"),
    ], larguras=["32%", "68%"])
    d.tela("tela-painel-agentes.png", "Tabela Por agente e as respostas avaliadas como \"não ajudou\" com o comentário.",
           altura_max_mm=105)
    d.p("O filtro **Agente**, ao lado do período, restringe o painel inteiro e o CSV a um agente ou às conversas "
        "gerais. Clicar numa linha da tabela Por agente aplica o mesmo filtro.")
    d.sub("Exportar CSV")
    d.p("O botão **Exportar CSV** baixa as perguntas do período escolhido, uma por linha, pela rota "
        "`GET /api/metrics/export?days=N`. O escopo é o mesmo do painel: tudo para o administrador, só as próprias "
        "conversas para os demais.")
    d.tabela(["Coluna", "Conteúdo"], [
        ("data", "Quando a pergunta foi respondida"),
        ("conversa", "Título da conversa"),
        ("pergunta", "Texto da pergunta"),
        ("respondida", "Se a resposta veio dos documentos ou foi a resposta padrão"),
        ("avaliação", "Útil, não ajudou ou vazio"),
        ("latência", "Tempo de resposta, em milissegundos"),
        ("fontes", "Documentos e páginas citados"),
        ("comentario", "O que faltou, escrito por quem marcou \"não ajudou\" (última coluna, para não mudar as anteriores)"),
    ], larguras=["22%", "78%"], cls="compacta")
    d.nota("Rotina sugerida.", "Uma vez por semana, leia as lacunas e os contatos que ficaram aguardando atendente no "
           "WhatsApp. Se o assunto é legítimo e não está na base, crie um texto ou envie o arquivo que falta na base do agente.")

    d.secao("Integrações", quebra=True)
    d.tela("tela-integracoes.png", "Integrações: os atalhos para cada seção, o widget para sites, a API compatível com "
           "OpenAI, as chaves de API, a pergunta direta e, para administradores, os webhooks.", altura_max_mm=112)
    d.sub("Colocar um agente no site")
    d.passos([
        "Em **Integrações › Widget para sites**, clique em **Novo widget** (ou no ícone de globo no cartão do agente, em Agentes).",
        "Escolha o agente, informe os sites autorizados (um por linha, como `www.suaempresa.com.br` ou `*.suaempresa.com.br`), "
        "o título, a cor, o canto da tela e a mensagem de boas-vindas.",
        "Clique em **Criar widget**, depois em **Testar aqui** para ver o botão no canto desta página.",
        "Use **Copiar código** e cole a linha antes de `</body>` no site, no rodapé do WordPress, no Wix ou numa tag do "
        "Google Tag Manager. Pronto: o botão aparece para os visitantes.",
    ])
    d.p("Detalhes do widget, da segurança e da API compatível com OpenAI estão nas seções 5.9 e 5.10.")
    d.sub("Criar uma chave de API")
    d.passos([
        "Abra **Integrações** e, em **Chaves de API**, escreva um nome que diga onde a chave será usada.",
        "Escolha a **Permissão**: **Completa** (tudo o que a conta pode), **Só consulta** (perguntar e buscar) "
        "ou **Só alimentar bases** (enviar arquivos, textos e links). Escolha também a **Validade**: sem validade, 30, 90 ou 365 dias.",
        "Clique em **Criar chave** e copie a chave exibida. Ela começa com `nxk_` e aparece uma única vez.",
        "Guarde a chave no cofre de segredos do sistema que vai usá-la e teste com um dos exemplos de **Pergunta direta**.",
    ])
    d.sub("Cadastrar um webhook (administrador)")
    d.passos([
        "Na seção **Webhooks**, informe a URL `http` ou `https` que vai receber os avisos.",
        "Em **Avisar quando**, marque ao menos um evento, inclusive Mensagem recebida no WhatsApp e Cliente aguardando "
        "atendente, e clique em **Adicionar webhook**.",
        "Copie o segredo de assinatura exibido (ele aparece uma única vez) e clique em **Testar**.",
    ])
    d.p("Cada webhook mostra o resultado da última entrega. Falhas passageiras são repetidas sozinhas, até três "
        "tentativas por evento (seção 5.5).")
    d.p("A tabela de chaves mostra a permissão, a validade e se a chave venceu. Para administradores, o quadro "
        "**Monitoramento** traz a rota de métricas do Prometheus e o link da documentação interativa da API.")

    d.secao("Sistema e conta", quebra=True)
    d.tela("tela-sistema.png", "Sistema e conta, aba Visão geral: os primeiros passos com o progresso e, logo abaixo, "
           "o painel Inteligência das respostas; mais abaixo ficam o pipeline de respostas e o acervo.", altura_max_mm=150)
    d.p("Para administradores, a Visão geral começa pelos **Primeiros passos**: senha trocada, inteligência "
        "escolhida, conteúdo pronto numa base, um agente, a primeira pergunta respondida, um canal para o público "
        "(widget, WhatsApp ou chave de API) e backup ligado. Cada pendência tem o botão **Abrir**, e o mesmo progresso "
        "aparece no topo do menu até tudo ficar pronto.")
    d.p("A tela tem abas. **Visão geral** fica para todos; **Ajustes**, **Diagnóstico**, **Manutenção**, "
        "**Atividades** e **Contas** aparecem só para administradores. O endereço guarda a aba (`/sistema?aba=ajustes`), "
        "e a paleta de comandos leva direto a cada uma. Na Visão geral, o pipeline de respostas aparece na ordem em que a "
        "pergunta passa por ele, com os parâmetros de busca, e a tampa preta resume o acervo.")
    d.sub("Inteligência das respostas [[novo]]")
    d.tela("tela-ia-local.png", "Painel Inteligência das respostas com a IA local pronta: o modelo em uso, o "
           "modelo do perfil e os modelos instalados.", altura_max_mm=70)
    d.p("Logo abaixo dos primeiros passos, o painel **Inteligência das respostas** mostra quem escreve as respostas "
        "agora, com uma bolinha verde quando a IA está pronta. Enquanto a IA local liga, instala ou baixa o modelo, ou "
        "quando o Ollama falta, o mesmo aviso aparece no alto do menu, em qualquer tela: bolinha azul piscando com a "
        "barra de progresso, ou âmbar quando as respostas saem direto dos documentos. Ele some quando a IA fica pronta.")
    d.tabela(["Item", "O que mostra ou faz"], [
        ("Modelo em uso", "O modelo local que está respondendo, ou \"Nenhum\" enquanto ele não fica pronto"),
        ("**Perfil da IA local**", "Para administradores: **Automático** (pelo computador), **Leve** (`qwen3.5:2b`) ou "
         "**Completo** (`qwen3.5:4b`). Ao trocar para o Completo, o modelo é baixado em segundo plano, com a barra de "
         "progresso no painel, e o atual continua respondendo"),
        ("Modelo do perfil", "O modelo que o perfil pede: `qwen3.5:4b` ou `qwen3.5:2b`"),
        ("Raciocínio nas perguntas difíceis", "Ligado no perfil Completo com um Qwen 3 ou 3.5: contas, comparações e "
         "perguntas com várias partes, quando cabe no tempo-alvo (`NEXO_LOCAL_AI_REASONING`)"),
        ("Tempo-alvo da resposta", "35 s por padrão (`NEXO_LOCAL_AI_TARGET`), ajustável em Ajustes › Inteligência"),
        ("Velocidade medida", "Tokens por segundo que o modelo em uso escreve neste computador, medidos ao abrir e a cada "
         "resposta"),
        ("Modelos instalados", "Tudo o que o Ollama tem baixado"),
        ("Cuidar da IA local sozinho", "Ligado: o Nexo liga o Ollama e baixa o modelo (`NEXO_LOCAL_AI_AUTO`)"),
        ("**Instalar a IA local**", "Só sem o Ollama e para administradores: baixa o instalador oficial, confere a "
         "assinatura e instala. Dá para continuar usando o Nexo enquanto isso"),
        ("**Baixar …**", "Baixa o modelo recomendado quando o atual é outro ou deu erro"),
        ("**Verificar de novo**", "Procura o Ollama e os modelos na hora"),
    ], larguras=["34%", "66%"])
    d.p("Com OpenAI, Groq ou outro serviço, o painel mostra o serviço em uso; no modo sem modelo, mostra que as "
        "respostas saem dos documentos.")
    d.sub("Sua conta")
    d.lista([
        "**Nome**: cada pessoa troca o próprio nome de exibição (`PATCH /api/auth/me`). O nome de usuário não muda.",
        "**Trocar senha:** pede a senha atual e a nova, que precisa ser diferente da atual. Ao trocar, todas as outras "
        "sessões da conta são encerradas; esta aba continua conectada com uma sessão nova.",
        "**Sair dos outros dispositivos**: encerra as sessões abertas em outros computadores e integrações sem "
        "trocar a senha. Útil depois de usar um computador compartilhado.",
        "**Senha trocada em** mostra a data da última troca ou redefinição da senha.",
        "**Ver tutorial** abre de novo o tutorial de primeiro acesso.",
    ])
    d.sub("Contas (administrador)")
    d.lista([
        "**Nova conta**: nome, usuário, senha e perfil. Funciona mesmo com o cadastro aberto desligado.",
        "**Redefinir senha**: define uma senha nova para a conta, encerra todas as sessões dela e libera o "
        "bloqueio por senhas erradas.",
        "Promover, rebaixar e excluir contas. Ninguém rebaixa nem exclui a própria conta, e o último administrador não "
        "pode ser rebaixado.",
    ])
    d.sub("Ajustes")
    d.tela("tela-ajustes.png", "Aba Ajustes: o provedor de IA escolhido na lista, os campos que ele pede e o teste de "
           "conexão de cada grupo.", altura_max_mm=120)
    d.p("Muda o provedor de IA, as chaves e os parâmetros do pipeline e do acesso com o servidor no ar. Os campos e as "
        "regras estão na seção 3.8. **Salvar** só fica ativo quando algo mudou; um erro de validação aparece no próprio "
        "campo, e cada grupo de provedor tem o seu botão de teste.")
    d.sub("Diagnóstico")
    d.tela("tela-diagnostico.png", "Aba Diagnóstico: o resumo na tampa preta e cada verificação com o que fazer.",
           altura_max_mm=110)
    d.p("O **diagnóstico rápido** roda ao abrir a aba e confere, em grupos: o servidor (banco relacional, espaço em "
        "disco), a segurança (senha padrão do administrador, segredo das sessões, cadastro aberto, CORS), os modelos "
        "(provedor e pacotes instalados), o acervo (documentos com falha, presos na fila, desatualizados, arquivos "
        "ausentes e trechos no banco vetorial), as integrações (webhooks falhando, conexões do WhatsApp) e a manutenção "
        "(backup e retenção). Cada aviso traz a orientação do que fazer. O **diagnóstico completo** também carrega o modelo "
        "de embeddings e faz uma chamada de teste ao modelo de linguagem, por isso leva mais tempo.")
    d.sub("Manutenção")
    d.tela("tela-manutencao.png", "Aba Manutenção: o backup automático com a frequência e os arquivos guardados, o backup "
           "manual, as conversas antigas e as ações sobre o acervo.", altura_max_mm=115)
    d.tabela(["Ação", "O que faz"], [
        ("Backup automático", "Frequência (6, 12 ou 24 horas, toda semana ou desligado), quantos guardar, "
         "**Fazer um agora** e **Baixar** cada arquivo de `data/backups`"),
        ("Baixar backup", "Um .zip com o banco SQLite, as contas, os ajustes, o segredo das sessões e os arquivos enviados "
         "(seção 10.5)"),
        ("Apagar conversas antigas", "Apaga as conversas não fixadas sem atividade há mais dias que o informado"),
        ("Reindexar falhas", "Coloca de novo na fila os itens que falharam"),
        ("Reindexar desatualizados", "Reindexa só os itens indexados com outra configuração de embeddings ou de trecho"),
        ("Reindexar tudo", "Reindexa o acervo inteiro, por exemplo depois de trocar o modelo de embeddings"),
        ("Limpar órfãos", "Apaga arquivos em `data/uploads` e vetores que não pertencem a nenhum item"),
        ("Compactar o banco", "VACUUM e checkpoint do SQLite, com o tamanho antes e depois"),
    ], larguras=["28%", "72%"])
    d.p("As reindexações entram na fila e seguem enquanto você usa o Nexo. Cada ação mostra o resultado na tela e entra "
        "no registro de atividades.")
    d.sub("Atividades")
    d.tela("tela-atividades.png", "Aba Atividades: quem fez o quê, quando, com os detalhes e o IP de origem.",
           altura_max_mm=110)
    d.p("O registro de atividades guarda entradas e tentativas falhas, cadastros, trocas e redefinições de senha, e a "
        "criação, alteração e exclusão de bases, textos, documentos, agentes, chaves, webhooks, conexões do WhatsApp, "
        "respostas prontas, contas e ajustes, além das manutenções e backups. Filtre por conta, tipo e período (1, 7, 30 "
        "ou 90 dias) e use **Exportar CSV** para guardar ou auditar fora do Nexo. Senhas, chaves e segredos nunca entram "
        "nos detalhes.")

    d.secao("Paleta de comandos e atalhos", quebra=True)
    d.tela("tela-comandos.png", "Paleta de comandos aberta com Ctrl + K.", altura_max_mm=105)
    d.p("Clique em **Ir para…** ou tecle `Ctrl + K` em qualquer tela, escreva parte do nome do que procura e tecle "
        "`Enter`. A paleta leva a qualquer tela, abre conversas e executa ações como nova conversa, criar agente, criar "
        "base, abrir o WhatsApp, trocar o tema e ver o tutorial.")
    d.tela("tela-atalhos.png", "Lista de atalhos, aberta com a tecla ? ou pelo botão Atalhos do menu.", altura_max_mm=100)
    d.tabela(["Atalho", "O que faz"], [
        ("`Ctrl + K`", "Abre a paleta de comandos"),
        ("`?`", "Mostra a lista de atalhos"),
        ("`Alt + N` / `Alt + B`", "Nova conversa / Busca nos trechos"),
        ("`Alt + D` / `Alt + W`", "Documentos / WhatsApp"),
        ("`/`", "Na conversa, volta para a caixa de pergunta; no WhatsApp, no começo da caixa, abre as respostas prontas"),
        ("Setas e `Enter`", "Escolhem e executam um comando da paleta; no tutorial, as setas avançam e voltam"),
        ("`Esc`", "Fecha a paleta ou o tutorial e interrompe a resposta que está sendo escrita"),
        ("`Enter`", "Envia a pergunta, a mensagem do WhatsApp e a busca"),
        ("`Shift + Enter`", "Quebra a linha"),
    ], larguras=["25%", "75%"])

    d.secao("Tema e celular", quebra=True)
    d.tela("tela-escuro.png", "Tema escuro: os mesmos materiais da caixa única em tons escuros.", altura_max_mm=110)
    d.lado(["O botão de tema alterna entre **Tema claro** e **Tema escuro**: fica no rodapé do menu, no canto da tela de "
            "entrada e no assistente, e também na paleta de comandos. Até a primeira troca, o Nexo segue o tema do Windows. "
            "A barra de título da janela, a tela de abertura e as janelas de PDF acompanham a escolha. No celular, "
            "o menu recolhe para o botão no topo, as listas abrem por botões e as colunas viram uma só. Na tela Chats com "
            "agentes, o modo lado a lado vira abas; na caixa do WhatsApp, a lista de contatos e a conversa se alternam.",
            "As respostas ao vivo e os botões Parar e Refazer funcionam igual no celular."],
           "tela-celular.png", "Conversa no celular, com o menu recolhido.", largura_mm=46, altura_max_mm=100)


def integracoes(d):
    d.capitulo("Integrações",
               "Outros sistemas podem perguntar ao Nexo e aos agentes, alimentar as bases, buscar nos trechos e receber "
               "avisos. Este capítulo mostra como autenticar com uma chave de API, como usar a pergunta direta, como "
               "receber respostas em streaming, como receber e conferir webhooks, como publicar um agente num site e "
               "como usá-lo em ferramentas compatíveis com a OpenAI.")
    d.secao("Autenticação por chave de API")
    d.p("Toda rota que aceita a sessão da interface também aceita uma chave de API. Envie a chave num destes cabeçalhos:")
    d.codigo("""
X-API-Key: nxk_Q2x5...                   # recomendado
Authorization: Bearer nxk_Q2x5...        # alternativa, para clientes que só enviam Bearer
""")
    d.lista([
        "A chave age em nome de quem a criou, limitada pela permissão escolhida ao criá-la.",
        "Formato: `nxk_` seguido de 43 caracteres. O prefixo (12 primeiros caracteres) identifica a chave nas telas sem expô-la.",
        "O Nexo guarda só o hash SHA-256 da chave. Se ela se perder, revogue e crie outra.",
        "Chave inválida ou revogada recebe 401 `INVALID_API_KEY`; chave vencida, 401 `API_KEY_EXPIRED`. Encerrar as "
        "sessões da conta não afeta as chaves de API.",
    ])
    d.sub("Permissão e validade")
    d.tabela(["Permissão", "`scope`", "O que a chave pode fazer"], [
        ("Completa", "`full`", "Tudo o que a conta pode fazer, inclusive as rotas de administrador se a conta for administradora"),
        ("Só consulta", "`ask`", "Perguntar (`/api/ask`, conversas e streaming), buscar nos trechos e ler bases, agentes e formatos"),
        ("Só alimentar bases", "`feed`", "Listar bases, enviar arquivos, criar e editar textos, importar e atualizar links"),
    ], larguras=["20%", "12%", "68%"])
    d.p("Fora do que a permissão libera, a resposta é 403 `KEY_SCOPE`. Uma chave restrita nunca age como administrador "
        "nem cria outras chaves. Na criação, `expires_days` (1 a 3650) define a validade; sem ele, a chave não vence.")
    d.sub("Limite de perguntas")
    d.p("Cada conta pode fazer até `NEXO_RATE_LIMIT` perguntas e buscas por minuto (60 por padrão), somando a interface "
        "e as chaves. Acima disso, a resposta é 429 `RATE_LIMITED` com o cabeçalho `Retry-After` dizendo quantos segundos "
        "esperar. O administrador muda o limite em Ajustes; 0 desliga.")
    d.sub("Chamadas pelo navegador (CORS)")
    d.p("Um site em outro endereço só consegue chamar a API pelo navegador se estiver em `NEXO_CORS_ORIGINS`, por exemplo "
        "`https://portal.empresa.com.br,https://intranet.empresa.com.br`. Integrações de servidor para servidor não precisam disso.")

    d.secao("Pergunta direta: /api/ask")
    d.p("Uma chamada, uma resposta com fontes. Sem `conversation_id`, nada é gravado. Com ele, o Nexo usa o histórico e "
        "grava a troca. Com `bot_id`, a pergunta vai para um agente: valem a base, as instruções, a saudação e a frase "
        "de quando não souber dele.")
    d.tabela(["Campo do corpo", "Tipo", "Regra"], [
        ("`question`", "texto", "Obrigatório, 1 a 4000 caracteres"),
        ("`bot_id`", "id ou null", "Opcional. Responde como o agente, só com a base dele"),
        ("`document_ids`", "lista de ids", "Opcional. Vazio consulta todos os documentos prontos (ou a base do agente)"),
        ("`conversation_id`", "id ou null", "Opcional. Conversa do próprio usuário cujo histórico será usado e onde a "
         "troca será gravada"),
    ], larguras=["24%", "18%", "58%"])
    d.codigo("""
curl -X POST http://127.0.0.1:8000/api/ask \\
  -H "X-API-Key: $NEXO_CHAVE" \\
  -H "Content-Type: application/json" \\
  -d '{"question": "Qual a temperatura de operação?", "bot_id": "ID_DO_AGENTE"}'
""", rotulo="curl")
    d.codigo("""
{
  "answer": "A faixa de operação vai de 5 °C a 40 °C [1].",
  "answered": true,
  "grounded": null,
  "model": "ollama:qwen3.5:2b",
  "latency_ms": 2140,
  "conversation_id": null,
  "sources": [
    { "rank": 1, "document_id": "3f2a…", "document_title": "Manual de exemplo",
      "page": 5, "similarity": 0.71, "rerank_score": 0.93, "kind": "pdf",
      "excerpt": "Temperatura de operação: 5 °C a 40 °C…" }
  ]
}
""", rotulo="Resposta")
    d.codigo("""
import os
import requests

resp = requests.post(
    "http://127.0.0.1:8000/api/ask",
    headers={"X-API-Key": os.environ["NEXO_CHAVE"]},
    json={"question": "Como restaurar as configurações de fábrica?"},
    timeout=180,
)
resp.raise_for_status()
dados = resp.json()
print(dados["answer"])
for f in dados["sources"]:
    print(f"[{f['rank']}] {f['document_title']}, página {f['page']}")
""", rotulo="Python")
    d.codigo("""
const resp = await fetch("http://127.0.0.1:8000/api/ask", {
  method: "POST",
  headers: { "X-API-Key": process.env.NEXO_CHAVE, "Content-Type": "application/json" },
  body: JSON.stringify({ question: "Como restaurar as configurações de fábrica?" }),
});
if (!resp.ok) throw new Error((await resp.json()).message);
const dados = await resp.json();
console.log(dados.answer);
""", rotulo="JavaScript (Node.js 18+ ou navegador)")

    d.secao("Alimentando uma base pela API")
    d.p("Qualquer sistema pode acrescentar ou retirar informação de uma base. Os mesmos exemplos aparecem prontos, com os "
        "ids preenchidos, na aba Integrar da base. Os formatos aceitos são os da seção 4.6.")
    d.codigo("""
curl -X POST http://127.0.0.1:8000/api/bases/ID_DA_BASE/documents \\
  -H "X-API-Key: $NEXO_CHAVE" \\
  -F "files=@tabela-de-precos.xlsx" -F "files=@politica-de-trocas.docx"

curl -X POST http://127.0.0.1:8000/api/bases/ID_DA_BASE/texts \\
  -H "X-API-Key: $NEXO_CHAVE" -H "Content-Type: application/json" \\
  -d '{"title": "Horário de atendimento", "content": "Segunda a sexta, das 8h às 18h."}'

curl -X DELETE http://127.0.0.1:8000/api/documents/ID_DO_ITEM -H "X-API-Key: $NEXO_CHAVE"

curl -X POST http://127.0.0.1:8000/api/documents/bulk \\
  -H "X-API-Key: $NEXO_CHAVE" -H "Content-Type: application/json" \\
  -d '{"action": "move", "ids": ["ID_1", "ID_2"], "base_id": "ID_DA_BASE"}'
""")
    d.p("Em `/api/documents/bulk`, `action` é `reindex`, `delete` ou `move` (este com `base_id`). A ação vale só para os "
        "itens que a chave pode alterar; a resposta informa os itens aplicados e os pulados.")

    d.sub("Importando uma página ou arquivo por link")
    d.codigo("""
curl -X POST http://127.0.0.1:8000/api/bases/ID_DA_BASE/links \\
  -H "X-API-Key: nxk_..." -H "Content-Type: application/json" \\
  -d '{"url": "https://empresa.com.br/politica-de-trocas", "title": "Política de trocas"}'

curl -X POST http://127.0.0.1:8000/api/documents/ID_DO_ITEM/refetch -H "X-API-Key: nxk_..."
""")
    d.p("A primeira chamada cria o item e o coloca na fila. A segunda baixa de novo e devolve `changed: true` quando o "
        "conteúdo mudou (e o item vai para a fila) ou `false` quando está igual. Rede interna é recusada com 403 "
        "`PRIVATE_URL`; um endereço que não responde volta como 502 com `UNREACHABLE` ou `HTTP_ERROR`.")

    d.secao("Busca pela API")
    d.codigo("""
curl -X POST http://127.0.0.1:8000/api/search \\
  -H "X-API-Key: $NEXO_CHAVE" -H "Content-Type: application/json" \\
  -d '{"query": "torque dos parafusos", "limit": 5, "rerank": true, "base_id": "ID_DA_BASE"}'
""")
    d.p("A resposta traz `query`, `took_ms` e `results`, cada um com `rank`, `document_id`, `document_title`, `page`, "
        "`similarity`, `rerank_score`, `kind` e `excerpt`. Sem documento pronto, devolve 409 `NO_DOCUMENTS`.")

    d.secao("Webhooks")
    d.p("Webhooks avisam outro sistema quando algo acontece no Nexo. Só administradores cadastram webhooks.")
    d.diagrama(f"""
flowchart LR
  A1[{no("Fila de indexação", "document.ready · document.failed")}] --> B1
  A2[{no("Pergunta sem resposta", "question.unanswered")}] --> B1
  A3[{no("Avaliação “não ajudou”", "feedback.negative")}] --> B1
  A4[{no("WhatsApp", "whatsapp.message · whatsapp.handoff")}] --> B1
  subgraph W["nexo/webhooks.py"]
    direction TB
    B1[{no("1 · Seleciona os ativos inscritos")}] --> B2[{no("2 · Monta {event, created_at, data}")}]
    B2 --> B3[{no("3 · Assina com HMAC-SHA256", "segredo do webhook")}]
    B3 --> B4[{no("4 · POST em segundo plano", "até 3 tentativas · 1 s e 3 s")}]
  end
  B4 --> C1[{no("Sistema externo", "confere X-Nexo-Signature e X-Nexo-Delivery")}]
  B4 --> C2[{no("Grava nx_webhook", "last_status · last_error · last_delivery_at")}]
  class B1,B2,B3,B4 escuro
  class A1,A2,A3,A4,C1,C2 claro
{ESTILO_FLUXO}
style W fill:#F5F4F4,stroke:#E8E7E6
""", "De onde vêm os eventos, o que o módulo de webhooks faz e onde o resultado de cada entrega é gravado.",
               altura_max_mm=100)
    d.tabela(["Evento", "Quando", "Dados em data"], [
        ("`document.ready`", "Um item termina de indexar", "id, title, pages, chunks"),
        ("`document.failed`", "A indexação de um item falha", "id, title, error"),
        ("`question.unanswered`", "Uma pergunta fica sem resposta, no chat ou em /api/ask", "question, conversation_id, username"),
        ("`feedback.negative`", "Uma avaliação passa a ser \"não ajudou\"", "message_id, question, answer, username"),
        ("`whatsapp.message`", "Chega uma mensagem de cliente no WhatsApp", "channel_id, contact_id, phone, name, text"),
        ("`whatsapp.handoff`", "Um contato passa a aguardar atendente", "channel_id, contact_id, phone, name, reason, text"),
        ("`ping`", "Botão Testar", "Entrega de teste, síncrona"),
    ], larguras=["27%", "38%", "35%"])
    d.codigo(f"""
POST /recebe-nexo HTTP/1.1
Content-Type: application/json
User-Agent: Nexo/{VERSAO}
X-Nexo-Event: whatsapp.handoff
X-Nexo-Delivery: 7b0e4c2a9f1d4e8b8c3a5d6e7f809a1b
X-Nexo-Attempt: 1
X-Nexo-Signature: sha256=5d2b0c9e...

{{"event": "whatsapp.handoff",
 "created_at": "2026-11-12T14:32:08+00:00",
 "data": {{"channel_id": "9c1e…", "contact_id": "41ab…", "phone": "5521999990000",
          "name": "Cliente", "reason": "not_found", "text": "Vocês abrem no feriado?"}}}}
""", rotulo="Formato da entrega")
    d.p("O receptor deve recalcular o HMAC sobre o corpo bruto, exatamente como chegou, e comparar em tempo constante.")
    d.codigo("""
import hashlib
import hmac


def assinatura_valida(corpo: bytes, cabecalho: str, segredo: str) -> bool:
    esperado = "sha256=" + hmac.new(segredo.encode(), corpo, hashlib.sha256).hexdigest()
    return hmac.compare_digest(esperado, cabecalho or "")
""", rotulo="Python")
    d.sub("Novas tentativas")
    d.tabela(["Resultado da tentativa", "O que o Nexo faz"], [
        ("Resposta 2xx", "Entrega concluída; grava o status"),
        ("Erro de rede, tempo esgotado, 5xx ou 429", "Tenta de novo: a segunda tentativa sai 1 s depois, a terceira 3 s "
         "depois da segunda"),
        ("Outros 3xx e 4xx", "Não tenta de novo; o receptor recusou a entrega"),
        ("Terceira tentativa sem sucesso", "Desiste; o último status e o erro ficam no webhook"),
    ], larguras=["38%", "62%"])
    d.p("`X-Nexo-Delivery` é único por evento e se repete igual em todas as tentativas; `X-Nexo-Attempt` conta 1, 2 e 3. "
        "Use o primeiro para descartar repetições: o mesmo evento pode chegar duas vezes se o receptor gravou mas "
        "demorou a responder. O resultado da última tentativa aparece na tela Integrações.")
    d.tabela(["Método", "Rota", "O que faz"], [
        ("RAW:<span class=\"metodo\">GET</span>", "`/api/webhooks`", "Lista os webhooks com eventos, situação e resultado da última entrega"),
        ("RAW:<span class=\"metodo\">POST</span>", "`/api/webhooks`", "Cria. Corpo {\"url\", \"events\", \"secret\"}; sem secret, um é gerado"),
        ("RAW:<span class=\"metodo\">PATCH</span>", "`/api/webhooks/{id}`", "Pausa ou reativa: {\"active\": false}"),
        ("RAW:<span class=\"metodo\">DELETE</span>", "`/api/webhooks/{id}`", "Exclui"),
        ("RAW:<span class=\"metodo\">POST</span>", "`/api/webhooks/{id}/test`", "Entrega ping na hora e devolve {\"status\", \"error\"}"),
    ], larguras=["13%", "33%", "54%"])

    d.secao("Boas práticas")
    d.lista([
        "Uma chave por sistema integrado, com nome claro, a menor permissão que resolve e uma validade. Revogar uma não "
        "derruba as outras.",
        "Trate o 429 esperando o tempo de `Retry-After` antes de tentar de novo.",
        "Responda ao webhook rápido e faça o trabalho pesado depois, numa fila do seu lado. Uma resposta lenta vira "
        "tempo esgotado e uma nova tentativa.",
        "Guarde os `X-Nexo-Delivery` já processados para ignorar repetições.",
        "Use HTTPS e confira a assinatura sempre, mesmo em rede interna.",
        "Use `question.unanswered` e `whatsapp.handoff` para abrir tarefas de curadoria das bases e avisar a equipe de atendimento.",
        "Registre o `X-Request-ID` de cada resposta do Nexo nos seus logs; ele localiza o pedido nos logs do servidor.",
    ])
    d.sub("Monitorando com o Prometheus")
    d.p("`GET /api/health/metrics` devolve, no formato de texto do Prometheus, pedidos e erros por rota, tempo de "
        "resposta, itens por situação, perguntas, fila de indexação e tempo no ar. A rota exige uma chave completa de um "
        "administrador:")
    d.codigo("""
scrape_configs:
  - job_name: nexo
    metrics_path: /api/health/metrics
    authorization: { type: Bearer, credentials: nxk_... }
    static_configs: [{ targets: ["nexo.empresa.com.br:8000"] }]
""")

    d.secao("Exportação de conversas")
    d.p("O ícone de exportar no topo da conversa e a rota `GET /api/conversations/{id}/export` baixam a conversa inteira "
        "em `markdown` (padrão) ou `json`, com as fontes de cada resposta. Vale também para as conversas com agentes. "
        "Para as perguntas de um período em planilha, use o CSV do painel (seção 4.10).")

    d.secao("Respostas em streaming")
    d.p("`POST /api/conversations/{id}/messages/stream` recebe o mesmo corpo de `POST /api/conversations/{id}/messages` e "
        "devolve `text/event-stream` (Server-Sent Events). A rota JSON antiga continua igual.")
    d.tabela(["Evento", "Dados", "Quando"], [
        ("`status`", "{\"stage\": \"searching\"} ou {\"stage\": \"writing\"}", "Antes da busca e quando o modelo começa a escrever"),
        ("`delta`", "{\"text\": \"…\"}", "Cada pedaço do texto da resposta, na ordem"),
        ("`done`", "{\"question\", \"answer\", \"conversation\"}", "Fim: o mesmo JSON da rota sem streaming. Só aqui a "
         "troca está gravada"),
        ("`error`", "{\"code\", \"message\"}", "Falha no meio do caminho; nada é gravado"),
    ], larguras=["14%", "40%", "46%"])
    d.codigo("""
curl -N -X POST http://127.0.0.1:8000/api/conversations/ID_DA_CONVERSA/messages/stream \\
  -H "X-API-Key: $NEXO_CHAVE" -H "Content-Type: application/json" \\
  -d '{"question": "Qual a temperatura de operação?"}'

event: status
data: {"stage": "searching"}

event: status
data: {"stage": "writing"}

event: delta
data: {"text": "A faixa de operação vai de 5 °C"}

event: delta
data: {"text": " a 40 °C [1]."}

event: done
data: {"question": {...}, "answer": {...}, "conversation": {...}}
""", rotulo="curl")
    d.p("Fechar a conexão antes do `done` cancela a resposta, como o botão Parar: nada é gravado. Para gerar de novo uma "
        "resposta já gravada, use `POST /api/messages/{id}/regenerate` com o id da resposta.")


def widget_e_openai(d):
    d.secao("Widget para sites", quebra=True)
    d.p("O widget coloca um botão de conversa no canto de qualquer site. O visitante pergunta e o agente responde só com a "
        "base dele, mostrando as fontes. Não precisa de conta, de iframe nem de biblioteca: é uma linha de código.")
    d.codigo('''
<script src="https://nexo.suaempresa.com.br/widget.js" data-nexo="nxw_..." async></script>
''', rotulo="HTML")
    d.tela("tela-widget-site.png", "O widget num site de exemplo: título e cor do widget, a pergunta do visitante e a "
           "resposta com as fontes.", altura_max_mm=120)
    d.tabela(["Item", "Como funciona"], [
        ("Chave pública", "`nxw_…`, identifica o widget e o agente. Não dá acesso a nada além de perguntar a esse agente. "
         "**Trocar a chave** invalida o código antigo"),
        ("Sites autorizados", "Domínios exatos (`www.loja.com.br`), com esquema (`https://loja.com.br`) ou com curinga "
         "(`*.loja.com.br`). Vazio libera qualquer site. O próprio Nexo sempre pode, para o **Testar aqui**"),
        ("Limite", "`NEXO_WIDGET_RATE_LIMIT` perguntas por minuto por visitante (10 por padrão) e 20 vezes isso para o "
         "widget inteiro; acima disso, 429 com `Retry-After`"),
        ("Conversa", "Fica no navegador do visitante (`sessionStorage`) e as últimas trocas seguem com a pergunta; o "
         "Nexo não grava as conversas do widget, só conta perguntas e perguntas sem resposta"),
        ("Fontes", "Documento e página dos trechos citados, quando **Mostrar as fontes** está ligado"),
        ("Pausar", "O botão some dos sites na hora, sem tirar o código"),
        ("Avisos", "Perguntas sem resposta disparam `question.unanswered` com `\"source\": \"widget\"`"),
    ], larguras=["22%", "78%"])
    d.p("O site também pode abrir o widget por um botão próprio: `window.NexoWidget.open()`, `close()`, `toggle()`, "
        "`ask(\"pergunta\")` e `reset()`. Com `data-open=\"true\"` no script, ele já carrega aberto. No celular, o widget "
        "ocupa a tela inteira.")
    d.lado(["O widget roda dentro de um Shadow DOM: os estilos do site não mexem nele e os dele não mexem no site. "
            "Todo texto vindo da resposta é tratado como texto, nunca como HTML.",
            "As rotas públicas ficam em `/api/public/widget/{chave}/config` e `/ask`. A pergunta vai como texto simples, "
            "sem pré-voo de CORS, e a resposta traz `Access-Control-Allow-Origin` só para os sites autorizados."],
           "tela-widget-celular.png", "O widget no celular.", largura_mm=50, altura_max_mm=105)
    d.nota("A lista de sites protege contra uso indevido no navegador.", "Quem chama a rota fora de um navegador consegue "
           "imitar o cabeçalho Origin. Por isso o limite por visitante e por widget vale sempre, e o agente só responde "
           "com a base dele.")

    d.secao("API compatível com OpenAI", quebra=True)
    d.p("As rotas `/v1/models` e `/v1/chat/completions` seguem o formato da API da OpenAI. Qualquer ferramenta que aceita "
        "um \"Base URL\" da OpenAI passa a usar os agentes do Nexo: n8n, Make, Typebot, Flowise, Dify, Open WebUI, "
        "LibreChat, LangChain e os SDKs oficiais. Cada agente vira um modelo, com o nome em minúsculas e hífens "
        "(`sofia-suporte`), e o modelo `nexo` consulta o acervo inteiro.")
    d.tela("tela-openai.png", "Integrações › API compatível com OpenAI: o Base URL, os modelos disponíveis e os exemplos.",
           altura_max_mm=110)
    d.codigo('''
from openai import OpenAI

cliente = OpenAI(base_url="https://nexo.suaempresa.com.br/v1", api_key="nxk_...")
resposta = cliente.chat.completions.create(
    model="sofia-suporte",
    messages=[{"role": "user", "content": "Como faço a troca do filtro?"}],
)
print(resposta.choices[0].message.content)
''', rotulo="Python")
    d.tabela(["Item", "Comportamento"], [
        ("Autenticação", "Uma chave de API do Nexo em `Authorization: Bearer nxk_…`; a permissão **Só consulta** basta"),
        ("Modelo", "O id da lista, o id interno do agente ou o nome dele; `nexo` usa todo o acervo"),
        ("Mensagens", "A última mensagem `user` é a pergunta; as trocas `user` e `assistant` anteriores são o histórico. "
         "Mensagens `system` são ignoradas: quem manda no tom é o agente, e as regras de base estrita valem sempre"),
        ("Resposta", "`choices[0].message.content` com o texto e, quando o agente cita fontes, a lista \"Fontes:\" no fim; "
         "`nexo.sources` traz documento, página e notas; `usage` é uma estimativa por caracteres"),
        ("Streaming", "`stream: true` devolve `chat.completion.chunk` em Server-Sent Events e termina em `data: [DONE]`"),
        ("Erros", "No formato da OpenAI: `{\"error\": {\"message\", \"type\", \"code\"}}`, com 401, 403, 404 "
         "`model_not_found`, 429 e 5xx"),
        ("Gravação", "Como a pergunta direta sem conversa: nada é gravado; perguntas sem resposta disparam o webhook"),
    ], larguras=["20%", "80%"])
    d.p("No n8n: **Credentials › New › OpenAI**, cole a chave e o Base URL (`https://seu-nexo/v1`) e escolha o modelo no nó "
        "**OpenAI Chat Model**. No Open WebUI: **Configurações › Conexões › API OpenAI**, com o mesmo endereço e a chave.")


def whatsapp(d):
    d.capitulo("WhatsApp",
               "Conecte um número, escolha o agente que atende e acompanhe os clientes pela caixa de entrada. O Nexo fala "
               "com o WhatsApp por três provedores: a Evolution API, com o seu próprio número pelo QR code; a API "
               "oficial da Meta; e um simulador para testar sem número.")
    d.secao("Escolhendo o provedor")
    d.tabela(["Provedor", "Como conecta", "Quando usar"], [
        ("Evolution API", "Servidor Evolution API v2 (seu ou contratado) e leitura de um QR code com o celular do número",
         "Usar o seu próprio WhatsApp ou WhatsApp Business já existente, sem aprovação da Meta"),
        ("API oficial (Meta)", "WhatsApp Cloud API: Phone Number ID, token de acesso, app secret e webhook HTTPS",
         "Operação oficial, com número verificado e regras da Meta"),
        ("Simulador", "Nada: as mensagens de cliente são simuladas pela tela", "Testar o agente, a passagem para atendente "
         "e a caixa de entrada antes de ligar um número real"),
    ], larguras=["20%", "42%", "38%"])

    d.secao("Conectando com a Evolution API (QR code)")
    d.passos([
        "Tenha um servidor Evolution API v2 no ar e crie nele uma instância (por exemplo `atendimento`). Anote o endereço "
        "do servidor e a chave de API.",
        "No Nexo, abra **WhatsApp › Conexões** e clique em **Nova conexão**. Escolha **Evolution API**, dê um nome, informe "
        "**Endereço do servidor**, **Chave da API** e **Instância**, escolha o agente e salve.",
        "Clique em **Mostrar QR code**. No celular, abra o WhatsApp › **Aparelhos conectados** › **Conectar um aparelho** e "
        "leia o código. A situação muda para **Conectado**.",
        "Informe o endereço público do Nexo (ou defina `NEXO_PUBLIC_URL`) e clique em **Registrar webhook**. O Nexo chama "
        "`POST /webhook/set/{instância}` com o evento `MESSAGES_UPSERT` e a URL `…/api/whatsapp/webhook/{id}?token=…`.",
        "Mande uma mensagem de outro celular para o número. Ela aparece na caixa de entrada e o agente responde.",
    ])
    d.nota("Envio e QR code.", "O Nexo envia texto com `POST {servidor}/message/sendText/{instância}` (cabeçalho "
           "`apikey`), busca o QR em `GET /instance/connect/{instância}` e a situação em "
           "`GET /instance/connectionState/{instância}`. Mensagens de grupos são ignoradas.")

    d.secao("Conectando com a API oficial da Meta")
    d.passos([
        "No painel de desenvolvedores da Meta, crie um app do tipo Business com o produto WhatsApp e anote o **Phone "
        "Number ID** do número, um **token de acesso** permanente (usuário do sistema) e o **app secret**.",
        "No Nexo, crie a conexão com o provedor **API oficial (Meta)**, preencha esses campos, a versão da API (padrão "
        "`v24.0`), escolha o agente e salve. O Nexo gera um **verify token**.",
        "Copie a URL do webhook mostrada na conexão (`https://seu-endereco/api/whatsapp/webhook/{id}`) e o verify token. "
        "No app da Meta, em **WhatsApp › Configuração › Webhook**, cole os dois e assine o campo **messages**.",
        "A Meta confirma com um GET (`hub.mode`, `hub.verify_token`, `hub.challenge`); o Nexo responde o desafio quando "
        "o token confere.",
        "Mande uma mensagem para o número de teste. O Nexo confere a assinatura `X-Hub-Signature-256` com o app secret e "
        "processa a mensagem.",
    ])
    d.nota("Janela de 24 horas.", "Pela API oficial, respostas livres só podem ser enviadas até 24 horas depois da última "
           "mensagem do cliente. Fora dessa janela, a Meta só aceita modelos aprovados, que o Nexo não envia; a mensagem "
           "fica marcada como falhou com o erro devolvido.")

    d.secao("Testando com o simulador")
    d.passos([
        "Crie uma conexão com o provedor **Simulador** e escolha o agente.",
        "Na caixa de entrada, use **Simular mensagem de cliente**: informe um número, um nome e o texto, e envie.",
        "O contato aparece como se tivesse escrito pelo WhatsApp, e o agente responde. Teste perguntas fora da base e a "
        "palavra \"atendente\" para ver a passagem para a equipe.",
    ])

    d.secao("Como o atendimento funciona")
    d.diagrama(f"""
flowchart TB
  A[{no("Mensagem do cliente", "webhook do provedor ou simulador")}] --> B[{no("Contato criado ou atualizado", "não lidas + 1 · evento whatsapp.message")}]
  B --> C{{"<b>Agente ligado no canal e no contato?</b>"}}
  C -- não --> E1[{no("Fica para a equipe")}]
  C -- sim --> D[{no("Agente responde com a base dele", "últimas NEXO_WHATSAPP_HISTORY mensagens · saudação · Fontes no fim")}]
  D --> F{{"<b>Não encontrou ou pediu atendente?</b>"}}
  F -- sim --> G[{no("Aguardando atendente", "agente pausa no contato · whatsapp.handoff")}]
  F -- não --> H[{no("Envio pelo provedor", "situação: enviada, entregue, lida ou falhou")}]
  G --> H
  class A,B,D,H claro
  class C,F escuro
  class E1,G cinza
{ESTILO_FLUXO}
""", "Caminho de uma mensagem de cliente até a resposta. A equipe pode assumir em qualquer ponto.", altura_max_mm=120)
    d.tabela(["Situação", "O que acontece"], [
        ("Cumprimento (\"oi\", \"bom dia\")", "O agente responde com a saudação dele"),
        ("Pergunta coberta pela base", "Resposta com citações [n] e, se ligado no agente, \"Fontes:\" com documento e página"),
        ("Pergunta fora da base", "Envia a frase \"quando não souber\" do agente, marca aguardando atendente e pausa o "
         "agente no contato"),
        ("Cliente pede atendente ou humano", "Responde \"Certo! Vou chamar uma pessoa da equipe...\", marca aguardando "
         "atendente e pausa o agente"),
        ("Mensagem enviada pelo celular do número", "Com a Evolution API, entra na conversa como Pelo celular, sem acionar o agente"),
        ("Confirmação de entrega (API oficial)", "As situações sent, delivered, read e failed atualizam a mensagem na tela"),
        ("Pessoa responde pela tela", "Envia como a equipe e pausa o agente naquele contato"),
        ("Devolver ao agente", "Religa a resposta automática no contato"),
        ("Mensagem que não é texto", "Fica registrada como mídia; o agente não responde"),
    ], larguras=["33%", "67%"])

    d.secao("Segurança")
    d.lista([
        "Tokens, app secret e chaves da Evolution ficam no banco e nunca voltam inteiros pela API: a tela mostra só os "
        "quatro últimos caracteres. Deixar o campo vazio ao editar mantém o valor.",
        "Webhook da Meta: verify token na confirmação e assinatura `X-Hub-Signature-256` (HMAC-SHA256 do corpo bruto com "
        "o app secret) em cada entrega; assinatura errada recebe 401.",
        "Webhook da Evolution: a URL leva um token aleatório (`?token=…`) que o Nexo confere a cada entrega.",
        "Só administradores criam e alteram conexões. Todos os usuários conectados podem atender na caixa de entrada.",
    ])

    d.secao("Solução de problemas")
    d.tabela(["Sintoma", "Causa provável", "O que fazer"], [
        ("QR code não aparece", "Endereço, chave ou instância da Evolution errados", "Confira os campos e se o servidor "
         "responde; veja a mensagem da situação"),
        ("Mensagens não chegam", "Webhook não registrado ou endereço não público", "Defina `NEXO_PUBLIC_URL` com HTTPS e "
         "clique em Registrar webhook (Evolution) ou confira o webhook no app da Meta"),
        ("Meta recusa a verificação", "Verify token diferente", "Copie o verify token exibido na conexão"),
        ("Entrega recebe 401", "App secret errado na conexão", "Copie de novo o app secret do app da Meta"),
        ("Mensagem marcada como falhou", "Token vencido ou fora da janela de 24 h", "Gere um token permanente; fora da "
         "janela, só modelos aprovados"),
        ("Agente não responde", "Sem agente no canal, resposta automática desligada ou contato com a equipe", "Escolha o "
         "agente, ligue a resposta automática e use Devolver ao agente"),
    ], larguras=["24%", "34%", "42%"])


def arquitetura(d):
    d.capitulo("Arquitetura",
               "O Nexo é um aplicativo de um único processo Python: a janela (pywebview sobre o WebView2) mostra a "
               "interface compilada, servida por um servidor FastAPI interno em 127.0.0.1. Os componentes pesados "
               "(modelos e banco vetorial) e o provedor de WhatsApp são plugáveis por configuração.")
    d.diagrama(f"""
flowchart LR
  N[{no("Janela do aplicativo", "WebView2 · React 19 + TypeScript + Vite")}] --> API
  S[{no("Sites e automações", "widget.js · /v1 compatível com OpenAI")}] --> API
  X[{no("Sistemas externos", "X-API-Key: nxk_… · recebem webhooks")}] --> API
  Z[{no("WhatsApp", "Evolution API ou Cloud API da Meta")}] --> API
  API[{no("API FastAPI interna · nexo/api", "127.0.0.1 · REST e SSE em /api · JWT com versão ou chave de API · X-Request-ID · webhook do WhatsApp")}]
  API --> U[{no("Contas", "nexo/users.py")}]
  API --> R[{no("Motor RAG", "nexo/rag/engine.py")}]
  API --> K[{no("Leitura de arquivos", "nexo/knowledge.py")}]
  API --> WA[{no("WhatsApp", "nexo/whatsapp.py")}]
  API --> J[{no("Fila de indexação", "nexo/jobs.py")}]
  API --> WH[{no("Webhooks", "nexo/webhooks.py")}]
  API --> MG[{no("Migração", "nexo/migrations.py")}]
  PA[{no("Pasta do Nexo", "nexo/watch.py · Documentos/Nexo")}] --> J
  R --> LG[{no("Linguagem", "nexo/rag/language.py · gíria, erro, sinônimos")}]
  R --> LX[{no("Busca por palavras", "nexo/rag/lexical.py · BM25 em memória")}]
  R --> E[{no("Embeddings", "HuggingFace, OpenAI ou Ollama")}]
  R --> RR[{no("Reranker", "HuggingFace ou Cohere")}]
  R --> IA[{no("IA local automática", "nexo/rag/local_ai.py · liga, escolhe e baixa")}]
  IA --> L[{no("Modelo de linguagem", "Ollama (Qwen), OpenAI ou compatíveis")}]
  R --> V[{no("Banco vetorial", "ChromaDB ou Qdrant")}]
  MG --> DB[{no("Banco relacional", "SQLite, PostgreSQL, MySQL, SQL Server")}]
  class API escuro
  class N,S,X,Z,U,R,K,WA,J,WH,MG,PA,LG,LX,IA claro
  class E,RR,L,V,DB cinza
{ESTILO_FLUXO}
""", f"Componentes do Nexo {VERSAO[:3]}. O WhatsApp entra pelo webhook público e sai pelo provedor configurado em "
     "cada conexão; a Pasta do Nexo alimenta a mesma fila de indexação dos envios pela tela.", altura_max_mm=135)

    d.secao("Módulos do código")
    d.tabela(["Arquivo", "Responsabilidade"], [
        ("`nexo/config.py`", "Lê o .env com pydantic-settings e define os caminhos em data/"),
        ("`nexo/db.py`", "Modelos SQLAlchemy das tabelas, criação automática e sessões"),
        ("`nexo/migrations.py`", "Migração automática: bancos da 2.0 (base padrão e única de sha256 por base) e, desde a "
         "2.3, qualquer coluna nova que falte"),
        ("`nexo/runtime.py`", "Ajustes pela tela: provedores, escolhas, endereços e chaves, validação, gravação em "
         "data/ajustes.json e data/segredos.json e aplicação sobre o .env"),
        ("`nexo/onboarding.py`", "Estado do assistente de configuração (data/instalacao.json) e a lista de primeiros passos"),
        ("`nexo/maintenance.py`", "Diagnóstico, ações de manutenção, retenção automática, backup automático com rotação "
         ", troca segura de embeddings (data/vetores.json), backup e restauração"),
        ("`nexo/audit.py`", "Registro de atividades com a conta, a ação, o alvo, os detalhes e o IP"),
        ("`nexo/links.py`", "Download de links com bloqueio da rede interna, checagem de cada redirecionamento e limite de tamanho"),
        ("`nexo/sample.py`", "Bases prontas: a Base de teste (exemplos/base-de-teste) e a base Programação "
         "(exemplos/guia-de-programacao), cada uma com o seu agente, e a criação automática na abertura"),
        ("`nexo/desktop.py`", "Aplicativo: pasta de dados, instância única, porta livre, servidor interno, janela "
         "WebView2, abertura de arquivos, restauração, primeira abertura configurada e a verificação do pacote"),
        ("`nexo/cli.py`", "Linha de comando `python -m nexo`: abre o aplicativo, configurar, senha, verificar "
         ", diagnostico, backup, restaurar, reindexar, base-de-teste, guia-de-programacao, contas e versao"),
        ("`desktop/iniciador.c`", "O `Nexo.exe` da raiz: janela de instalação em Win32 e GDI+, sem terminal; prepara o "
         "`.venv` e a interface quando mudam, em segundo plano, e abre o Nexo pelo "
         "código-fonte; gerado por `scripts/gerar_iniciador.py`"),
        ("`nexo/logs.py` / `nexo/context.py`", "Registros em texto ou JSON com o id do pedido, a conta e o IP"),
        ("`nexo/knowledge.py`", "Leitura de DOCX, ODT, EPUB, PPTX, XLSX, TXT, MD, CSV, JSON, HTML e textos em partes para "
         "indexar, com o limite de 50 MB por item dos pacotes zip"),
        ("`nexo/whatsapp.py`", "Provedores Evolution, Cloud e simulador, webhook, contatos, resposta do agente e passagem "
         "para atendente"),
        ("`nexo/users.py`", "Contas em JSON: cadastro, criação pelo administrador, autenticação, bloqueio, troca e "
         "redefinição de senha, versão da sessão, perfil, exclusão e tutorial visto"),
        ("`nexo/security.py`", "Tokens JWT (HS256) com a versão da sessão e chaves de API"),
        ("`nexo/api/deps.py`", "Identifica o usuário pelo token ou pela chave de API, confere a versão da sessão, o perfil, "
         "a permissão e a validade da chave e o limite de perguntas"),
        ("`nexo/jobs.py`", "Fila de indexação em uma thread, retomada de pendências e eventos document.*"),
        ("`nexo/webhooks.py`", "Seleciona os webhooks do evento, assina com HMAC e entrega em segundo plano, com até 3 tentativas"),
        ("`nexo/rag/engine.py`", "Divisão em trechos por seção, indexação, busca híbrida com fusão, cobertura da pergunta, "
         "reranking, contexto enxuto, prompt do agente, resposta extrativa, cache e resposta inteira ou em pedaços para o "
         "streaming"),
        ("`nexo/rag/language.py`", "Português do dia a dia: acentos, letras repetidas, risadas, gírias e abreviações, "
         "expressões, números por extenso, radicais (Snowball), sinônimos do atendimento, pesos das palavras, seções e "
         "cobertura"),
        ("`nexo/rag/lexical.py`", "Índice de palavras em memória (BM25), refeito do banco vetorial ao abrir: busca, "
         "vocabulário, correção de erros de digitação e assuntos da base"),
        ("`nexo/rag/local_ai.py`", "IA local automática: encontra e liga o Ollama, escolhe o modelo pelo computador, baixa "
         "com progresso, instala o Ollama e troca de modelo depois de falhas"),
        ("`nexo/rag/providers.py`", "Fábrica de LLM (inclusive o compatível com OpenAI e a IA local), embeddings, banco "
         "vetorial e reranker, e o teste de conexão de cada um"),
        ("`nexo/watch.py`", "Pasta do Nexo: vigia `Documentos\\Nexo`, cria bases e assistentes pelas subpastas e envia, "
         "atualiza e retira os arquivos"),
        ("`nexo/api/routes.py`", "Rotas REST de autenticação, sessões, documentos e ações em lote, conversas, streaming, "
         "Refazer, busca, métricas e CSV, chaves, webhooks, contas e sistema"),
        ("`nexo/api/agents.py`", "Rotas de bases de conhecimento, textos, formatos e agentes"),
        ("`nexo/api/whatsapp.py`", "Rotas das conexões, do webhook público, dos contatos, das mensagens e das respostas "
         "prontas do WhatsApp"),
        ("`nexo/api/system.py`", "Rotas de ajustes, teste dos provedores, assistente, diagnóstico, manutenção, backups "
         "automáticos, atividades, métricas do Prometheus, IA local e Pasta do Nexo"),
        ("`nexo/api/widgets.py`", "Cadastro dos widgets, rotas públicas com sites autorizados e limite por "
         "visitante, e o arquivo widget.js"),
        ("`nexo/api/openai_compat.py`", "Rotas /v1/models e /v1/chat/completions, com streaming e erros no formato da OpenAI"),
        ("`nexo/static/widget.js`", "O widget para sites, em JavaScript puro e Shadow DOM, sem dependências"),
        ("`frontend/src`", "Interface React: páginas (Agents, Chats, Bases, WhatsApp e as da 2.0), componentes (Tutorial, "
         "paleta, trechos, painel da IA local, cartão da Pasta do Nexo, arrastar e soltar em qualquer tela), cliente da API "
         "com leitura do streaming e temas"),
    ], larguras=["27%", "73%"])

    d.secao("Indexação de um item")
    d.lista([
        "O envio confere a extensão, o tamanho, o cabeçalho `%PDF` dos PDFs, o tamanho descompactado de cada item dos "
        "pacotes zip e o SHA-256 dentro da base; grava o arquivo em `data/uploads/<id>.<extensão>` e a linha em "
        "`nx_document` como PENDING.",
        "A fila lê o texto (pypdf para PDF, `nexo/knowledge.py` para os demais formatos e para os textos) em páginas ou partes.",
        "Cada página ou parte é dividida pelas seções do texto: títulos em Markdown, numerados (\"4. Cancelamento\"), em "
        "maiúsculas ou linhas curtas seguidas de um parágrafo. Cada seção vira trechos próprios.",
        "O SentenceSplitter do LlamaIndex divide cada seção em trechos de `NEXO_CHUNK_SIZE` tokens (300) com sobreposição "
        "(40). Cada trecho guarda `source_id`, `title`, `filename`, `page`, `chunk_index` e `section`.",
        "Os trechos vão para o banco vetorial e para o índice de palavras em memória, e o cache de respostas é limpo.",
        "Reindexar apaga os vetores antigos antes de gravar os novos. Ao terminar, a fila dispara `document.ready` ou "
        "`document.failed`.",
        "Ao abrir, documentos indexados por uma versão anterior (outro tamanho de trecho ou outro formato de índice) são "
        "reindexados em segundo plano e continuam respondendo enquanto isso.",
    ])

    d.secao("Respondendo uma pergunta", quebra=True)
    d.diagrama(f"""
flowchart TB
  P[{no("Pergunta", "conversa geral, /api/ask, agente, widget, WhatsApp ou Refazer")}] --> T[{no("Conversa? oi, vlw, o que você faz", "sim: resposta na hora, sem busca")}]
  T --> U[{no("Entender a pergunta", "gíria, abreviação, erro de digitação, sinônimos e pesos")}]
  U --> H[{no("Pergunta encadeada? junta o assunto anterior", "peso 0,5 · sem chamada ao modelo")}]
  H --> CA[{no("Cache", "mesma pergunta, mesma base e mesmo modelo: volta na hora")}]
  CA --> B[{no("Busca híbrida", "por significado (NEXO_TOP_K) + por palavras BM25 (NEXO_TOP_K) · fusão RRF")}]
  B --> R[{no("Reranking dos 10 primeiros", "cross-encoder · notas de 0 a 1")}]
  R --> C[{no("Corte · nota do reranker ou cobertura da pergunta", "forte: segue · fraco: 2 melhores · nada: “não encontrei” com assuntos")}]
  C --> L[{no("LLM com regras fixas e citações [n]", "contexto enxuto · status writing · eventos delta")}]
  L -. erro, demora ou sem modelo .-> X[{no("Resposta extrativa", "as frases dos trechos que respondem, com [n]")}]
  L --> F[{no("Resposta + fontes com página", "gravada no fim · evento done · guardada no cache")}]
  X --> F
  class U,B,C escuro
  class P,T,H,CA,R,L,F claro
  class X cinza
{ESTILO_FLUXO}
""", "Em destaque, as etapas que decidem se a resposta sai: entender a pergunta, achar os trechos pelos dois caminhos "
     "e conferir se eles cobrem a pergunta.", altura_max_mm=180)
    d.p("Quando nenhum trecho passa pelo corte, o modelo de linguagem não é chamado: a resposta padrão \"Não encontrei "
        "essa informação nos documentos selecionados.\" é gravada com `answered = false`, os webhooks ativos recebem "
        "`question.unanswered` e a pergunta entra nas lacunas do painel. Numa conversa geral, o escopo é a lista de "
        "documentos escolhida (ou todo o acervo pronto); numa conversa com agente, é a base dele.")
    d.p("**Busca híbrida.** A busca por significado (embeddings) acha trechos com outras palavras e o mesmo sentido; a "
        "busca por palavras (BM25) acha o termo exato, nomes, números e siglas que os embeddings pequenos confundem. As "
        "duas listas são somadas por Reciprocal Rank Fusion (k = 60): cada trecho ganha 1 / (60 + posição) em cada lista. "
        "Um trecho achado só pelas palavras recebe a similaridade calculada com o vetor guardado.")
    d.p("**Cobertura da pergunta.** Para cada trecho, o Nexo mede quanto das palavras importantes da pergunta ele "
        "contém, pesando pelo IDF (palavras raras pesam mais). A palavra exata ou da mesma família conta inteira; um "
        "sinônimo do dicionário conta 70%; números contam como bônus. Um trecho com nota do reranker acima de "
        "`NEXO_MIN_RERANK_SCORE` ou cobertura de 55% é forte; entre 30% e 55%, fraco. Isso evita recusar uma pergunta "
        "escrita de um jeito que o reranker não reconhece, e evita responder com um trecho que só fala de outro assunto.")
    d.p("**Notas do reranker.** O cross-encoder padrão devolve notas sem escala; o Nexo as converte para a faixa de 0 a 1 "
        "(sigmoide), a mesma do corte e das barras dos trechos. Seguem os trechos com ao menos um quinto da nota do "
        "melhor ou 60% da melhor cobertura, até `NEXO_TOP_N`. Só com trechos fracos, os 2 melhores vão ao modelo, que "
        "responde ou diz que não encontrou; sem modelo, a resposta é \"não encontrei\".")
    d.p("**Contexto enxuto.** Cada trecho entra no prompt com até 1.000 caracteres, resumido nas frases que tocam a "
        "pergunta e nas vizinhas, e o contexto inteiro fica em até 2.600 caracteres. Modelos pequenos respondem melhor e "
        "mais rápido com menos texto.")
    d.p("**Perguntas encadeadas.** Quando a pergunta depende da anterior (começa com \"e\" ou \"mas\", tem "
        "\"isso\", \"ele\" ou \"dela\", ou tem até duas palavras de conteúdo), as palavras da pergunta anterior entram "
        "na busca com metade do peso, e o prompt traz as últimas `NEXO_HISTORY_TURNS` trocas, resumidas e sem as "
        "citações antigas. Não há chamada extra ao modelo para reescrever a pergunta.")
    d.p("**Resposta extrativa.** Sem modelo, ou quando o modelo dá erro, passa do tempo limite ou devolve vazio, o Nexo "
        "escolhe até 3 frases dos trechos, pelas palavras da pergunta, pelo tipo de pergunta (valor, prazo, como fazer, "
        "comparação) e pela frase vizinha quando ela completa a resposta, e cita cada uma com [n]. A resposta nunca fica "
        "em branco.")
    d.p("**Cache.** Perguntas iguais (depois de entendidas), no mesmo escopo, com o mesmo agente e o mesmo modelo, voltam "
        "da memória por 30 minutos, até 256 respostas. Enviar, reindexar ou retirar um documento limpa o cache; "
        "**Refazer** e perguntas encadeadas não usam o cache.")
    d.p("**Resposta e recusa.** O modelo responde a parte que os trechos cobrem e diz o que faltou. Só uma resposta que é "
        "basicamente a frase padrão de quando não encontra vira `answered = false`; uma resposta parcial com citações é "
        "mantida com as fontes.")
    d.p("**Streaming.** Na rota `/messages/stream`, o mesmo caminho avisa `status` `searching` antes da busca e `writing` "
        "quando o modelo começa, manda o texto em eventos `delta` e só grava a troca no fim, no evento `done`. Se o "
        "modelo falhar antes de escrever, a resposta extrativa é enviada no lugar. Se a conexão cair ou o usuário clicar "
        "em Parar, nada é gravado.")
    d.p("**Refazer.** `POST /api/messages/{id}/regenerate` roda o pipeline de novo com a pergunta original e só o "
        "histórico anterior a ela, sem cache, e substitui a resposta no mesmo lugar da conversa: o texto, as fontes em "
        "`nx_message_source` e a avaliação anterior, que é apagada.")

    d.secao("Como o Nexo entende a pergunta", novo=True)
    d.p("Pessoas comuns não escrevem como o documento. Antes da busca, `nexo/rag/language.py` transforma a pergunta numa "
        "lista de termos com peso, sem chamar nenhum modelo, em menos de um milissegundo:")
    d.tabela(["Etapa", "Exemplo", "Resultado"], [
        ("Acentos, maiúsculas e letras repetidas", "\"minha net ta LENTAAA\"", "minha internet ta lenta"),
        ("Risadas e saudações no começo", "\"oi kkkk boa tarde, qual o horario\"", "qual o horario"),
        ("Gírias e abreviações", "\"vc\", \"qto\", \"pq\", \"net\", \"zap\", \"msg\", \"hj\"",
         "voce, quanto, porque, internet, whatsapp, mensagem, hoje"),
        ("Expressões do dia a dia", "\"2 via\", \"fim de semana\", \"dinheiro de volta\", \"quanto sai\", "
         "\"não funciona\"", "segunda via, sabado domingo, reembolso, quanto custa, defeito"),
        ("Números por extenso e valores", "\"três meses\", \"R$ 50\"", "3 meses, reais 50"),
        ("Erros de digitação", "\"mensalidadi\", \"multta\", \"reembolço\"", "corrigidos só para palavras que "
         "existem na base, pela distância de edição e pelo som"),
        ("Famílias de palavras", "\"cancelar\", \"cancelamento\", \"cancelado\"", "mesmo radical (Snowball "
         "português)"),
        ("Sinônimos do atendimento", "\"pagar\" · \"chefe\" · \"devolver\"", "também buscam boleto e fatura · "
         "gestor e supervisor · reembolso e estorno, com peso 0,45"),
        ("Pesos", "\"quanto custa a mensalidade, me fala ai\"", "mensalidade pesa 1; custa, 0,5; o resto é "
         "ignorado"),
    ], larguras=["30%", "34%", "36%"])
    d.p("As palavras de enquadramento (custo, valor, preço, tempo, prazo) pesam metade quando a pergunta tem outro "
        "assunto, e verbos genéricos (fazer, ter, saber, pedir, mexer) quase não pesam. Assim, \"como pedir reembolso\" "
        "busca reembolso, e não qualquer coisa que se peça. O dicionário de sinônimos cobre atendimento, cobrança, "
        "internet, escola, RH, saúde e condomínio, e vale para qualquer base; o vocabulário da própria base decide para "
        "onde os erros de digitação são corrigidos.")
    d.nota("Medido:", "na bateria de 139 perguntas de `exemplos/avaliacao` (seção 10.3), escritas com gíria, erro e sem as "
           "palavras dos documentos, o Nexo acerta 96% só com a busca e a resposta extrativa, em cerca de 9 ms por "
           "pergunta. O motor da 3.0, no mesmo modo e com as mesmas perguntas, acertava 32%.")

    d.secao("IA local automática", novo=True)
    d.p("Com o provedor **Automática** (`auto`), ou com o Ollama e o modelo `auto`, quem escreve as respostas é um modelo "
        "local escolhido pelo Nexo. `nexo/rag/local_ai.py` cuida do Ollama a partir da abertura e confere de novo a "
        "cada 30 segundos enquanto houver perguntas:")
    d.tabela(["Estado", "O que significa", "O que o Nexo faz"], [
        ("verificando", "Abriu agora ou um modelo falhou", "Procura o Ollama em `NEXO_OLLAMA_URL` e lista os modelos"),
        ("iniciando", "O Ollama está instalado, mas desligado", "Roda `ollama serve` em segundo plano, sem janela, no "
         "máximo a cada 2 minutos e só para endereços locais"),
        ("baixando", "Nenhum modelo leve conhecido está instalado", "Baixa o modelo do perfil (`qwen3.5:4b` ou "
         "`qwen3.5:2b`); se falhar, `qwen2.5:3b` ou `qwen2.5:1.5b`, com o progresso na tela"),
        ("pronto", "Um modelo está respondendo", "Usa o modelo preferido entre os instalados. No perfil Completo sem o "
         "`qwen3.5:4b`, baixa-o em segundo plano sem deixar de responder"),
        ("sem_ollama", "O Ollama não está instalado", "Responde com as frases dos documentos e mostra **Instalar a IA "
         "local** para o administrador"),
        ("instalando", "O administrador pediu a instalação", "Baixa o `OllamaSetup.exe` oficial, confere a assinatura "
         "digital da Ollama e instala em modo silencioso"),
        ("erro", "O Ollama não respondeu como esperado", "Mostra o motivo e continua respondendo pelos documentos"),
    ], larguras=["16%", "34%", "50%"])
    d.p("Um modelo que falha duas vezes seguidas é deixado de lado e o próximo da lista assume. Fora do raciocínio do "
        "perfil Completo, o modelo roda sem a etapa de “pensar”, com contexto de 4.096 tokens (8.192 no Completo) e até "
        "512 tokens por resposta (768 no Completo), e fica carregado por "
        "`NEXO_OLLAMA_KEEP_ALIVE`. `NEXO_LOCAL_AI_AUTO=false` desliga o ligar e o baixar automáticos: o Nexo usa só o "
        "que já estiver instalado.")
    d.sub("Tempo-alvo, raciocínio e conferência [[novo]]")
    d.p("Ao abrir, o Nexo faz uma leitura curta com o modelo para medir quantos tokens por segundo o computador lê e "
        "escreve, e reaprende a cada resposta. Antes de chamar o modelo, ele monta a resposta para tentar caber no "
        "tempo-alvo (`NEXO_LOCAL_AI_TARGET`, 35 s), nesta ordem:")
    d.tabela(["Passo", "O que o Nexo faz"], [
        ("Pergunta difícil", "Com conta, comparação ou várias partes, no perfil Completo e com um Qwen 3 ou 3.5, liga o "
         "modo de pensar (até 2.048 tokens) se couber no tempo-alvo. A resposta mostra `· raciocínio`"),
        ("Contexto", "Pergunta simples vai com até 2.600 caracteres de trechos; no Completo, as difíceis vão com até 5.200 "
         "e 2 trechos a mais"),
        ("Tamanho da resposta", "Calcula quantos tokens cabem depois de ler o prompt, de 120 até 512 (768 no Completo)"),
        ("Menos contexto", "Se a resposta mínima não couber, manda 60% e depois 35% do texto dos trechos"),
        ("Modelo leve", "Se ainda não couber, usa o modelo menor instalado, como o `qwen3.5:2b` no lugar do `qwen3.5:4b`"),
        ("Passar um pouco", "Se nada couber, usa a opção mais rápida e deixa a resposta terminar, sem cortar"),
    ], larguras=["24%", "76%"])
    d.p("O prompt também diz o formato de cada tipo de pergunta: valor primeiro em \"quanto\", Sim ou Não primeiro em "
        "\"posso\", passos numerados em \"como\", lado a lado em comparações, uma parte por item em perguntas duplas e a "
        "conta em uma linha quando há cálculo.")
    d.p("Depois da resposta, a conferência compara cada valor, prazo, porcentagem e número com tudo o que o modelo leu "
        "(trechos, pergunta, conversa e instruções), inclusive números por extenso e contas feitas só com valores dos "
        "trechos, como 420 + 290 = 710. Números de lista, citações e números soltos de um dígito ficam de fora. Um valor "
        "que não está nos documentos troca a resposta pelas frases dos documentos, marcada `extrativo · conferido`, e "
        "citações a trechos que não existem são retiradas.")
    d.p("Enquanto uma pergunta está sendo respondida, e enquanto o Nexo prepara e mede o modelo na abertura, a fila de "
        "indexação pausa entre um lote de 32 trechos e o seguinte e continua quando a resposta termina (a pausa dura no "
        "máximo 3 minutos por lote, para a fila não parar com perguntas seguidas). Assim, indexar um documento grande não "
        "disputa o processador com a IA local. Para cada resposta, o registro (`logs/nexo.log`) mostra quantos tokens o "
        "modelo leu e escreveu e em quanto tempo, e avisa se o modelo pensou com o raciocínio desligado.")
    d.p("Algumas versões do Ollama deixam o Qwen 3.5 pensar mesmo com o raciocínio desligado; com pouco espaço de "
        "resposta, o pensamento ocupa tudo e o texto chega vazio. Quando isso acontece, o Nexo repete a pergunta na hora "
        "com o pensamento desligado no próprio prompt (o bloco de pensamento vazio do modelo Qwen) e passa a usar esse "
        "jeito para aquele modelo até fechar o Nexo, em vez de cair na resposta montada só com as frases dos documentos.")

    d.secao("Como o agente responde")
    d.diagrama(f"""
flowchart TB
  P[{no("Pergunta ao agente", "chat, /api/ask com bot_id ou WhatsApp")}] --> C{{"<b>Conversa ou sem assunto?</b>"}}
  C -- sim --> S[{no("Saudação do agente, agradecimento, perguntas sugeridas ou pedido da dúvida", "sem busca e sem modelo")}]
  C -- não --> E[{no("Escopo = documentos prontos da base do agente", "filtro source_id IN (…) no banco vetorial")}]
  E --> B[{no("Entender, busca híbrida, reranking e corte", "NEXO_TOP_K · NEXO_MIN_RERANK_SCORE · cobertura")}]
  B --> PR[{no("Prompt: regras fixas + instruções do agente + trechos numerados", "nome e tom vêm das instruções; as regras prevalecem")}]
  B -. sem trechos ou sem base .-> N[{no("Frase “quando não souber” do agente", "ou “não encontrei” com os assuntos da base · answered = false")}]
  class C escuro
  class P,E,B,PR claro
  class S,N cinza
{ESTILO_FLUXO}
""", "O agente usa o mesmo pipeline das conversas, limitado aos documentos da base dele.", altura_max_mm=120)
    d.p("A base não é uma coleção vetorial separada: todos os trechos ficam na mesma coleção, e a busca do agente filtra "
        "pelos ids dos documentos prontos da base dele. Por isso mover um item entre bases não exige reindexar, e uma "
        "base sem conteúdo pronto nunca cai na busca de todo o acervo: o Nexo avisa que a base ainda não tem conteúdo.")

    d.secao("Como as alucinações são reduzidas")
    d.tabela(["Mecanismo", "Efeito"], [
        ("Conferência dos valores", "Valores, prazos, porcentagens e números da resposta são conferidos com os trechos; um "
         "valor inventado troca a resposta pelas frases dos documentos"),
        ("Conversa fora da busca", "Cumprimentos, agradecimentos e despedidas, em qualquer combinação, são respondidos "
         "sem busca; a saudação sai das pontas da pergunta antes da busca; sem palavra de assunto, o Nexo pergunta a dúvida"),
        ("Corte por reranking e por cobertura", "Trechos que não cobrem a pergunta são descartados; os que ficam perto "
         "do corte vão ao modelo, que decide. Sem trechos, o LLM não é chamado"),
        ("Busca por palavras", "Valores, prazos, nomes e siglas aparecem no trecho certo mesmo quando os embeddings "
         "confundem assuntos parecidos"),
        ("Contexto enxuto", "Só as frases que tocam a pergunta chegam ao modelo, o que reduz a mistura de assuntos"),
        ("Resposta extrativa", "Sem modelo ou com falha, a resposta é feita com as frases dos documentos, sem texto "
         "gerado"),
        ("Reranking com cross-encoder", "Reordena os candidatos por relevância real, com notas de 0 a 1"),
        ("Regras fixas no prompt", "Só os trechos, sem inventar valores, prazos, nomes ou passos; entender gíria e erro "
         "sem corrigir a pessoa; respostas parciais dizem o que faltou; assunto fora dos documentos recebe a frase padrão; "
         "citação [n] obrigatória; as instruções do agente não podem mudar essas regras"),
        ("Base por agente", "Cada agente só enxerga os documentos da própria base, o que evita misturar assuntos"),
        ("Temperatura 0,1", "Respostas estáveis e próximas do texto"),
        ("Verificação de fidelidade", "Opcional: confere se a resposta é sustentada pelos trechos"),
        ("Passagem para atendente", "No WhatsApp, o que o agente não sabe vai para uma pessoa em vez de virar palpite"),
        ("Painel de qualidade", "Mostra lacunas e respostas mal avaliadas para corrigir as bases"),
    ], larguras=["34%", "66%"])

    d.secao("Segurança")
    d.lista([
        "Senhas só como hash bcrypt; cinco erros seguidos bloqueiam o usuário por 5 minutos. A senha nova precisa ser "
        "diferente da atual (`SAME_PASSWORD`).",
        "Sessões com JWT assinado por `NEXO_SECRET`; a interface guarda o token só na aba aberta (`sessionStorage`).",
        "Cada token leva a versão da sessão da conta (`session_version`). Trocar a senha, Sair dos outros dispositivos e "
        "a redefinição pelo administrador sobem a versão, e os tokens antigos passam a receber 401 `SESSION_REVOKED`.",
        "Chaves de API só como hash SHA-256, exibidas uma vez e revogáveis, com permissão (completa, consulta ou "
        "alimentação) e validade opcionais.",
        "Limite de perguntas e buscas por minuto por conta (429 `RATE_LIMITED`) e CORS fechado por padrão.",
        "Importação de links sem acesso à rede interna: o endereço e cada redirecionamento são conferidos antes da conexão.",
        "Registro de atividades das ações sensíveis, com a conta e o IP, sem guardar senhas, chaves ou segredos.",
        "Webhooks assinados com HMAC-SHA256; cadastro restrito a administradores.",
        "Conexões do WhatsApp criadas só por administradores; segredos mascarados; webhook da Meta com assinatura e o da "
        "Evolution com token.",
        "Conversas visíveis apenas para o dono. Bases e agentes só são alterados por quem criou ou por um administrador; "
        "um item pode ser excluído por quem enviou, pelo dono da base ou por um administrador. As ações em lote seguem "
        "as mesmas regras, item a item.",
        "Envios validados pela extensão, pelo tamanho, pelo cabeçalho dos PDFs, pelo SHA-256 e, nos pacotes zip, pelo "
        "limite de 50 MB descompactados por item; nomes saneados e arquivos gravados com o id interno.",
        "Cabeçalhos `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy` e `Permissions-Policy` em todas as "
        "respostas; a API não é guardada em cache.",
        "Cada resposta leva `X-Request-ID`. Um id válido vindo do cliente ou do proxy é reaproveitado; sem ele, o Nexo gera um.",
        "Troca obrigatória da senha padrão do admin antes de liberar a sessão (403 `PASSWORD_CHANGE_REQUIRED`).",
        "Chaves dos provedores em `data/segredos.json`, com permissão só para o dono do arquivo, nunca devolvidas pela API "
        "e registradas no histórico só como \"(alterada)\".",
        "Widget com chave pública própria, sites autorizados, limite por visitante e por widget, corpo limitado a 32 KB e "
        "texto sempre tratado como texto no navegador.",
        "Rotas `/v1` com a mesma autenticação, permissão e limite de perguntas das demais.",
        "Painel entregue só para a janela do aplicativo, por um cookie `HttpOnly` e `SameSite=Strict` com uma chave "
        "aleatória gerada a cada abertura e comparada em tempo constante.",
        "Ponte da janela restrita: abrir documento só por id válido e com a sessão do usuário (a API confere a "
        "permissão), nomes de arquivo saneados e só nos formatos aceitos, restauração só para administradores e "
        "páginas internas de uma lista fixa.",
        "IA local: o Nexo só liga o Ollama e baixa modelos num endereço local; as chamadas ao Ollama não passam por "
        "proxy; nomes de modelo validados; baixar e instalar só para administradores, com registro de atividades.",
        "Instalação do Ollama só a partir do endereço oficial e só se a assinatura digital (Authenticode) for válida e "
        "da Ollama; o instalador baixado é apagado depois.",
        "Pasta do Nexo: lê só os formatos aceitos, até dois níveis de subpasta, ignora arquivos temporários e ocultos, "
        "não segue atalhos para fora da pasta e só retira do Nexo os documentos que ela mesma enviou.",
    ])

    d.secao("Aplicativo para Windows")
    d.diagrama(f"""
flowchart LR
  I[{no("Nexo.exe", "PyInstaller · instância única")}] --> W[{no("Janela", "pywebview + WebView2")}]
  I --> S[{no("Servidor interno", "Uvicorn + FastAPI · 127.0.0.1")}]
  W -->|"/janela?chave=…"| S
  S -->|"cookie nexo_janela"| W
  W -->|"ponte JS"| P[{no("Ponte da janela", "abrir documento · referência da API · restaurar")}]
  P --> S
  P --> F[{no("Arquivos", "PDF na janela · outros no Windows")}]
  S --> D[{no("Pasta de dados", "LOCALAPPDATA/Nexo/data")}]
  N[{no("Navegador", "sem o cookie da janela")}] -.->|"403 · só pelo aplicativo"| S
  class I,S escuro
  class W,P claro
  class D,F,N cinza
{ESTILO_FLUXO}
""", "O Nexo.exe sobe o servidor interno e a janela; o painel só é entregue para a janela.", altura_max_mm=95)
    d.tabela(["Etapa", "O que acontece"], [
        ("Abertura", "O Nexo.exe prepara `%LOCALAPPDATA%\\Nexo`, trava a instância única (abrir de novo traz a janela "
         "aberta para a frente) e mostra a tela de abertura"),
        ("Restauração pendente", "Se houver um backup escolhido em Restaurar backup, ele é aplicado antes de tudo"),
        ("Primeira abertura", "Sem `instalacao.json`, cria a Base de teste e o Agente de teste na fila e conclui o assistente"),
        ("Servidor interno", "Escolhe uma porta livre a partir de `NEXO_PORT`, gera a chave da janela e sobe o FastAPI"),
        ("Em segundo plano", "Reindexa documentos de versões anteriores, cria uma vez a base pronta Programação, "
         "prepara a IA local (liga o Ollama e baixa o modelo, se preciso) e começa a vigiar a Pasta do Nexo"),
        ("Janela", "Abre centralizada no monitor, no tamanho que cabe na área útil, com a barra de título no tema "
         "escolhido; entra por `/janela?chave=…`, recebe o cookie e carrega o painel com zoom de 75%"),
        ("Fechamento", "Com documentos na fila, pede confirmação; para o servidor, encerra a fila e limpa os arquivos "
         "temporários. O que ficou na fila volta na próxima abertura"),
    ], larguras=["24%", "76%"])


def banco_de_dados(d):
    d.capitulo("Banco de dados",
               "Resumo da estrutura dos dados. As tabelas são criadas e migradas automaticamente; a versão detalhada, "
               "com índices, restrições, decisões e consultas, está em Banco-de-Dados-Nexo.pdf.")
    d.secao("Onde cada dado fica")
    d.tabela(["Camada", "Local padrão", "Conteúdo"], [
        ("Banco relacional", "`data/nexo.db`", "Bases, documentos, agentes, conversas, mensagens, fontes, avaliações, "
         "chaves, webhooks, WhatsApp, respostas prontas e o registro de atividades"),
        ("Ajustes", "`data/ajustes.json`", "Valores alterados pela tela Ajustes, por cima do .env"),
        ("Chaves dos provedores", "`data/segredos.json`", "Chaves da OpenAI, do serviço compatível e da Cohere salvas pela tela"),
        ("Assistente", "`data/instalacao.json`", "Quando e por quem o assistente de configuração foi concluído e quais "
         "bases prontas já foram criadas (`bases_prontas`)"),
        ("Espaço vetorial", "`data/vetores.json`", "Qual modelo de embeddings gerou os vetores atuais"),
        ("Pasta do Nexo", "`data/pasta.json`", "Caminho vigiado e, para cada arquivo, o documento criado, a data de "
         "alteração e o tamanho"),
        ("Índice de palavras", "memória", "BM25 dos trechos, refeito a partir do banco vetorial a cada abertura; não "
         "ocupa disco"),
        ("Backups automáticos", "`data/backups/nexo-auto-*.zip`", "As cópias periódicas, das mais novas às mais antigas"),
        ("Banco vetorial", "`data/chroma/` ou `data/qdrant/`", "Trechos, embeddings e metadados de origem"),
        ("Arquivos", "`data/uploads/<id>.<extensão>`", "Arquivos originais enviados às bases"),
        ("Contas", "`data/usuarios.json`", "Usuários, perfis, hashes de senha, versão da sessão e tutorial visto"),
        ("Segredo", "`data/.segredo`", "Chave das sessões quando NEXO_SECRET está vazio"),
    ], larguras=["20%", "32%", "48%"])

    d.secao("Diagrama de relacionamentos", quebra=True)
    d.diagrama(ER_DIAGRAMA, "As tabelas do Nexo. `nx_api_key`, `nx_webhook`, `nx_quick_reply` e `nx_audit` se ligam "
               "às contas pelo nome de usuário, sem chave estrangeira; `nx_widget` pertence a um agente.", altura_max_mm=205)

    d.secao("Tabelas")
    d.tabela(["Tabela", "Uma linha por", "Ligações"], [
        ("`nx_knowledge_base`", "Base de conhecimento", "Pai de nx_document (CASCADE) e de nx_bot"),
        ("`nx_document`", "Arquivo ou texto de uma base", "base_id para nx_knowledge_base; único (base_id, sha256)"),
        ("`nx_bot`", "Agente", "base_id para nx_knowledge_base; pai das conversas do agente (CASCADE)"),
        ("`nx_conversation`", "Conversa", "bot_id para nx_bot (CASCADE), nulo nas conversas gerais"),
        ("`nx_conversation_document`", "Documento no escopo de uma conversa", "CASCADE dos dois lados"),
        ("`nx_message` / `nx_message_source` / `nx_feedback`", "Mensagem, trecho citado, avaliação", "Refazer troca a "
         "resposta, as fontes e apaga as avaliações dela"),
        ("`nx_api_key` / `nx_webhook`", "Chave de API (com scope e expires_at), webhook", "Pelo nome de usuário, sem chave estrangeira"),
        ("`nx_quick_reply`", "Resposta pronta do WhatsApp", "created_by pelo nome de usuário; títulos repetidos recusados pela API"),
        ("`nx_audit`", "Atividade registrada", "actor pelo nome de usuário; índices por data, conta e ação"),
        ("`nx_whatsapp_channel`", "Número conectado", "bot_id para nx_bot (SET NULL)"),
        ("`nx_whatsapp_contact`", "Cliente de um número", "channel_id (CASCADE); único (channel_id, phone)"),
        ("`nx_whatsapp_message`", "Mensagem recebida ou enviada", "contact_id (CASCADE)"),
    ], larguras=["38%", "26%", "36%"])

    d.secao("Coleção vetorial")
    d.tabela(["Campo", "Conteúdo"], [
        ("`id`", "UUID v5 calculado de documento + posição do trecho"),
        ("`embedding`", "Vetor do modelo de NEXO_EMBED_MODEL, distância de cosseno"),
        ("`document`", "Texto do trecho"),
        ("`metadata.source_id`", "nx_document.id de origem; usado nos filtros de escopo, no filtro da base de cada agente e na exclusão"),
        ("`metadata.title` / `filename` / `page` / `chunk_index`", "Título, nome do arquivo, página ou parte (a partir de 1) "
         "e posição do trecho"),
        ("`metadata.section`", "Título da seção de onde o trecho veio, quando o texto tem títulos"),
    ], larguras=["36%", "64%"])

    d.secao("Arquivo de usuários")
    d.codigo("""
{
  "versao": 1,
  "usuarios": [
    { "username": "admin", "name": "Administrador", "role": "admin",
      "password_hash": "$2b$12$...", "created_at": "2026-01-01T12:00:00+00:00",
      "last_login_at": null, "tutorial_done_at": null,
      "session_version": 0, "password_changed_at": null }
  ]
}
""")
    d.p("O arquivo é regravado de forma atômica. Nomes de usuário têm de 3 a 32 caracteres minúsculos (letras, números, "
        "ponto, hífen e sublinhado). O administrador cria contas, redefine senhas, muda perfis e exclui contas pela tela "
        "Sistema e conta; o login pré-definido só é recriado se não houver nenhum administrador. `tutorial_done_at` "
        "guarda quando a conta viu o tutorial. `session_version` sobe a cada troca ou redefinição de senha e a "
        "cada Sair dos outros dispositivos, e `password_changed_at` guarda a última troca de senha. Para "
        "redefinir uma senha esquecida sem a tela, rode `python scripts/redefinir_senha.py nome-do-usuario` no servidor.")

    d.secao("Migração automática")
    d.p("Ao subir sobre um banco da 2.0, `nexo/migrations.py` cria as tabelas novas, acrescenta as colunas novas, cria a "
        "base \"Acervo geral\" e liga a ela todos os documentos existentes. No SQLite, a tabela `nx_document` é "
        "reconstruída seguindo os 12 passos oficiais (para trocar o único de sha256 pelo único por base); nos outros "
        "bancos, `ALTER TABLE`. Nenhum vetor precisa ser recalculado.")
    d.p("Desde a 2.3, a migração compara cada tabela com o modelo e acrescenta as colunas que faltam com "
        "`ALTER TABLE ... ADD COLUMN` e o valor padrão: `nx_document.index_signature` e `source_url`, `nx_bot.suggestions`, "
        "`nx_conversation.pinned`, `nx_api_key.scope` e `expires_at`. As tabelas `nx_quick_reply` e `nx_audit` são criadas. "
        "Depois disso, os documentos prontos sem assinatura recebem a da configuração atual, então nada é reindexado.")
    d.p("A 3.1 não muda tabelas nem colunas. A assinatura do índice ganha o formato 3 (trechos por seção, de 300 "
        "tokens, com `section`), então os documentos da 3.0 aparecem como desatualizados e são reindexados sozinhos na "
        "primeira abertura, um a um, sem sair do ar. Em `data/ajustes.json`, o Ollama com `llama3.1` vira a IA local "
        "automática; outros modelos escolhidos à mão ficam como estão.")

    d.secao("Outro banco relacional")
    d.tabela(["Banco", "Driver", "NEXO_DATABASE_URL"], [
        ("PostgreSQL", "`pip install \"psycopg[binary]\"`", "`postgresql+psycopg://usuario:senha@host:5432/nexo`"),
        ("MySQL / MariaDB", "`pip install pymysql`", "`mysql+pymysql://usuario:senha@host:3306/nexo`"),
        ("SQL Server", "`pip install pyodbc`", "`mssql+pyodbc://usuario:senha@host/nexo?driver=ODBC+Driver+18+for+SQL+Server`"),
    ], larguras=["19%", "31%", "50%"])
    d.p("O DDL de referência está em `docs/schema-postgresql.sql` e `docs/schema-sqlite.sql`, e o resumo em "
        "`docs/banco-de-dados.md`.")


def api(d):
    d.capitulo("API",
               "A interface usa a mesma API REST que fica disponível para integrações. A documentação interativa "
               "(OpenAPI) abre em http://127.0.0.1:8000/api/docs.")
    d.secao("Autenticação")
    d.p("Fora `/api/health`, `/api/health/ready`, `/api/auth/options`, `/api/auth/login`, `/api/auth/register` e o "
        "webhook público `/api/whatsapp/webhook/{id}`, todas as rotas exigem `Authorization: Bearer <token JWT>` ou uma "
        "chave de API. As rotas marcadas como admin devolvem 403 `FORBIDDEN` para os demais. Todas as respostas trazem "
        "`X-Request-ID`.")

    def m(x):
        return f'RAW:<span class="metodo">{x}</span>'

    d.secao("Rotas")
    d.tabela(["Método", "Rota", "Descrição"], [
        "Sessão e conta",
        (m("GET"), "`/api/health`", "Situação do servidor e versão"),
        (m("GET"), "`/api/health/ready`", "Prontidão: confere o banco; 503 quando ele não responde"),
        (m("GET"), "`/api/auth/options`", "Cadastro aberto e se o login pré-definido ainda está ativo"),
        (m("POST"), "`/api/auth/login` · `/api/auth/register`", "Entrar e criar conta"),
        (m("GET / PATCH"), "`/api/auth/me`", "Usuário da sessão, com tutorial_done_at; PATCH {\"name\"} troca o próprio nome"),
        (m("PUT"), "`/api/auth/password`", "Trocar a própria senha. Encerra as outras sessões e devolve uma sessão nova (200)"),
        (m("POST"), "`/api/auth/sessions/revoke`", "Sair dos outros dispositivos; devolve uma sessão nova para este"),
        (m("PUT"), "`/api/auth/tutorial`", "Marcar o tutorial como visto ({\"done\": true}) ou para rever (false)"),
        (m("GET"), "`/api/system/status`", "Configuração ativa, números do acervo (com desatualizados) e operação"),
        (m("GET"), "`/api/system/ia`", "Quem escreve as respostas: modo, estado da IA local, modelo em uso, recomendado, "
         "instalados, progresso e último erro"),
        (m("POST"), "`/api/system/ia/verificar`", "Procura o Ollama e os modelos na hora"),
        (m("GET"), "`/api/system/pasta`", "Pasta do Nexo: ligada, caminho, arquivos e último erro"),
        "Sistema (admin)",
        (m("POST"), "`/api/system/ia/baixar`", "Baixa {\"model\"?} ou o recomendado (202); 409 `NOT_LOCAL`, `NO_OLLAMA` "
         "ou `BUSY`"),
        (m("POST"), "`/api/system/ia/instalar`", "Instala o Ollama no Windows (202); 409 `NOT_WINDOWS`, `ALREADY` ou `BUSY`"),
        (m("POST"), "`/api/system/pasta/verificar`", "Lê a Pasta do Nexo agora e devolve added, updated e removed; 409 "
         "`DISABLED`"),
        (m("GET / PUT"), "`/api/system/settings`", "Ajustes pela tela: ler com padrões, grupos, opções e chaves só como "
         "configured, ou alterar {\"values\": {...}}; a resposta traz rebuilt quando os embeddings mudaram"),
        (m("POST"), "`/api/system/providers/test`", "Testa {\"target\": llm | embedding | reranker, \"values\"?} sem salvar"),
        (m("GET"), "`/api/system/providers/ollama-models?url=`", "Modelos instalados no Ollama"),
        (m("GET / POST"), "`/api/system/setup`", "Estado do assistente e primeiros passos; POST {\"done\"} conclui ou reabre"),
        (m("GET / POST"), "`/api/system/backups`", "Backups automáticos (plano e arquivos) ou fazer um agora"),
        (m("GET"), "`/api/system/backups/{nome}`", "Baixa um backup automático"),
        (m("POST"), "`/api/system/settings/reset`", "Restaurar padrões do .env, todos ou só os de {\"keys\": [...]}"),
        (m("GET"), "`/api/system/diagnostics?deep=false`", "Diagnóstico rápido ou completo (deep=true)"),
        (m("POST"), "`/api/system/maintenance`", "{\"action\": reindex_failed | reindex_outdated | reindex_all | clean_orphans "
         "| purge_conversations | vacuum, \"days\"?}"),
        (m("GET"), "`/api/system/backup`", "Baixa o backup .zip"),
        (m("GET"), "`/api/audit` · `/api/audit/export`", "Registro de atividades (actor, action, days, offset, limit) e CSV"),
        (m("GET"), "`/api/health/metrics`", "Métricas no formato do Prometheus"),
        "Bases de conhecimento",
        (m("GET / POST"), "`/api/bases`", "Listar com os números de cada base, ou criar"),
        (m("GET / PATCH / DELETE"), "`/api/bases/{id}`", "Abrir, renomear ou excluir (409 se usada por agente ou se for a padrão)"),
        (m("GET / POST"), "`/api/bases/{id}/documents`", "Listar itens ou enviar arquivos (multipart, campo files)"),
        (m("POST"), "`/api/bases/{id}/texts`", "Criar um texto {\"title\", \"content\"}"),
        (m("POST"), "`/api/bases/{id}/links`", "Importar uma página ou arquivo {\"url\", \"title\"?}"),
        (m("POST"), "`/api/bases/sample?preset=teste|programacao`", "Criar a Base de teste ou a base Programação, com o "
         "agente (não duplica)"),
        "Widget para sites",
        (m("GET / POST"), "`/api/widgets`", "Listar e criar widgets (criar: administrador)"),
        (m("PATCH / DELETE"), "`/api/widgets/{id}`", "Alterar (sites, cor, agente, pausar) e excluir"),
        (m("POST"), "`/api/widgets/{id}/rotate`", "Trocar a chave pública"),
        (m("GET"), "`/widget.js`", "O script do widget"),
        (m("GET / POST"), "`/api/public/widget/{chave}/config` · `/ask`", "Rotas públicas do widget, sem login"),
        "Compatível com OpenAI",
        (m("GET"), "`/v1/models`", "Agentes como modelos, mais `nexo` para o acervo inteiro"),
        (m("POST"), "`/v1/chat/completions`", "Pergunta no formato da OpenAI, com `stream` opcional"),
        (m("GET"), "`/api/formats`", "Extensões aceitas e tamanho máximo"),
        "Documentos",
        (m("GET / POST"), "`/api/documents`", "Listar todos ou enviar (campo base_id opcional)"),
        (m("POST"), "`/api/documents/bulk`", "Ações em lote {\"action\": \"reindex\" | \"delete\" | \"move\", \"ids\", "
         "\"base_id\"?}; informa os itens pulados"),
        (m("GET / PATCH"), "`/api/documents/{id}`", "Detalhes; renomear (reindexa) ou mover de base (base_id, sem reindexar)"),
        (m("GET / PUT"), "`/api/documents/{id}/text`", "Ler ou editar um texto (reindexa)"),
        (m("GET"), "`/api/documents/{id}/file`", "Baixar o arquivo original"),
        (m("POST"), "`/api/documents/{id}/reindex`", "Reindexar"),
        (m("POST"), "`/api/documents/{id}/refetch`", "Baixar de novo do link de origem; changed diz se mudou"),
        (m("GET"), "`/api/documents/{id}/chunks`", "Trechos indexados, com offset, limit e q"),
        (m("DELETE"), "`/api/documents/{id}`", "Excluir arquivo, vetores e escopos"),
        "Agentes, conversas e busca",
        (m("GET / POST"), "`/api/bots`", "Listar ou criar agentes"),
        (m("GET / PATCH / DELETE"), "`/api/bots/{id}`", "Abrir, editar (inclusive suggestions) ou excluir (apaga as conversas do agente)"),
        (m("POST"), "`/api/bots/{id}/duplicate`", "Criar uma cópia do agente"),
        (m("GET / POST"), "`/api/conversations`", "Listar (filtros only=general|bots, bot_id e q, que procura no título e "
         "nas mensagens) ou criar (bot_id opcional)"),
        (m("GET / PATCH / DELETE"), "`/api/conversations/{id}`", "Abrir; renomear, mudar escopo ou fixar (pinned); excluir"),
        (m("GET"), "`/api/conversations/{id}/export`", "Exportar em markdown ou json"),
        (m("POST"), "`/api/conversations/{id}/messages`", "Perguntar (resposta JSON)"),
        (m("POST"), "`/api/conversations/{id}/messages/stream`", "Perguntar com resposta em Server-Sent Events: "
         "status, delta, done e error"),
        (m("POST"), "`/api/messages/{id}/regenerate`", "Refazer a resposta no lugar; renova as fontes e apaga a avaliação"),
        (m("POST"), "`/api/messages/{id}/feedback`", "Avaliar resposta {\"rating\", \"comment\"?}"),
        (m("POST"), "`/api/ask`", "Pergunta direta, com bot_id opcional"),
        (m("POST"), "`/api/search`", "Busca nos trechos, com base_id opcional"),
        (m("GET"), "`/api/metrics?days=30&bot_id=`", "Painel de qualidade, com by_bot e filtro por agente (ou geral)"),
        (m("GET"), "`/api/metrics/export?days=N`", "CSV com data, conversa, pergunta, respondida, avaliação, latência, fontes e comentário"),
        "WhatsApp",
        (m("GET / POST"), "`/api/whatsapp/channels`", "Listar conexões ou criar (admin)"),
        (m("PATCH / DELETE"), "`/api/whatsapp/channels/{id}`", "Editar, pausar ou excluir (admin)"),
        (m("GET"), "`/api/whatsapp/channels/{id}/status`", "Situação da conexão: open, connecting, close ou unknown"),
        (m("GET"), "`/api/whatsapp/channels/{id}/qrcode`", "QR code e código de pareamento (Evolution)"),
        (m("POST"), "`/api/whatsapp/channels/{id}/webhook`", "Registrar o webhook na Evolution ou obter a URL para a Meta"),
        (m("POST"), "`/api/whatsapp/channels/{id}/simulate`", "Simular mensagem de cliente (simulador)"),
        (m("GET / POST"), "`/api/whatsapp/webhook/{id}`", "Webhook público chamado pelo WhatsApp"),
        (m("GET"), "`/api/whatsapp/summary`", "Números da caixa de entrada"),
        (m("GET"), "`/api/whatsapp/contacts`", "Contatos, com channel_id, filter e q"),
        (m("GET / PATCH"), "`/api/whatsapp/contacts/{id}`", "Conversa (marca como lida); ligar ou pausar o agente, nome"),
        (m("POST"), "`/api/whatsapp/contacts/{id}/messages`", "Responder como a equipe"),
        (m("POST"), "`/api/whatsapp/contacts/{id}/suggest`", "Sugestão de resposta do agente, sem enviar"),
        (m("GET / POST"), "`/api/whatsapp/quick-replies`", "Respostas prontas: listar ou criar {title, body}"),
        (m("PATCH / DELETE"), "`/api/whatsapp/quick-replies/{id}`", "Editar ou excluir (quem criou ou admin)"),
        "Integrações e contas",
        (m("GET / POST / DELETE"), "`/api/keys` · `/api/keys/{id}`", "Chaves de API do usuário; POST {name, scope, expires_days}"),
        (m("GET / POST / PATCH / DELETE"), "`/api/webhooks` · `/api/webhooks/{id}`", "Webhooks (admin)"),
        (m("POST"), "`/api/webhooks/{id}/test`", "Entregar ping (admin)"),
        (m("GET / POST"), "`/api/users`", "Listar contas ou criar uma {name, username, password, role} (admin), mesmo com "
         "o cadastro fechado"),
        (m("PUT"), "`/api/users/{usuario}/password`", "Redefinir a senha {password}; encerra as sessões e libera o bloqueio (admin)"),
        (m("PATCH / DELETE"), "`/api/users/{usuario}`", "Mudar perfil ou excluir conta (admin)"),
    ], larguras=["17%", "42%", "41%"], cls="compacta")

    d.secao("Exemplo com curl")
    d.codigo("""
curl -X POST http://127.0.0.1:8000/api/auth/login \\
  -H "Content-Type: application/json" \\
  -d '{"username": "admin", "password": "Nexo@2026"}'

curl -X POST http://127.0.0.1:8000/api/bases \\
  -H "Authorization: Bearer SEU_TOKEN" -H "Content-Type: application/json" \\
  -d '{"name": "Suporte técnico"}'

curl -X POST http://127.0.0.1:8000/api/bots \\
  -H "Authorization: Bearer SEU_TOKEN" -H "Content-Type: application/json" \\
  -d '{"name": "Técnico", "base_id": "ID_DA_BASE", "greeting": "Olá! Como posso ajudar?"}'

curl -X POST http://127.0.0.1:8000/api/conversations \\
  -H "Authorization: Bearer SEU_TOKEN" -H "Content-Type: application/json" \\
  -d '{"bot_id": "ID_DO_AGENTE"}'

curl -X POST http://127.0.0.1:8000/api/users \\
  -H "Authorization: Bearer SEU_TOKEN" -H "Content-Type: application/json" \\
  -d '{"name": "Ana Souza", "username": "ana", "password": "Troque-1234", "role": "user"}'

curl -X POST http://127.0.0.1:8000/api/auth/sessions/revoke -H "Authorization: Bearer SEU_TOKEN"
""")

    d.secao("Erros")
    d.p("Todo erro volta como JSON com `code`, `message` e, quando for de campo, `fields`.")
    d.tabela(["HTTP", "code", "Quando"], [
        ("400", "`EMPTY` / `NO_FILES` / `UNKNOWN_DOCUMENT`", "Pergunta vazia, envio sem arquivos ou escopo com documento que não existe"),
        ("400", "`SELF` / `LAST_ADMIN`", "Rebaixar ou excluir a própria conta, ou o último administrador"),
        ("400", "`SAME_PASSWORD`", "Senha nova igual à atual"),
        ("400", "`INVALID_URL` / `INVALID_EVENTS`", "Webhook com URL inválida ou eventos desconhecidos"),
        ("400", "`NOT_A_TEXT` / `INVALID_PROVIDER`", "Editar como texto um item que é arquivo; provedor de WhatsApp desconhecido"),
        ("400", "`NOT_A_LINK` / `INVALID_SETTINGS` / `MAINTENANCE`", "Atualizar do link um item que não veio de "
         "link; ajuste fora das regras (em fields); ação de manutenção desconhecida"),
        ("401", "`UNAUTHENTICATED` / `SESSION_EXPIRED` / `INVALID_API_KEY`", "Sem credencial, token vencido ou chave inválida"),
        ("401", "`SESSION_REVOKED`", "Sessão encerrada por troca ou redefinição de senha ou por Sair dos outros dispositivos"),
        ("401", "`API_KEY_EXPIRED`", "Chave de API vencida"),
        ("401", "`INVALID_SIGNATURE`", "Webhook do WhatsApp com assinatura ou token errado"),
        ("403", "`FORBIDDEN` / `REGISTRATION_DISABLED`", "Rota de administrador, ação sobre conteúdo de outra pessoa ou cadastro fechado"),
        ("403", "`KEY_SCOPE` / `PRIVATE_URL`", "Rota fora da permissão da chave; link para a rede interna"),
        ("404", "`NO_SAMPLE`", "Base pronta desconhecida ou arquivos dela ausentes em exemplos/"),
        ("404", "`NOT_FOUND` / `FILE_MISSING`", "Registro inexistente ou de outro usuário; arquivo original ausente"),
        ("409", "`DUPLICATE` / `NO_DOCUMENTS` / `BASE_EMPTY`", "Arquivo repetido na base, pergunta sem documentos prontos ou "
         "agente com base vazia"),
        ("409", "`BASE_IN_USE` / `DEFAULT_BASE`", "Excluir base usada por agente ou a base padrão"),
        ("409", "`NAME_TAKEN`", "Resposta pronta com título repetido"),
        ("413 / 415", "`FILE_TOO_LARGE` / `NOT_A_PDF` / `UNSUPPORTED`", "Arquivo grande demais (inclusive item de pacote zip "
         "acima de 50 MB), PDF inválido ou formato não aceito"),
        ("422", "`VALIDATION`", "Corpo fora do formato, com os campos em fields"),
        ("429", "`LOCKED`", "Cinco senhas erradas seguidas"),
        ("429", "`RATE_LIMITED`", "Mais perguntas por minuto que NEXO_RATE_LIMIT; veja Retry-After"),
        ("502 / 503", "`LLM_FAILURE` / `PROVIDER` / `WHATSAPP`", "Modelo fora do ar, provedor ausente ou WhatsApp recusou o pedido"),
        ("502", "`UNREACHABLE` / `HTTP_ERROR` / `TOO_MANY_REDIRECTS`", "Link que não abre, responde erro ou "
         "redireciona demais"),
    ], larguras=["11%", "41%", "48%"])
    d.p("Na rota de streaming, um erro depois do início da resposta chega como evento `error` com os mesmos `code` e "
        "`message`, porque o status HTTP 200 já foi enviado.")


def qualidade(d):
    d.capitulo("Qualidade e manutenção",
               "Testes automatizados, medição da busca, integração contínua, backup, linha de comando, registros e "
               "solução de problemas.")
    d.secao("Testes automatizados")
    d.codigo("""
pip install -r requirements-ci.txt
python -m pytest
""")
    n = contar_testes()
    d.p(f"São {n} testes. Eles rodam sem internet nem modelos (embedding hash, modo extrativo, reranker desligado) e "
        "cobrem: login, bloqueio, cadastro, senhas, envio e indexação, resposta com fonte e página, pergunta fora do "
        "conteúdo, isolamento entre usuários, avaliação, arquivos inválidos e duplicados, permissões, remoção dos vetores, "
        "escopo, reranking, scripts, busca, exportação, métricas, chaves, pergunta direta, webhooks e contas; as bases, "
        "os textos, mover entre bases, agentes, conversas com agentes, a migração de um banco da 2.0, o tutorial e o "
        "WhatsApp (simulador, webhook da Meta com assinatura, Evolution com token, envio, passagem para atendente e sugestão).")
    d.p("Também na 3.4, `tests/test_dialogo.py` ganha a conversa como gente (\"tudo bem?\", insistência, \"tô bem, e vc?\", "
        "tom informal e formal, respostas que não se repetem, elogio, reclamação e risada) e as gírias e regionalismos, "
        "e `tests/test_linguagem.py`, as gírias nas perguntas.")
    d.p("Na 3.4 entram, em `tests/test_linguagem.py`, as perguntas difíceis (contas, comparações e várias partes), o "
        "formato de cada tipo de pergunta e a conferência dos valores (contas, números por extenso, listas e citações "
        "inexistentes); em `tests/test_ia_local.py`, o raciocínio só no perfil Completo, a volta às frases dos documentos "
        "quando o modelo inventa um valor, a medição de velocidade ao abrir, o tempo-alvo de 35 s (resposta mais curta, "
        "menos contexto ou modelo leve, sem cortar quando passa); e em `tests/test_desktop.py`, o ícone do Nexo pelo "
        "código-fonte.")
    d.p("Na 3.3 entram, em `tests/test_dialogo.py`, os cumprimentos em qualquer combinação (\"olá bom dia\", com o nome "
        "do agente, letras repetidas, emoji e risadas) e o \"Bom dia!\" devolvido; em `tests/test_linguagem.py`, a "
        "saudação retirada das pontas da pergunta e a resposta sem busca para mensagens sem assunto; e em "
        "`tests/test_ia_local.py`, o perfil da IA local (modelo por perfil, download do completo em segundo plano sem "
        "parar de responder, nova tentativa depois de 30 minutos, tempo limite de 180 s e o ajuste pela API).")
    d.p("Na 3.1 entram `tests/test_linguagem.py` (gírias, abreviações, letras repetidas, radicais e plurais, pesos, "
        "seções, correção de digitação só para palavras da base, cobertura, assuntos sugeridos, cache e a bateria de "
        "chatbots com no mínimo 90% de acerto), `tests/test_ia_local.py` (um Ollama de mentira que lista, baixa e "
        "responde: escolha do modelo, download com progresso e plano B, contexto de 4.096 tokens, sem \"pensar\", troca "
        "de modelo depois de falhas, resposta pelos documentos sem Ollama e as rotas) e `tests/test_pasta.py` (arquivos e "
        "subpastas que viram bases e agentes, atualização, retirada, links para fora da pasta e o que foi enviado pela "
        "tela, que nunca é apagado).")
    d.p("Na 3.0 entram `tests/test_dialogo.py` (cumprimentos, agradecimentos, despedidas e ajuda, perguntas encadeadas, "
        "histórico resumido e respostas parciais) e `tests/test_desempenho.py` (notas do reranker de 0 a 1, Ollama "
        "mantido carregado e sem \"pensar\", raciocínio baixo no Groq e no Gemini, pré-aquecimento e agente sem conteúdo "
        "que ainda cumprimenta), além de novos casos em `tests/test_engine.py` (corte relativo, segunda chance para "
        "trechos perto do corte, uma chamada ao modelo por pergunta e indexação fora da trava do motor).")
    d.p("A 2.2 trouxe `tests/test_streaming.py` e `tests/test_formatos.py`. Na 2.3 entram `tests/test_manutencao.py` "
        "(migração de um banco da 2.2, ajustes pela tela, índice desatualizado, diagnóstico, manutenção, backup e "
        "restauração, registro de atividades, permissão e validade das chaves, limite de perguntas, CORS, métricas, "
        "conversas fixadas, comentários, perguntas sugeridas, duplicação, painel por agente, respostas prontas, trechos, "
        "linha de comando, logs JSON e base de teste) e `tests/test_links.py` (importação e atualização por link, erros e "
        "bloqueio da rede interna, inclusive por redirecionamento).")

    d.secao("Medindo a recuperação")
    d.codigo("""
{"pergunta": "Como restaurar as configurações de fábrica?", "documento": "manual-exemplo.pdf", "pagina": 2}
{"pergunta": "Qual a temperatura de operação?", "documento": "manual-exemplo.pdf", "pagina": 5}
""")
    d.codigo("python scripts/avaliar.py exemplos/perguntas-exemplo.jsonl --detalhes")
    d.p("O script mostra, para a busca vetorial pura e com reranking, o acerto e o MRR. Repita depois de cada ajuste de parâmetros.")

    d.secao("Testando os chatbots", novo=True)
    d.p("`scripts/testar_chatbots.py` faz o que um cliente faria: indexa bases de exemplo, pergunta e confere se a "
        "resposta traz o que devia, ou se recusa quando o assunto não está nos documentos. As perguntas ficam em "
        "`exemplos/avaliacao/perguntas.jsonl`, uma por linha:")
    d.codigo("""
{"base": "fibramax", "nivel": "simples", "pergunta": "a instalação é de graça?", "contem": ["gratuita"]}
{"base": "fibramax", "nivel": "conversa", "pergunta": "e o ultra?", "historico": ["quanto custa o plano turbo"],
 "contem": ["149,90"]}
{"base": "rx200", "nivel": "fora", "pergunta": "me passa uma receita de lasanha"}
""")
    d.tabela(["Base", "Arquivos", "Assunto"], [
        ("rx200", "`exemplos/base-de-teste`", "Manual do roteador fictício RX-200, a Base de teste"),
        ("fibramax", "`exemplos/avaliacao/fibramax`", "Provedor de internet: guia do cliente (PDF), política de cobrança "
         "(DOCX) e canais de atendimento (TXT)"),
        ("escola", "`exemplos/avaliacao/escola`", "Regulamento de uma escola de idiomas (MD)"),
        ("rh", "`exemplos/avaliacao/rh`", "Manual do colaborador (TXT)"),
    ], larguras=["14%", "34%", "52%"])
    d.codigo("""
python scripts/testar_chatbots.py --rapido
python scripts/testar_chatbots.py --detalhes
python scripts/testar_chatbots.py --perguntas minhas.jsonl --base suporte=C:\\docs\\suporte
""")
    d.p("`contem` lista o que a resposta precisa trazer; alternativas vão separadas por `|`, como "
        "`\"9h às 14h|9h as 14h\"`. O nível `fora` espera a recusa, e `historico` traz as perguntas feitas antes.")
    d.p("`--rapido` roda sem modelos (busca por palavras e resposta extrativa), em segundos. Sem ele, usa os modelos "
        "configurados (embeddings, reranker e a IA local ou o serviço escolhido). `--base nome=pasta` testa as suas "
        "próprias bases, e `--saida` grava o relatório em JSON.")
    d.tabela(["Nível", "Perguntas", "Exemplo", "3.0", VERSAO], [
        ("Simples", "27", "\"vcs atendem sabado?\"", "33%", "100%"),
        ("Intermediárias", "69", "\"minha net ta mt lenta oq eu faço\"", "14%", "100%"),
        ("Complexas", "23", "\"comprei faz 10 meses e a fonte pifou, ainda ta na garantia? quem paga o frete?\"",
         "30%", "91%"),
        ("Conversa", "6", "\"e o ultra?\" depois de \"quanto custa o plano turbo\"", "67%", "100%"),
        ("Fora do assunto", "14", "\"me passa uma receita de lasanha\"", "100%", "79%"),
        ("**Total**", "**139**", "", "**32%**", "**96%**"),
    ], larguras=["20%", "13%", "41%", "12%", "14%"])
    d.p("Medido com `--rapido`, nas mesmas perguntas e no mesmo modo, com tempo mediano de 9 ms por resposta. A 3.0 "
        "recusava quase tudo, por isso acertava todas as perguntas fora do assunto. As falhas que sobram na "
        f"{VERSAO} são perguntas com duas partes ou com conta, que só um modelo de linguagem junta (somar mensalidade e "
        "material), e três perguntas fora do assunto que a resposta extrativa responde com um trecho parecido; com o "
        "modelo ligado, a regra de recusar assuntos fora dos documentos cuida delas. Rode sem `--rapido` no seu "
        "computador para medir com os modelos reais.")

    d.secao("Integração contínua")
    d.p("O workflow `.github/workflows/ci.yml` roda, a cada push e pull request, o `ruff check .`, os testes do Python e o "
        "build da interface. O `.github/workflows/desktop.yml` roda num Windows do GitHub quando uma release é publicada: "
        "gera o `Nexo.exe`, roda `Nexo.exe verificar`, monta o `Nexo-Setup-<versão>.exe` e o anexa à release.")

    d.secao("Commit automático diário")
    d.p("O workflow `.github/workflows/diario.yml` acrescenta a data e a hora em `.github/atividade.txt` e faz um commit "
        "todos os dias às 11h37 de Brasília. Para ativar, crie os segredos `GIT_NAME` e `GIT_EMAIL` em **Settings › Secrets "
        "and variables › Actions** e marque **Read and write permissions** em **Settings › Actions › General**.")

    d.secao("Backup")
    d.p("O jeito mais simples é o **backup automático**: ligue em Sistema e conta › Manutenção (ou no assistente) "
        "e o Nexo grava uma cópia em `data/backups` a cada 6, 12 ou 24 horas ou toda semana, guardando só as mais "
        "recentes. A tela mostra o próximo horário, a última falha, se houver, e o link para baixar cada arquivo. Copie "
        "essa pasta para outro disco ou para a nuvem de tempos em tempos.")
    d.p("Para uma cópia na hora, use **Baixar backup** em Sistema e conta › Manutenção; para voltar a uma cópia, "
        "**Restaurar backup** na mesma tela. Pelo código-fonte, também pela linha de comando:")
    d.codigo("""
python -m nexo backup --saida backups/nexo.zip
python -m nexo restaurar backups/nexo.zip --substituir
""")
    d.p("O .zip leva o banco SQLite (copiado de forma consistente, mesmo com o servidor rodando), as contas, os ajustes, "
        "o segredo das sessões, os arquivos enviados e um `manifesto.json` com a versão e as contagens. Os vetores não vão: "
        "a restauração, feita com o Nexo fechado (a tela fecha e reabre o Nexo sozinha), marca os documentos para "
        "reindexar na abertura. "
        "`--substituir` guarda a pasta de dados atual numa cópia antes de restaurar. Com bancos externos, faça o backup "
        "deles com a ferramenta do próprio banco no mesmo momento.")
    d.p("Para uma cópia completa, inclusive dos vetores, feche o Nexo e copie a pasta `%LOCALAPPDATA%\\Nexo\\data` inteira.")
    d.nota("O backup contém segredos.", "Os segredos dos webhooks, os tokens do WhatsApp, `data/.segredo` e as chaves de "
           "`data/segredos.json` estão nele. "
           "Guarde as cópias com o mesmo cuidado de uma senha.", alerta=True)

    d.secao("Linha de comando")
    d.tabela(["Comando", "O que faz"], [
        ("`python -m nexo`", "Abre o aplicativo: janela e servidor interno"),
        ("`python -m nexo verificar [--saida arquivo.txt]`", "Confere o pacote: módulos, servidor interno, painel "
         "fechado fora da janela, login, indexação, resposta e abertura de arquivo. No instalado: `Nexo.exe verificar`"),
        ("`python -m nexo configurar`", "Assistente no terminal: troca a senha padrão e escolhe o provedor de IA "
         "(Automática primeiro), com teste de conexão"),
        ("`python -m nexo senha <usuario>`", "Redefine a senha de uma conta, encerra as sessões e libera o bloqueio"),
        ("`python -m nexo diagnostico [--completo]`", "O diagnóstico da tela no terminal; termina com erro se houver falha"),
        ("`python -m nexo backup [--saida arquivo.zip]`", "Grava o backup"),
        ("`python -m nexo restaurar arquivo.zip [--substituir]`", "Restaura um backup, com o Nexo fechado"),
        ("`python -m nexo reindexar [--desatualizados | --todos]`", "Reindexa no terminal, com o Nexo fechado; sem opção, "
         "só os que falharam ou ficaram na fila"),
        ("`python -m nexo base-de-teste [--conta admin]`", "Cria a Base de teste e o Agente de teste, indexando na hora"),
        ("`python -m nexo guia-de-programacao [--conta admin]`", "Cria a base Programação com o Guia de Programação e o "
         "Agente de Programação, indexando na hora"),
        ("`python -m nexo contas`", "Lista as contas com perfil e último acesso"),
        ("`python -m nexo versao`", "Mostra a versão"),
    ], larguras=["46%", "54%"])
    d.p("Com um valor inválido no `.env`, os comandos dizem qual variável está errada e o valor recebido, em vez de um erro "
        "técnico; o aplicativo mostra o mesmo aviso na janela. A linha de comando é para quem roda pelo código-fonte; no "
        "aplicativo instalado, o diagnóstico, o backup, a restauração e a reindexação ficam em Sistema e conta.")

    d.secao("Registros e acompanhamento")
    d.p("No aplicativo instalado, os registros ficam em `%LOCALAPPDATA%\\Nexo\\logs\\nexo.log`, com uma cópia anterior "
        "quando passam de 5 MB. Cada pedido gera uma linha de registro com o método, a rota, o status, o tempo, a conta e o `X-Request-ID`. Com "
        "`NEXO_LOG_FORMAT=json`, cada linha é um objeto JSON, pronto para Loki, Elastic ou CloudWatch; `NEXO_LOG_LEVEL` "
        "controla o detalhe. Para acompanhar o servidor, use `/api/health/ready` na checagem de saúde e "
        "`/api/health/metrics` no Prometheus (seção 5.6). Quem fez o quê fica no registro de atividades (seção 4.12).")

    d.secao("Atualizando dependências")
    d.codigo("""
pip install --upgrade -r requirements.txt
cd frontend && npm update && npm run build
""")
    d.p("Depois, gere o instalador de novo com `desktop\\build.ps1`: a verificação do pacote acusa qualquer módulo que o "
        "empacotamento deixou de fora.")

    d.secao("Solução de problemas")
    d.tabela(["Sintoma", "Causa provável", "O que fazer"], [
        ("\"O Windows protegeu o computador\"", "Instalador sem assinatura digital", "Mais informações › Executar assim mesmo"),
        ("A janela não abre ou fica em branco", "Microsoft Edge WebView2 ausente", "Instale o WebView2 Runtime da Microsoft e "
         "abra o Nexo de novo"),
        ("\"O Nexo não conseguiu abrir\"", "Erro ao subir o servidor interno", "Veja `%LOCALAPPDATA%\\Nexo\\logs\\nexo.log`"),
        ("Abrir o Nexo só traz a janela para a frente", "Ele já está aberto (instância única)", "Use a janela aberta"),
        ("\"O painel do Nexo abre só pelo aplicativo\"", "Endereço aberto num navegador", "Abra pelo menu Iniciar ou pela "
         "pesquisa do Windows"),
        ("Menu mostra \"Respostas direto dos documentos\"", "Ollama não instalado ou IA local ainda não pronta",
         "Sistema e conta › Inteligência das respostas › **Instalar a IA local**; as respostas continuam saindo dos "
         "documentos enquanto isso"),
        ("\"Baixando a IA local\" não sai do lugar", "Sem internet ou conexão lenta", "Confira a internet; o download "
         "continua de onde parou ao clicar em Verificar de novo"),
        ("Resposta marcada \"extrativo\" ao lado do tempo", "Sem IA pronta, ou o modelo falhou ou passou de "
         "`NEXO_LLM_TIMEOUT`", "Veja o último "
         "problema em Inteligência das respostas; depois de duas falhas, o Nexo troca de modelo sozinho"),
        ("\"llama-server reported out-of-memory\"", "Contexto do Ollama maior que a memória livre", "Deixe NEXO_OLLAMA_CONTEXT "
         "vazio (4096 por padrão) ou use um modelo menor"),
        ("\"Instale o pacote ...\"", "Provedor sem a biblioteca", "pip install do pacote indicado"),
        ("Respostas lentas no perfil Completo", "O `qwen3.5:4b` roda só no processador", "O Nexo já encurta a resposta e "
         "usa o modelo leve quando precisa; para ir mais rápido, use o perfil Leve ou um computador com placa de vídeo"),
        ("Resposta marcada \"extrativo · conferido\"", "O modelo escreveu um valor que não está nos trechos", "Nada: a "
         "resposta veio das frases dos documentos para não passar um valor errado"),
        ("Item em Falhou: sem texto", "PDF digitalizado ou arquivo vazio", "Aplique OCR (OCRmyPDF) ou envie o texto pela aba Textos"),
        ("Formato não aceito (415)", "Extensão fora da lista", "Converta para PDF, DOCX, ODT, EPUB, PPTX, XLSX, TXT, MD, CSV, JSON ou HTML"),
        ("EPUB, PPTX, XLSX ou ODT recusado (413)", "Algum item do pacote passa de 50 MB descompactado", "Divida o arquivo ou "
         "reduza as imagens embutidas"),
        ("Agente diz que a base não tem conteúdo", "Base vazia ou itens ainda indexando", "Envie arquivos ou textos e aguarde Pronto"),
        ("Respostas sempre \"Não encontrei\"", "Cortes de relevância altos ou o documento não foi indexado",
         "Veja as notas na aba Testar e baixe os cortes (seção 3.3); confira se o item está Pronto"),
        ("Não entende uma palavra da sua área", "Termo próprio que não está no documento nem no dicionário",
         "Escreva a palavra no documento ao lado do termo oficial, como \"fatura (boleto)\", e salve"),
        ("Respostas lentas e o computador travando", "Modelo grande rodando no processador", "Volte para o modo "
         "Automática, use o Groq ou o modo sem modelo (seção 3.4)"),
        ("Arquivo da Pasta do Nexo não entrou", "Formato não aceito, arquivo temporário ou oculto, subpasta funda ou "
         "ainda sendo copiado", "Espere 10 segundos ou clique em Ler agora na tela Bases; confira o formato e o nome"),
        ("A primeira resposta demora mais", "Modelos sendo carregados", "Abra o chat alguns segundos antes; o Nexo carrega os "
         "modelos ao abrir a tela"),
        ("Resposta aparece só no fim, de uma vez", "Proxy guardando a resposta em buffer", "Desligue o buffer da rota de "
         "streaming (seção 3.6)"),
        ("Sessão encerrada de repente", "Senha trocada ou redefinida, ou Sair dos outros dispositivos (401 SESSION_REVOKED)",
         "Entre de novo com a senha atual"),
        ("Não consigo excluir uma base", "Algum agente usa a base, ou é a padrão", "Troque a base do agente antes"),
        ("Integração recebe 401", "Chave revogada ou errada", "Crie uma chave nova e confira o cabeçalho X-API-Key"),
        ("Receptor recusa a assinatura", "HMAC sobre o JSON reformatado", "Calcule sobre o corpo bruto e confira o segredo"),
        ("Receptor recebe o mesmo evento duas vezes", "Nova tentativa depois de uma resposta lenta", "Ignore repetições "
         "pelo X-Nexo-Delivery"),
        ("WhatsApp não recebe mensagens", "Webhook não registrado", "Veja a seção 6.7"),
        ("Tutorial não aparece mais", "Já foi visto pela conta", "Use Ver tutorial na paleta ou em Sistema e conta"),
        ("\"A interface não foi compilada\"", "Rodando pelo código-fonte sem o build", "cd frontend, npm ci e npm run build"),
        ("Nexo.exe diz que o Python não foi encontrado", "Python ausente, de 32 bits ou anterior ao 3.11", "Clique em "
         "Baixar o Python, instale o 3.12 de 64 bits e clique em Tentar de novo"),
        ("Nexo.exe avisa que o Nexo fechou ao abrir", "Erro na abertura pelo código-fonte", "Veja `.venv\\nexo-inicio.log` "
         "e o nexo.log; apague o `.venv` para reinstalar"),
        ("Esqueci a senha do admin", "Senha trocada e perdida", "Outro administrador usa Redefinir senha; sem nenhum, rode "
         "`python -m nexo senha admin` pelo código-fonte"),
        ("API em outra porta", "A 8000 estava ocupada; o Nexo usou a próxima livre", "Veja a porta em nexo.log ou defina "
         "NEXO_PORT no .env"),
        ("Testar conexão falha com 401", "Chave errada ou vencida no provedor", "Gere outra chave no painel do provedor e cole em Ajustes"),
        ("Testar conexão falha com 404", "Modelo ou endereço errado", "Confira o nome exato do modelo e o endereço terminado em /v1"),
        ("Respostas incompletas depois de trocar embeddings", "O acervo está sendo reindexado", "Acompanhe a fila em Documentos"),
        ("Widget não aparece no site", "Site fora da lista, widget pausado ou chave trocada", "Veja o console do navegador "
         "e os sites autorizados em Integrações"),
        ("Ferramenta diz model_not_found", "Nome do modelo diferente da lista", "Use um id de GET /v1/models"),
        ("Integração recebe 429", "Limite de perguntas por minuto atingido", "Espere o Retry-After ou aumente o limite em Ajustes"),
        ("Integração recebe 403 KEY_SCOPE", "Chave sem permissão para a rota", "Crie uma chave com a permissão certa"),
        ("Documentos \"índice desatualizado\"", "Modelo de embeddings ou tamanho do trecho mudou", "Reindexar desatualizados "
         "em Manutenção"),
        ("Importar link recusado (403)", "Endereço da rede interna", "Ligue NEXO_ALLOW_PRIVATE_URLS se for confiável"),
        ("Não sei o que está errado", "Vários motivos", "Rode o diagnóstico (tela ou `python -m nexo diagnostico`)"),
    ], larguras=["30%", "33%", "37%"])


def montar(temp):
    d = Documento("Manual técnico", temp)
    d.capa("Manual técnico",
           "Agentes de IA com bases de conhecimento próprias, chats com vários agentes e atendimento pelo WhatsApp, com "
           "respostas baseadas somente nos documentos enviados, num aplicativo para Windows. Instalação, configuração, "
           "cada tela, integrações, "
           "arquitetura, banco de dados, API e manutenção, passo a passo.")
    d.lugar_do_sumario()
    visao_geral(d)
    instalacao(d)
    configuracao(d)
    usando(d)
    integracoes(d)
    widget_e_openai(d)
    whatsapp(d)
    arquitetura(d)
    banco_de_dados(d)
    api(d)
    qualidade(d)
    return d
