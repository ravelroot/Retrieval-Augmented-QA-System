# Bash, PowerShell, Linux e outras linguagens
> Scripts de shell para automação e operação de servidores, o essencial da linha de comando do Linux e um panorama de PHP, Ruby, Dart, Scala, Elixir, R, Lua e Zig.

## Shell e Bash

### O que é um shell

Um shell é um interpretador de comandos: lê o que o usuário digita (ou um script), executa programas e devolve o resultado. Bash (Bourne Again Shell, de 1989) é o shell padrão da maioria das distribuições Linux e o mais usado em scripts de servidores, containers e pipelines de CI/CD. Outros shells: sh (POSIX, o mínimo portátil), zsh (padrão do macOS), fish, dash (o `/bin/sh` do Debian e Ubuntu) e PowerShell.

### Estrutura de um script Bash

```bash
#!/usr/bin/env bash
set -euo pipefail

readonly ORIGEM="${1:?informe a pasta de origem}"
readonly DESTINO="${2:-/var/backups}"
readonly DATA="$(date +%Y-%m-%d_%H%M)"
readonly ARQUIVO="${DESTINO}/backup_${DATA}.tar.gz"

log() {
  printf '[%s] %s\n' "$(date +%H:%M:%S)" "$*" >&2
}

limpar() {
  local dias="$1"
  find "$DESTINO" -name 'backup_*.tar.gz' -mtime +"$dias" -print -delete
}

trap 'log "falhou na linha $LINENO"' ERR

mkdir -p "$DESTINO"
log "Compactando $ORIGEM"
tar -czf "$ARQUIVO" -C "$(dirname "$ORIGEM")" "$(basename "$ORIGEM")"
log "Gerado $ARQUIVO ($(du -h "$ARQUIVO" | cut -f1))"
limpar 7
```

A primeira linha (shebang) indica o interpretador. `set -e` encerra o script no primeiro comando que falhar, `set -u` trata variáveis não definidas como erro e `set -o pipefail` faz um pipeline falhar se qualquer comando dele falhar. `trap` executa um comando ao receber um sinal ou erro (útil para limpar arquivos temporários com `trap ... EXIT`). Para executar: `chmod +x backup.sh` e `./backup.sh /dados`.

### Variáveis e expansões no Bash

- Atribuição sem espaços: `nome="Ana"`. Uso: `"$nome"` ou `"${nome}"`.
- Sempre coloque variáveis entre aspas duplas para evitar quebra por espaços e expansão de curingas.
- Aspas simples não expandem nada; aspas duplas expandem variáveis e comandos.
- Substituição de comando: `$(comando)`.
- Aritmética: `$(( a + b ))`.
- Valor padrão: `${VAR:-padrao}`; erro se vazio: `${VAR:?mensagem}`.
- Manipulação de texto: `${arquivo%.txt}` (remove sufixo), `${caminho##*/}` (nome do arquivo), `${texto/antigo/novo}` (substitui), `${#texto}` (tamanho).
- Variáveis especiais: `$0` (nome do script), `$1`… (argumentos), `$#` (quantidade), `$@` (todos os argumentos, use `"$@"`), `$?` (código de saída do último comando), `$$` (PID).
- Arrays: `itens=(a b c)`, `"${itens[@]}"`, `${#itens[@]}`; arrays associativos com `declare -A`.
- `export VAR=valor` torna a variável visível para processos filhos.

### Condicionais e laços no Bash

```bash
if [[ -f "$arquivo" && -s "$arquivo" ]]; then
  echo "arquivo existe e não está vazio"
elif [[ -d "$arquivo" ]]; then
  echo "é uma pasta"
else
  echo "não encontrado"
fi

for servidor in web1 web2 web3; do
  ssh "$servidor" uptime || echo "$servidor indisponível"
done

while IFS=, read -r nome email; do
  echo "Enviando para $nome <$email>"
done < contatos.csv

case "$1" in
  start) iniciar ;;
  stop) parar ;;
  *) echo "uso: $0 {start|stop}"; exit 1 ;;
esac
```

Testes comuns dentro de `[[ ]]`: `-f` (arquivo), `-d` (pasta), `-e` (existe), `-s` (não vazio), `-x` (executável), `-z` (texto vazio), `-n` (não vazio), `==` e `!=` (texto), `=~` (expressão regular), `-eq`, `-ne`, `-lt`, `-gt`, `-le`, `-ge` (números). Prefira `[[ ]]` a `[ ]` no Bash.

### Redirecionamento e pipes

- `>` grava a saída em arquivo (sobrescreve), `>>` acrescenta.
- `<` lê a entrada de um arquivo.
- `2>` redireciona erros; `2>&1` junta erros à saída; `&>` redireciona os dois.
- `|` (pipe) envia a saída de um comando para a entrada do próximo.
- `/dev/null` descarta a saída.
- Here document: `cat <<EOF ... EOF` envia várias linhas como entrada.
- `&&` executa o próximo comando só se o anterior deu certo; `||` só se falhou.
- Código de saída 0 significa sucesso; qualquer outro valor significa erro.

### Comandos essenciais do Linux

| Categoria | Comandos |
|---|---|
| Navegação e arquivos | `pwd`, `ls -la`, `cd`, `mkdir -p`, `cp -r`, `mv`, `rm -r`, `touch`, `ln -s`, `find`, `tree` |
| Leitura de texto | `cat`, `less`, `head`, `tail -f`, `wc -l` |
| Processamento de texto | `grep -rn`, `sed`, `awk`, `cut`, `sort`, `uniq -c`, `tr`, `xargs`, `jq` (JSON), `yq` (YAML) |
| Permissões | `chmod`, `chown`, `umask`, `sudo` |
| Processos | `ps aux`, `top`, `htop`, `kill`, `pkill`, `nohup`, `jobs`, `bg`, `fg` |
| Sistema | `df -h`, `du -sh`, `free -h`, `uname -a`, `uptime`, `lsblk`, `mount` |
| Rede | `ip a`, `ss -tulpn`, `ping`, `curl`, `wget`, `dig`, `nslookup`, `traceroute`, `nc`, `ssh`, `scp`, `rsync` |
| Pacotes | `apt` (Debian/Ubuntu), `dnf` ou `yum` (Red Hat/Fedora), `apk` (Alpine), `pacman` (Arch) |
| Serviços e logs | `systemctl status/start/enable`, `journalctl -u servico -f` |
| Compactação | `tar -czf`, `tar -xzf`, `zip`, `unzip`, `gzip` |
| Agendamento | `crontab -e`, timers do systemd |

### Permissões no Linux

Cada arquivo tem permissões de leitura (r = 4), escrita (w = 2) e execução (x = 1) para três grupos: dono (user), grupo (group) e outros (others). `chmod 755 script.sh` dá rwx ao dono e r-x aos demais; `chmod 640 config.env` dá rw- ao dono, r-- ao grupo e nada aos outros. `chown usuario:grupo arquivo` troca o dono. Permissões especiais: setuid, setgid e sticky bit (usado em `/tmp`). Em pastas, o x permite entrar na pasta.

### Estrutura de diretórios do Linux

`/` (raiz), `/bin` e `/usr/bin` (programas), `/etc` (configurações), `/home` (pastas dos usuários), `/root` (pasta do administrador), `/var` (dados variáveis: logs em `/var/log`, bancos em `/var/lib`), `/tmp` (temporários), `/opt` (programas opcionais), `/dev` (dispositivos), `/proc` e `/sys` (informações do kernel), `/mnt` e `/media` (montagens).

### Agendamento com cron

O cron executa comandos em horários definidos. A linha do crontab tem cinco campos: minuto, hora, dia do mês, mês e dia da semana. Exemplo: `30 2 * * 1-5 /opt/scripts/backup.sh >> /var/log/backup.log 2>&1` roda às 2h30 de segunda a sexta. `*/15 * * * *` roda a cada 15 minutos. A mesma sintaxe é usada em CronJobs do Kubernetes, no agendamento do GitHub Actions e no EventBridge Scheduler da AWS (este com um campo a mais).

### Boas práticas de scripts shell

Use `set -euo pipefail`, coloque variáveis entre aspas, use `local` dentro de funções, valide argumentos, use `mktemp` para arquivos temporários, não processe a saída de `ls` (use globs ou `find -print0` com `xargs -0`), verifique o script com ShellCheck e formate com shfmt. Quando a lógica passar de algumas dezenas de linhas, com estruturas de dados ou tratamento de erros complexo, prefira Python ou Go.

## PowerShell

PowerShell é o shell e linguagem de scripts da Microsoft. O Windows PowerShell 5.1 vem com o Windows; o PowerShell 7 (pwsh) é multiplataforma e de código aberto, baseado no .NET. A grande diferença em relação ao Bash é que o pipeline do PowerShell transporta objetos .NET, não texto: não é preciso recortar colunas com `awk` ou `cut`.

```powershell
Get-Process |
    Where-Object { $_.WorkingSet64 -gt 200MB } |
    Sort-Object WorkingSet64 -Descending |
    Select-Object -First 5 Name, Id, @{ Name = "MemoriaMB"; Expression = { [math]::Round($_.WorkingSet64 / 1MB) } }

$servicos = Get-Service | Where-Object Status -eq "Stopped"
$servicos | Export-Csv -Path .\parados.csv -NoTypeInformation -Encoding utf8

Invoke-RestMethod -Uri "https://api.exemplo.com/status" -Method Get -TimeoutSec 10
```

Conceitos do PowerShell: cmdlets no formato Verbo-Substantivo (`Get-ChildItem`, `Set-Location`, `New-Item`, `Remove-Item`, `Copy-Item`, `Invoke-WebRequest`, `Start-Process`); variáveis com `$`; `$_` ou `$PSItem` é o objeto atual do pipeline; `Get-Help`, `Get-Command` e `Get-Member` exploram comandos e objetos; operadores de comparação são palavras (`-eq`, `-ne`, `-gt`, `-lt`, `-like`, `-match`, `-contains`); tratamento de erros com `try/catch/finally` e `-ErrorAction Stop`; política de execução (`Set-ExecutionPolicy RemoteSigned -Scope CurrentUser`) controla quais scripts podem rodar; módulos são instalados da PowerShell Gallery com `Install-Module`. O separador de comandos é `;`, a continuação de linha usa o acento grave no fim da linha ou termina a linha com o pipe.

| Bash | PowerShell |
|---|---|
| `ls` | `Get-ChildItem` (alias `ls`, `dir`) |
| `cd` | `Set-Location` (alias `cd`) |
| `cat` | `Get-Content` (alias `cat`, `type`) |
| `grep` | `Select-String` |
| `ps` | `Get-Process` |
| `kill` | `Stop-Process` |
| `curl` | `Invoke-WebRequest`, `Invoke-RestMethod` |
| `export VAR=x` | `$env:VAR = "x"` |
| `echo` | `Write-Output` |
| `which` | `Get-Command` |

## Outras linguagens importantes

### PHP

PHP foi criado por Rasmus Lerdorf em 1994 e é a linguagem do lado do servidor de grande parte da web, incluindo WordPress, Drupal, Magento e a origem do Facebook. É interpretado, com tipagem dinâmica e tipagem gradual (declarações de tipo escalares e de retorno desde o PHP 7, `declare(strict_types=1)` para modo estrito). O PHP 8 trouxe compilador JIT, argumentos nomeados, union types, `match`, enums (8.1), propriedades `readonly`, atributos e o operador nullsafe `?->`. Ferramentas: Composer (gerenciador de pacotes, com o repositório Packagist), PHPUnit e Pest (testes), PHPStan e Psalm (análise estática). Frameworks: Laravel e Symfony. PSRs (PHP Standards Recommendations) padronizam autoload (PSR-4), estilo de código (PSR-12) e interfaces HTTP (PSR-7, PSR-15).

### Ruby

Ruby foi criado por Yukihiro "Matz" Matsumoto e lançado em 1995, com foco na felicidade do programador. É interpretado, dinâmico e totalmente orientado a objetos (até números são objetos), com blocos (`do ... end`), mixins por módulos e metaprogramação poderosa. O framework Ruby on Rails (2004) popularizou convenção sobre configuração, migrations e o padrão Active Record. Ferramentas: RubyGems e Bundler (pacotes), RSpec e Minitest (testes), RuboCop (estilo). O YJIT, JIT do CRuby, melhorou bastante o desempenho.

### Dart

Dart foi criado pelo Google (lançado em 2011) e é a linguagem do Flutter, framework de interfaces multiplataforma. Tem tipagem estática com null safety obrigatória, compilação JIT durante o desenvolvimento (hot reload) e AOT para produção (código nativo para Android, iOS, desktop) e para JavaScript e WebAssembly na web. Usa `async/await`, `Future` e `Stream`, e o gerenciador de pacotes pub (pub.dev).

### Scala

Scala combina orientação a objetos e programação funcional na JVM, com sistema de tipos avançado, case classes, pattern matching, implicits (givens no Scala 3) e coleções imutáveis. É usada em engenharia de dados com Apache Spark (escrito em Scala) e em sistemas concorrentes com Akka ou Apache Pekko.

### Elixir e Erlang

Erlang foi criado na Ericsson para sistemas de telefonia que não podem parar. Roda na máquina virtual BEAM, com processos extremamente leves e isolados, troca de mensagens, supervisores que reiniciam processos com falha (filosofia "let it crash") e atualização de código sem desligar o sistema. Elixir (2012, José Valim, brasileiro) roda na BEAM com sintaxe moderna, macros e o framework web Phoenix (com LiveView para interfaces em tempo real). O WhatsApp e o Discord usam Erlang e Elixir em partes críticas.

### R

R é uma linguagem para estatística e análise de dados, com o repositório CRAN, o conjunto de pacotes tidyverse (dplyr, ggplot2, tidyr), RStudio (IDE da Posit), R Markdown e Quarto para relatórios, e Shiny para painéis interativos. É forte em estatística acadêmica, bioestatística e epidemiologia.

### Lua

Lua é uma linguagem de script pequena e rápida, criada em 1993 na PUC-Rio, no Brasil, por Roberto Ierusalimschy, Luiz Henrique de Figueiredo e Waldemar Celes. É feita para ser embutida em outros programas: é usada em jogos (Roblox usa o dialeto Luau, World of Warcraft para add-ons), no Neovim, no Redis (scripts), no NGINX via OpenResty e em sistemas embarcados. O LuaJIT é uma implementação muito rápida.

### Zig

Zig é uma linguagem de sistemas que se propõe a ser uma alternativa moderna ao C, sem comportamento oculto (sem alocações ou fluxo de controle escondidos), com `comptime` (execução de código em tempo de compilação), alocadores explícitos e excelente interoperabilidade com C. O compilador do Zig também funciona como compilador C/C++ com compilação cruzada simples. O runtime Bun é escrito em Zig.

### SQL

SQL (Structured Query Language) é a linguagem declarativa para consultar e manipular bancos de dados relacionais. Ela tem um capítulo próprio neste guia.

## Comparação geral das linguagens

| Linguagem | Tipagem | Execução | Memória | Usos principais |
|---|---|---|---|---|
| C | Estática, fraca | Nativa (AOT) | Manual | Sistemas operacionais, embarcados |
| C++ | Estática | Nativa (AOT) | Manual com RAII | Jogos, navegadores, alto desempenho |
| Rust | Estática, forte | Nativa (AOT) | Ownership | Sistemas seguros, ferramentas, WebAssembly |
| Go | Estática, forte | Nativa (AOT) | GC | Nuvem, microsserviços, CLIs |
| Java | Estática, forte | Bytecode + JIT | GC | Sistemas corporativos, back-end |
| Kotlin | Estática, forte | Bytecode + JIT, nativo | GC | Android, back-end |
| C# | Estática, forte | IL + JIT ou AOT | GC | Back-end, Windows, jogos (Unity) |
| Swift | Estática, forte | Nativa (AOT) | ARC | iOS, macOS |
| Python | Dinâmica, forte | Bytecode interpretado | Contagem de referências + GC | Dados, IA, automação, web |
| JavaScript | Dinâmica, fraca | JIT | GC | Web front-end e back-end |
| TypeScript | Estática (apagada), estrutural | Transpilada para JS | GC | Web em grande escala |
| PHP | Dinâmica, gradual | Interpretada + JIT | Contagem de referências | Web, CMS |
| Ruby | Dinâmica, forte | Interpretada + JIT | GC | Web (Rails), scripts |
| Bash | Sem tipos (texto) | Interpretada | — | Automação, operação |

### Como escolher uma linguagem

Considere o domínio (web, mobile, dados, sistemas, embarcados), o ecossistema de bibliotecas, os requisitos de desempenho e latência, o conhecimento da equipe e a facilidade de contratar, o suporte de longo prazo, a plataforma de execução (navegador, JVM, nuvem, dispositivo) e a integração com o que já existe. Não há linguagem melhor em absoluto: Python para dados e IA, JavaScript/TypeScript para web, Java, C#, Go ou Kotlin para back-ends, Swift e Kotlin para mobile nativo, C, C++ e Rust para sistemas.

## Perguntas frequentes sobre Bash e outras linguagens

### O que significa set -euo pipefail?

São opções de segurança para scripts Bash: `-e` encerra o script quando um comando falha, `-u` gera erro ao usar variável não definida e `-o pipefail` faz um pipeline retornar erro se qualquer comando dele falhar, não só o último. Juntas evitam que um script continue rodando em estado inconsistente.

### Qual a diferença entre Bash e PowerShell?

O Bash trabalha com texto: cada comando recebe e devolve linhas de texto, tratadas com `grep`, `awk` e `sed`. O PowerShell trabalha com objetos .NET, com propriedades e métodos, o que dispensa recortar texto. Bash domina Linux e containers; PowerShell domina a administração de Windows e do Azure, mas os dois rodam nas três plataformas.

### Como tornar um script executável no Linux?

Adicione o shebang na primeira linha (`#!/usr/bin/env bash`), dê permissão de execução com `chmod +x script.sh` e execute com `./script.sh`. Se o arquivo foi criado no Windows, converta as quebras de linha CRLF para LF (`dos2unix script.sh`), senão aparece o erro `bad interpreter`.

### O que é o código de saída de um comando?

É o número que o programa devolve ao terminar, lido em `$?` no Bash e em `$LASTEXITCODE` no PowerShell. Zero significa sucesso e qualquer outro número significa erro. Pipelines de CI/CD e o `set -e` dependem desses códigos.

### Quais são os principais frameworks PHP e Ruby?

- **PHP:** Laravel (o mais popular, completo e produtivo), Symfony (componentes robustos usados por muitos outros projetos), CodeIgniter e Slim (leves). WordPress é o CMS mais usado do mundo e, com o plugin WooCommerce, vira loja virtual; Magento e Adobe Commerce atendem e-commerces maiores.
- **Ruby:** Ruby on Rails (completo, com convenção sobre configuração), Sinatra (micro framework) e Hanami.
