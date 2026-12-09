import re
from pathlib import Path

from base import Documento

FONTES = Path(__file__).resolve().parent / "guia"
TITULO = "Guia de Programação"
SUBTITULO = ("Linguagens, frameworks, orientação a objetos, UML, bancos de dados, APIs, nuvem, AWS, Docker, "
             "Kubernetes, Terraform, testes, segurança e como escolher a stack de cada tipo de projeto, escrito "
             "para consulta direta e para a base de conhecimento do Nexo.")
CELULA = re.compile(r"(?<!\\)\|")
LINGUAGENS = {"python": "Python", "javascript": "JavaScript", "typescript": "TypeScript", "tsx": "React (TSX)",
              "java": "Java", "kotlin": "Kotlin", "csharp": "C#", "cpp": "C++", "c": "C", "go": "Go", "rust": "Rust",
              "swift": "Swift", "bash": "Bash", "powershell": "PowerShell", "sql": "SQL", "yaml": "YAML",
              "json": "JSON", "hcl": "Terraform (HCL)", "dockerfile": "Dockerfile", "vue": "Vue", "text": "Texto",
              "http": "HTTP", "graphql": "GraphQL", "protobuf": "Protocol Buffers", "ini": "INI", "toml": "TOML",
              "xml": "XML", "javascript-esm": "JavaScript", "cypher": "Cypher", "php": "PHP", "ruby": "Ruby",
              "dart": "Dart", "gherkin": "Gherkin", "mongodb": "MongoDB Shell", "redis": "Redis CLI"}


def _celulas(linha):
    partes = CELULA.split(linha.strip().strip("|"))
    return [p.strip().replace("\\|", "|") for p in partes]


def _tabela(d, linhas):
    cab = _celulas(linhas[0])
    corpo = [_celulas(x) for x in linhas[2:]]
    d.tabela(cab, corpo)


def _bloco(d, linhas):
    i = 0
    paragrafo = []

    def fechar():
        if paragrafo:
            d.p(" ".join(paragrafo))
            paragrafo.clear()

    while i < len(linhas):
        linha = linhas[i]
        limpa = linha.strip()
        if limpa.startswith("```"):
            fechar()
            linguagem, _, extra = limpa[3:].strip().partition(" ")
            i += 1
            codigo = []
            while i < len(linhas) and not linhas[i].strip().startswith("```"):
                codigo.append(linhas[i])
                i += 1
            if linguagem == "mermaid":
                d.diagrama("\n".join(codigo), extra.strip())
            else:
                d.codigo("\n".join(codigo), extra.strip() or LINGUAGENS.get(linguagem, linguagem) or None)
        elif not limpa:
            fechar()
        elif limpa.startswith("### "):
            fechar()
            d.sub(limpa[4:])
        elif limpa.startswith("## "):
            fechar()
            d.secao(limpa[3:])
        elif limpa.startswith("# "):
            fechar()
            abertura = None
            if i + 1 < len(linhas) and linhas[i + 1].startswith("> "):
                abertura = linhas[i + 1][2:].strip()
                i += 1
            d.capitulo(limpa[2:], abertura)
        elif limpa.startswith("!!"):
            fechar()
            alerta = limpa.startswith("!!!")
            texto = limpa.lstrip("!").strip()
            titulo, _, resto = texto.partition(": ")
            d.nota(f"{titulo}:", resto, alerta=alerta)
        elif limpa.startswith("|"):
            fechar()
            bloco = []
            while i < len(linhas) and linhas[i].strip().startswith("|"):
                bloco.append(linhas[i])
                i += 1
            _tabela(d, bloco)
            continue
        elif limpa.startswith("- "):
            fechar()
            itens = []
            while i < len(linhas) and linhas[i].strip().startswith("- "):
                itens.append(linhas[i].strip()[2:])
                i += 1
            d.lista(itens)
            continue
        elif re.match(r"\d+\. ", limpa):
            fechar()
            itens = []
            while i < len(linhas) and re.match(r"\d+\. ", linhas[i].strip()):
                itens.append(re.sub(r"^\d+\. ", "", linhas[i].strip()))
                i += 1
            d.passos(itens)
            continue
        else:
            paragrafo.append(limpa)
        i += 1
    fechar()


def montar(temp):
    d = Documento(TITULO, temp)
    d.capa(TITULO, SUBTITULO)
    for arquivo in sorted(FONTES.glob("*.md")):
        _bloco(d, arquivo.read_text(encoding="utf-8").splitlines())
    return d
