# Linguagem Python
> A linguagem mais popular para automação, análise de dados, inteligência artificial e back-ends, conhecida pela legibilidade.

## Origem e características do Python

O Python foi criado por Guido van Rossum e lançado em 1991. É uma linguagem de alto nível, interpretada (na implementação padrão, o CPython, o código é compilado para bytecode e executado por uma máquina virtual), com tipagem dinâmica e forte, gerenciamento automático de memória (contagem de referências mais coletor de ciclos) e sintaxe baseada em indentação. A filosofia da linguagem está no "Zen of Python" (`import this`): legibilidade conta, explícito é melhor que implícito, simples é melhor que complexo.

Python é usado em ciência de dados e IA (NumPy, pandas, scikit-learn, PyTorch, TensorFlow), back-ends web (Django, FastAPI, Flask), automação e scripts, DevOps (Ansible é escrito em Python), testes, web scraping, computação científica e ensino. O Python 2 chegou ao fim da vida em janeiro de 2020; todo código novo usa Python 3.

### Versões do Python

Uma nova versão do Python sai a cada ano, em outubro, e cada versão recebe cinco anos de suporte (dois de correções e três só de segurança). Marcos recentes: 3.10 (casamento de padrões `match`), 3.11 (ganho grande de velocidade e mensagens de erro melhores), 3.12 (f-strings mais flexíveis, sintaxe de genéricos `def f[T](x: T)`), 3.13 (novo REPL interativo, build experimental sem GIL e compilador JIT experimental) e 3.14 (build sem GIL oficialmente suportado, template strings `t"..."` e avaliação adiada de anotações).

### Implementações do Python

- **CPython:** a implementação de referência, escrita em C.
- **PyPy:** implementação com JIT, muito mais rápida em código Python puro de longa execução.
- **MicroPython e CircuitPython:** para microcontroladores.
- **Jython (JVM) e IronPython (.NET):** integrações com outras plataformas, hoje pouco usadas.

## Sintaxe e tipos do Python

```python
from dataclasses import dataclass, field
from datetime import date


@dataclass
class Aluno:
    nome: str
    nascimento: date
    notas: list[float] = field(default_factory=list)

    @property
    def media(self) -> float:
        return sum(self.notas) / len(self.notas) if self.notas else 0.0

    def situacao(self, minimo: float = 7.0) -> str:
        return "aprovado" if self.media >= minimo else "recuperação"


alunos = [
    Aluno("Ana", date(2008, 3, 14), [8.5, 9.0, 7.5]),
    Aluno("Bruno", date(2007, 11, 2), [6.0, 5.5, 7.0]),
]

for aluno in sorted(alunos, key=lambda a: a.media, reverse=True):
    print(f"{aluno.nome}: média {aluno.media:.1f} ({aluno.situacao()})")
```

### Tipos embutidos do Python

| Tipo | Exemplo | Mutável | Observação |
|---|---|---|---|
| `int` | `42` | Não | Precisão arbitrária, sem estouro |
| `float` | `3.14` | Não | IEEE 754 de 64 bits |
| `complex` | `2+3j` | Não | Números complexos |
| `bool` | `True` | Não | Subclasse de `int` |
| `str` | `"texto"` | Não | Unicode |
| `bytes` / `bytearray` | `b"abc"` | Não / Sim | Dados binários |
| `list` | `[1, 2, 3]` | Sim | Sequência dinâmica |
| `tuple` | `(1, 2)` | Não | Sequência imutável |
| `dict` | `{"a": 1}` | Sim | Mantém a ordem de inserção desde o 3.7 |
| `set` / `frozenset` | `{1, 2}` | Sim / Não | Conjuntos sem repetição |
| `None` | `None` | — | Ausência de valor |

Valores considerados falsos em Python: `False`, `None`, `0`, `0.0`, `""`, `[]`, `{}`, `()`, `set()`. Todo o resto é verdadeiro. Compare com `None` usando `is None`, não `== None`.

### Comprehensions, geradores e iteradores

List comprehensions criam listas de forma concisa: `[x * x for x in range(10) if x % 2 == 0]`. Também existem comprehensions de dicionário (`{k: v for k, v in pares}`) e de conjunto. Expressões geradoras (`(x * x for x in dados)`) produzem valores sob demanda, sem montar a lista inteira na memória. Funções com `yield` são geradores. Qualquer objeto com `__iter__` e `__next__` é um iterador. O módulo `itertools` oferece `chain`, `groupby`, `islice`, `product`, `permutations` e `combinations`.

### Funções em Python

Funções aceitam parâmetros posicionais, nomeados, valores padrão, `*args` (posicionais extras em tupla) e `**kwargs` (nomeados extras em dicionário). Parâmetros antes de `/` são somente posicionais e depois de `*` são somente nomeados. Cuidado clássico: não use objetos mutáveis como valor padrão (`def f(itens=[])`), porque o mesmo objeto é reutilizado entre chamadas; use `None` e crie a lista dentro da função.

Decoradores são funções que recebem uma função e devolvem outra, usados para logging, cache (`functools.lru_cache`, `functools.cache`), autenticação e registro de rotas (`@app.get("/")` no FastAPI).

### Orientação a objetos em Python

Classes são definidas com `class`. O primeiro parâmetro dos métodos de instância é `self`. `__init__` inicializa o objeto. Python tem herança múltipla, resolvida pela ordem de resolução de métodos (MRO, algoritmo C3), e `super()` chama a próxima classe da MRO. Não há modificadores de acesso: por convenção, `_nome` indica uso interno e `__nome` ativa o name mangling. Métodos especiais (dunder methods) integram objetos à linguagem: `__repr__`, `__str__`, `__eq__`, `__hash__`, `__len__`, `__getitem__`, `__iter__`, `__enter__` e `__exit__` (gerenciadores de contexto), `__call__`. `@property` cria atributos calculados, `@classmethod` recebe a classe (`cls`) e `@staticmethod` não recebe nem instância nem classe.

Classes abstratas usam o módulo `abc` (`ABC` e `@abstractmethod`). Protocolos (`typing.Protocol`) definem interfaces estruturais verificadas por ferramentas de tipagem. `dataclasses` gera `__init__`, `__repr__` e `__eq__` automaticamente; `@dataclass(frozen=True, slots=True)` cria objetos imutáveis e mais econômicos.

### Tratamento de exceções em Python

```python
import json
from pathlib import Path


class ConfiguracaoInvalida(Exception):
    pass


def carregar(caminho: Path) -> dict:
    try:
        dados = json.loads(caminho.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}
    except json.JSONDecodeError as e:
        raise ConfiguracaoInvalida(f"JSON inválido em {caminho}: linha {e.lineno}") from e
    else:
        return dados
    finally:
        print("leitura terminada")
```

O bloco `else` roda quando não houve exceção e `finally` roda sempre. `raise ... from e` encadeia a causa original. A instrução `with` garante a liberação de recursos (`with open(arquivo) as f:`). Desde o Python 3.11 existem grupos de exceções (`ExceptionGroup` e `except*`) para erros de várias tarefas concorrentes.

### Type hints e verificação estática

Anotações de tipo (PEP 484) não mudam a execução, mas permitem verificação com mypy, Pyright (base do Pylance no VS Code) e ferramentas mais novas. Exemplos: `def total(itens: list[float]) -> float`, `nome: str | None = None`, `from typing import TypedDict, Literal, Protocol, Callable, Any`. O Pydantic usa as anotações em tempo de execução para validar dados, o que é a base do FastAPI.

### Programação assíncrona com asyncio

```python
import asyncio

import httpx


async def status(cliente: httpx.AsyncClient, url: str) -> tuple[str, int]:
    resposta = await cliente.get(url, timeout=10)
    return url, resposta.status_code


async def main() -> None:
    urls = ["https://example.com", "https://www.python.org"]
    async with httpx.AsyncClient() as cliente:
        resultados = await asyncio.gather(*(status(cliente, u) for u in urls))
    for url, codigo in resultados:
        print(url, codigo)


asyncio.run(main())
```

`asyncio` executa corrotinas em um event loop de uma única thread. `asyncio.gather` executa várias corrotinas concorrentemente, `asyncio.TaskGroup` (3.11+) faz o mesmo com cancelamento estruturado, e `asyncio.to_thread` executa código bloqueante sem travar o loop. Nunca chame funções bloqueantes (como `time.sleep` ou `requests.get`) dentro de uma corrotina; use as versões assíncronas (`asyncio.sleep`, `httpx`, `aiohttp`).

### Threads, processos e o GIL

Para tarefas de I/O, `threading` e `concurrent.futures.ThreadPoolExecutor` funcionam bem. Para tarefas de CPU, use `multiprocessing` ou `ProcessPoolExecutor`, porque o GIL impede que threads executem bytecode Python em paralelo no build padrão. O build free-threaded (sem GIL), oficialmente suportado a partir do 3.14, remove essa limitação, mas exige que as extensões nativas sejam compatíveis.

## Ambientes, pacotes e ferramentas do Python

### Ambientes virtuais

Um ambiente virtual isola as dependências de cada projeto. Crie com `python -m venv .venv`, ative com `source .venv/bin/activate` (Linux e macOS) ou `.venv\Scripts\Activate.ps1` (PowerShell) e instale pacotes com `pip install pacote`. Sem ambiente virtual, projetos diferentes disputam versões das mesmas bibliotecas.

### Gerenciadores de pacotes e projetos

- **pip:** instalador padrão, lê `requirements.txt`.
- **pyproject.toml:** arquivo padrão (PEP 518 e PEP 621) com metadados, dependências e configuração de ferramentas.
- **uv:** gerenciador escrito em Rust pela Astral, muito rápido, que substitui pip, venv, pip-tools e pyenv (`uv init`, `uv add`, `uv run`, `uv sync`, `uv lock`).
- **Poetry e PDM:** gerenciam dependências com arquivo de trava (lock file) e publicação.
- **conda / mamba:** comuns em ciência de dados, gerenciam também bibliotecas nativas.
- **pipx:** instala ferramentas de linha de comando em ambientes isolados.
- **PyPI:** o repositório público de pacotes Python.

### Qualidade de código em Python

- **Ruff:** linter e formatador muito rápido (substitui Flake8, isort e, com `ruff format`, o Black).
- **Black:** formatador opinativo.
- **mypy e Pyright:** verificação de tipos.
- **pytest:** framework de testes (detalhado no capítulo de testes).
- **pre-commit:** executa verificações antes de cada commit.
- **PEP 8:** guia de estilo oficial: indentação de 4 espaços, `snake_case` para funções e variáveis, `PascalCase` para classes, `MAIUSCULAS` para constantes.

## Bibliotecas e frameworks principais

| Área | Bibliotecas |
|---|---|
| Web e APIs | Django, FastAPI, Flask, Starlette, Litestar |
| Validação | Pydantic, marshmallow, attrs |
| Banco de dados | SQLAlchemy, Django ORM, psycopg, asyncpg, Alembic (migrações) |
| HTTP | requests, httpx, aiohttp |
| Dados | NumPy, pandas, Polars, PyArrow, DuckDB |
| Visualização | Matplotlib, Seaborn, Plotly |
| Machine learning | scikit-learn, XGBoost, LightGBM |
| Deep learning | PyTorch, TensorFlow, Keras, JAX |
| IA generativa | SDKs dos provedores de modelos (como OpenAI e Google), LangChain, LlamaIndex, Hugging Face Transformers |
| Tarefas assíncronas | Celery, RQ, Dramatiq, arq |
| CLI | argparse, Click, Typer |
| Scraping | BeautifulSoup, Scrapy, Playwright |
| Notebooks | Jupyter, JupyterLab |

## Perguntas frequentes sobre Python

### Python é lento?

Python puro é mais lento que linguagens compiladas em laços intensivos de CPU, porque é interpretado e dinâmico. Na prática, o trabalho pesado costuma acontecer em bibliotecas escritas em C, C++ ou Rust (NumPy, pandas, PyTorch, Polars), e para I/O o desempenho é limitado pela rede ou pelo disco. Quando for preciso acelerar: use estruturas e algoritmos melhores, vetorize com NumPy, use PyPy, Cython ou extensões em Rust (PyO3), ou paralelize com processos.

### Qual a diferença entre lista e tupla?

A lista é mutável (pode alterar, acrescentar e remover itens) e a tupla é imutável. Tuplas podem ser chaves de dicionário e representam registros fixos, como coordenadas. Listas representam coleções que mudam.

### O que é o if __name__ == "__main__"?

Quando um arquivo Python é executado diretamente, a variável `__name__` vale `"__main__"`; quando é importado como módulo, vale o nome do módulo. O bloco `if __name__ == "__main__":` contém o código que só deve rodar na execução direta, não na importação.

### Como gerenciar dependências corretamente em Python?

Use um ambiente virtual por projeto, declare dependências no `pyproject.toml` (ou `requirements.txt`) e trave versões exatas com um lock file (`uv lock`, `poetry.lock` ou `pip-compile`). Isso garante que todos os ambientes instalem as mesmas versões.

### Para que serve o self?

`self` é a referência ao próprio objeto dentro dos métodos de instância. Python passa o objeto automaticamente como primeiro argumento: `aluno.media()` equivale a `Aluno.media(aluno)`. O nome `self` é convenção, não palavra reservada.

### Qual a diferença entre Django, Flask e FastAPI?

Django é um framework completo com ORM, painel administrativo, autenticação e templates, ideal para aplicações grandes com banco relacional. Flask é minimalista e flexível: você escolhe as peças. FastAPI é focado em APIs, usa type hints e Pydantic para validação, gera documentação OpenAPI automaticamente e é assíncrono, com ótimo desempenho.

### Como funciona a concorrência em Python?

O Python tem três modelos de concorrência. Threads (`threading` e `ThreadPoolExecutor`) servem para tarefas de I/O, como chamadas de rede e leitura de arquivos. Processos (`multiprocessing` e `ProcessPoolExecutor`) servem para tarefas de CPU, porque o GIL impede que threads executem bytecode Python em paralelo no build padrão. A programação assíncrona com `asyncio` (`async`/`await`) usa um laço de eventos em uma única thread para alternar entre muitas tarefas de I/O. O build free-threaded, sem GIL, é suportado oficialmente a partir do Python 3.14.

### Quais são os principais frameworks Python?

- **Web e APIs:** Django (completo, com ORM, autenticação e painel administrativo), FastAPI (APIs modernas com validação e documentação automáticas) e Flask (micro framework simples).
- **Dados:** pandas e Polars (tabelas e transformação de dados), NumPy (cálculo numérico) e Apache Spark com PySpark (grandes volumes).
- **Machine learning e IA:** scikit-learn (machine learning clássico), PyTorch e TensorFlow com Keras (deep learning), Hugging Face Transformers (modelos de linguagem e visão), LangChain e LlamaIndex (aplicações com LLM e RAG).
- **Aplicações de dados e demonstrações:** Streamlit e Gradio criam interfaces web em poucas linhas.
- **Tarefas em segundo plano:** Celery e RQ.
- **Testes:** pytest.
- **Automação e raspagem de dados:** Requests e HTTPX, Beautiful Soup, Scrapy e Playwright.
- **Desktop:** PySide e PyQt (Qt) e Tkinter (incluído no Python).
- **Linha de comando:** Typer e Click.
