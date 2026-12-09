from nexo.config import Settings
from nexo.rag import dialogue, language
from nexo.rag.engine import RagEngine, _running
from nexo.rag.hash_embedding import HashEmbedding

PARTES = [
    (1, "Quais são os principais frameworks Java?\nOs principais frameworks e bibliotecas do ecossistema Java, organizados por finalidade, são:\n"
        "Spring Boot: o framework mais usado no back-end Java.\nQuarkus: framework feito para containers e Kubernetes.\n"
        "Micronaut: injeção de dependência em tempo de compilação."),
    (2, "Quais são os principais frameworks do C#?\nASP.NET Core: framework web do .NET para APIs.\n"
        "Blazor: interfaces web em C#.\nEntity Framework Core: ORM oficial do .NET."),
    (3, "Quais são os principais frameworks Python?\nDjango: framework completo para web com painel administrativo.\n"
        "FastAPI: APIs modernas com validação automática.\nFlask: micro framework simples para Python."),
    (4, "Qual a diferença entre linguagem de programação e framework?\nA linguagem é o idioma do código, como Java, "
        "Python ou C#. O framework é código pronto escrito em uma linguagem, como o Spring Boot no Java."),
    (5, "Comunidades\nO ecossistema Java é amplo, muitas empresas usam Java no back-end e a comunidade Java é grande. "
        "O ecossistema Python também é amplo, muitas empresas usam Python com dados e a comunidade Python é grande."),
]


def motor(tmp_path) -> RagEngine:
    s = Settings(data_dir=tmp_path, embed_provider="hash", llm_provider="extrativo", reranker="none", min_similarity=0.1)
    e = RagEngine(s)
    e.ingest_parts("guia", "Guia", "guia.txt", PARTES)
    return e


def test_lista_vem_completa_e_sem_assunto_de_outra_linguagem(tmp_path):
    e = motor(tmp_path)
    texto = e.ask("qual são os frameworks pra linguagem java?", [], None).text
    assert "Spring Boot" in texto and "Quarkus" in texto and "Micronaut" in texto
    assert "ASP.NET" not in texto and "Django" not in texto
    assert "\n- " in texto


def test_continuacao_troca_so_a_linguagem(tmp_path):
    e = motor(tmp_path)
    historico = [("user", "quais são os frameworks do java?"), ("assistant", "Spring Boot, Quarkus e Micronaut.")]
    texto = e.ask("e no python?", historico, None).text
    assert "Django" in texto and "Spring" not in texto


def test_sinais_da_pergunta():
    assert language.interpret("qual a melhor linguagem pra e-commerce, me indica?").recommend
    assert language.interpret("quais são os frameworks do java").lists
    assert language.interpret("o que é kubernetes").define
    assert language.interpret("pra que serve o docker").purpose
    assert not language.interpret("qual a melhor linguagem pra e-commerce?").compare
    assert language.interpret("qual é melhor, java ou python?").compare


def test_tokens_tecnicos_e_plurais_em_ingles():
    assert "csharp" in language.raw_tokens("frameworks do C#") and "cpp" in language.raw_tokens("C++")
    assert language.stem("frameworks") == language.stem("framework")
    assert language.stem("containers") == language.stem("container")
    assert language.stem("imagens") != "imagen"


def test_frase_com_iniciais_nao_e_cortada():
    frases = language.sentences("O livro de Robert C. Martin define SOLID. Ele tem cinco princípios.")
    assert frases == ["O livro de Robert C. Martin define SOLID.", "Ele tem cinco princípios."]


def test_carry_so_troca_entidade_conhecida():
    conhecida = {"java", "python", "go"}.__contains__
    assert dialogue.carry("e no python?", "quais os frameworks pra linguagem java?", conhecida) == \
        "quais os frameworks no python"
    assert dialogue.carry("e quanto custa?", "qual o plano premium?", conhecida) is None
    assert dialogue.carry("e no sábado?", "qual o horário de atendimento?", conhecida) is None


def test_cabecalho_e_rodape_repetidos_saem_do_texto():
    assuntos = ["redes", "bancos", "nuvem", "testes", "docker", "linux", "git", "python", "java"]
    paginas = [f"Guia Versão 3.4.0\nConteúdo sobre {a} com texto útil.\nPágina {i} de 9" for i, a in enumerate(assuntos, 1)]
    repetidas = _running(paginas)
    assert "guia versão #.#.#" in repetidas and "página # de #" in repetidas
    assert not any("conteúdo" in r for r in repetidas)


def test_reindexar_reaproveita_vetores_dos_trechos_iguais(tmp_path, monkeypatch):
    e = motor(tmp_path)
    contados: list[int] = []
    original = HashEmbedding.get_text_embedding_batch

    def conta(self, texts, **kw):
        contados.append(len(texts))
        return original(self, texts, **kw)

    monkeypatch.setattr(HashEmbedding, "get_text_embedding_batch", conta)
    e.ingest_parts("guia", "Guia", "guia.txt", PARTES)
    assert sum(contados) == 0
    alterado = [*PARTES[:3], (4, PARTES[3][1] + " Texto novo sobre bibliotecas.")]
    e.ingest_parts("guia", "Guia", "guia.txt", alterado)
    assert 0 < sum(contados) < len(e.chunks("guia"))
    assert e.ask("quais os frameworks do c#?", [], None).answered
