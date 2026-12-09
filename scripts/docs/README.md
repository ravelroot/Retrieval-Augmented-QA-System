# Gerador dos PDFs da documentação

Gera os PDFs do Nexo com a identidade visual da interface:

- `Manual-Nexo.pdf` (manual técnico)
- `Banco-de-Dados-Nexo.pdf` (arquitetura do banco de dados)
- `Guia-de-Programacao.pdf` (guia técnico da base pronta Programação)

O Manual e o PDF do banco são gravados em duas cópias iguais, na raiz do projeto e em `docs/`. O Guia de Programação vai para `exemplos/guia-de-programacao/`, de onde o Nexo cria a base pronta.

## Como rodar

Na raiz do projeto:

```bash
python3 scripts/docs/gerar_pdfs.py
```

Leva poucos segundos. Precisa de:

1. Python 3 com `playwright` (Chromium já instalado), `pypdf` e `Pillow`. Para usar o Chrome do sistema no lugar do Chromium do Playwright, aponte `NEXO_CHROME` para o executável.
2. O `mermaid.min.js`, que vem com o mermaid-cli (`npm i -g @mermaid-js/mermaid-cli`). O script procura sozinho; se não achar, aponte `NEXO_MERMAID_JS` para o arquivo.

## Como funciona

| Arquivo | Papel |
|---|---|
| `gerar_pdfs.py` | Ponto de entrada: monta os documentos, gera os PDFs e grava os metadados |
| `manual.py` | Texto do manual, capítulo por capítulo |
| `banco.py` | Texto do PDF do banco, o diagrama de relacionamentos (que o manual também usa) e o diagrama completo da arquitetura de dados, numa página A3 deitada |
| `guia.py` e `guia/*.md` | Texto do Guia de Programação, um arquivo Markdown simples por capítulo (`#` capítulo, `##` seção, `###` subtítulo, listas, tabelas, blocos de código e ```` ```mermaid Legenda ```` para diagramas); sem sumário impresso, para não atrapalhar a busca |
| `base.py` | Versão, data, marcação (títulos, tabelas, passos, cartões, código, avisos, telas e diagramas) e geração com o Chromium |
| `estilo.css` | Identidade visual: cores, tipografia, capa, sumário, cabeçalho e rodapé |
| `fontes/` | Bricolage Grotesque, Instrument Sans e IBM Plex Mono, embutidas no PDF |

- A versão e a data ficam em `base.py` (`VERSAO` e `DATA`) e aparecem na capa, no cabeçalho, nos textos e nos metadados.
- O Sumário é feito em duas passagens: a primeira descobre a página de cada título, a segunda escreve os números.
- Os diagramas são desenhados com Mermaid dentro da própria página, com as mesmas fontes, e saem em vetor. O que fica dentro de `<div class="largo">` vai para uma página A3 deitada (`@page largo` em `estilo.css`).
- As capturas vêm de `docs/images/tela-*.png`, convertidas para JPEG. A logo da capa vem de `docs/images/logo.svg`.
- O número de testes do capítulo 10 do manual é contado em `tests/` a cada geração.
- Para mudar o texto, edite `manual.py`, `banco.py` ou os capítulos em `guia/`. Use `` `código` ``, `**negrito**` e `[[novo]]` (selo Novo) dentro dos textos.
