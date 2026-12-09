import os
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from base import AQUI, RAIZ, VERSAO, gerar_pdf, gravar, localizar_mermaid
import banco
import guia
import manual


def main():
    inicio = time.time()
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        sys.exit("Falta o Playwright: pip install playwright (o Chromium precisa estar instalado).")
    mermaid_js = localizar_mermaid()
    if not mermaid_js:
        sys.exit("Não encontrei o mermaid.min.js. Instale o mermaid-cli (npm i -g @mermaid-js/mermaid-cli) "
                 "ou aponte NEXO_MERMAID_JS para o arquivo.")
    css = (AQUI / "estilo.css").read_text(encoding="utf-8")
    guia_pdf = RAIZ / "exemplos" / "guia-de-programacao" / "Guia-de-Programacao.pdf"
    trabalhos = [
        (manual, [RAIZ / "Manual-Nexo.pdf", RAIZ / "docs" / "Manual-Nexo.pdf"], "Nexo · Manual técnico",
         "Instalação, assistente de configuração, uso de cada tela, agentes, bases de conhecimento, WhatsApp, widget para "
         "sites, API compatível com OpenAI, integrações, "
         f"arquitetura, banco de dados, API e manutenção do Nexo {VERSAO}, a plataforma de agentes que responde "
         "com base em documentos citando a página.",
         "Nexo, RAG, agentes, bases de conhecimento, WhatsApp, widget, OpenAI, FastAPI, React, manual"),
        (banco, [RAIZ / "Banco-de-Dados-Nexo.pdf", RAIZ / "docs" / "Banco-de-Dados-Nexo.pdf"],
         "Nexo · Arquitetura do banco de dados",
         "Tabelas, relacionamentos, índices, banco vetorial, contas, bases de conhecimento, agentes, WhatsApp, widgets, "
         f"migração automática e consultas do Nexo {VERSAO}.",
         "Nexo, banco de dados, SQLAlchemy, ChromaDB, Qdrant, diagrama de relacionamentos"),
        (guia, [guia_pdf], "Guia de Programação",
         "Linguagens de programação, frameworks, orientação a objetos, UML, bancos de dados relacionais e NoSQL, APIs "
         "REST, nuvem, AWS, Docker, Kubernetes, Terraform, CI/CD, testes, segurança, IA e escolha de stack por tipo de "
         "projeto, para a base pronta Programação do Nexo.",
         "programação, Java, C, C++, C#, Python, JavaScript, TypeScript, Go, Rust, Swift, Bash, React, Node.js, "
         "Spring Boot, POO, SOLID, UML, SQL, NoSQL, REST, AWS, Docker, Kubernetes, Terraform, pytest, Insomnia, "
         "e-commerce, stack"),
    ]
    with tempfile.TemporaryDirectory(prefix="nexo-pdf-") as temp, sync_playwright() as p:
        chrome = os.environ.get("NEXO_CHROME")
        navegador = p.chromium.launch(executable_path=chrome) if chrome else p.chromium.launch()
        for modulo, destinos, titulo, assunto, chaves in trabalhos:
            doc = modulo.montar(temp)
            pdf, _ = gerar_pdf(navegador, doc, css, mermaid_js, temp)
            for destino in destinos:
                destino.parent.mkdir(parents=True, exist_ok=True)
            paginas, tamanho = gravar(pdf, destinos, titulo, assunto, chaves)
            onde = ", ".join(str(d.relative_to(RAIZ)) for d in destinos)
            print(f"{destinos[0].name}: {paginas} páginas, {tamanho / 1024 / 1024:.1f} MB  ({onde})")
        navegador.close()
    print(f"Pronto em {time.time() - inicio:.0f} s.")


if __name__ == "__main__":
    main()
