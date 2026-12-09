# Testes de software e qualidade de código
> Tipos de teste, pirâmide de testes, TDD e BDD, dublês de teste, pytest em detalhes, JUnit, Jest e Vitest, testes de ponta a ponta com Playwright e Cypress, testes de carga, testes de contrato e ferramentas de qualidade.

## Por que testar

Testes automatizados verificam que o software faz o que deveria, protegem contra regressões (algo que funcionava e quebrou), permitem refatorar com segurança, documentam o comportamento esperado e dão confiança para implantar com frequência. Um teste automatizado típico segue o padrão AAA: Arrange (preparar os dados e o cenário), Act (executar a ação testada) e Assert (verificar o resultado). O padrão Given-When-Then do BDD expressa a mesma ideia.

## Tipos de teste

| Tipo | O que verifica | Velocidade | Exemplos de ferramentas |
|---|---|---|---|
| Unitário | Uma unidade isolada (função, classe), sem I/O real | Milissegundos | pytest, JUnit, xUnit, Jest, Vitest, Go testing |
| Integração | A interação entre componentes reais (código e banco, filas, APIs) | Segundos | pytest com Testcontainers, Spring Boot Test, WebApplicationFactory |
| Contrato | Que consumidor e provedor de uma API concordam no formato | Segundos | Pact, Spring Cloud Contract, Schemathesis |
| Ponta a ponta (E2E) | Fluxos completos pela interface ou API, com o sistema montado | Minutos | Playwright, Cypress, Selenium |
| Componente (front-end) | Um componente de interface renderizado isoladamente | Rápido | Testing Library, Vitest, Storybook |
| Regressão visual | Mudanças inesperadas na aparência | Médio | Playwright screenshots, Chromatic, Percy |
| Smoke | O essencial funciona após a implantação | Rápido | Scripts e testes E2E selecionados |
| Aceitação | O sistema atende aos critérios de negócio | Variável | Cucumber, SpecFlow/Reqnroll, Behave |
| Carga e desempenho | Comportamento sob volume esperado e pico | Minutos | k6, JMeter, Gatling, Locust, Artillery |
| Estresse e resistência (soak) | Limites e estabilidade por longos períodos | Horas | k6, JMeter |
| Segurança | Vulnerabilidades | Variável | OWASP ZAP, Burp Suite, Semgrep, CodeQL |
| Mutação | A qualidade dos próprios testes (alteram o código e veem se os testes falham) | Lento | Stryker, PIT, mutmut |
| Baseado em propriedades | Propriedades que valem para muitas entradas geradas automaticamente | Médio | Hypothesis, fast-check, jqwik, QuickCheck |
| Fuzzing | Robustez contra entradas aleatórias e malformadas | Variável | Go fuzz, libFuzzer, AFL++, Atheris |
| Exploratório e manual | Descoberta de problemas não previstos | Manual | Sessões guiadas por charters |

Testes funcionais verificam o que o sistema faz; testes não funcionais verificam como ele faz (desempenho, segurança, usabilidade, acessibilidade). Testes de caixa-branca conhecem a implementação; testes de caixa-preta só usam as entradas e saídas.

## Pirâmide de testes e estratégias

A pirâmide de testes, popularizada por Mike Cohn, recomenda muitos testes unitários na base (rápidos, baratos e estáveis), uma quantidade média de testes de integração e poucos testes de ponta a ponta no topo (lentos, caros e mais frágeis). O antipadrão inverso é o "cone de sorvete", com muitos testes manuais e E2E e poucos unitários. Variações: o "troféu de testes" (Kent C. Dodds), comum no front-end, dá mais peso aos testes de integração; o "favo de mel" (honeycomb), comum em microsserviços, privilegia testes de integração de cada serviço com suas dependências reais.

### Características de bons testes (FIRST)

- **Fast:** rápidos, para rodar a todo momento.
- **Independent:** independentes entre si e da ordem de execução.
- **Repeatable:** dão o mesmo resultado em qualquer ambiente (sem depender de horário, rede ou dados externos).
- **Self-validating:** passam ou falham sozinhos, sem inspeção manual.
- **Timely:** escritos junto com o código (ou antes, no TDD).

Outras boas práticas: um comportamento por teste, nomes que descrevem o comportamento esperado (`test_desconto_nao_passa_de_50_por_cento`), testar o comportamento público e não detalhes de implementação, evitar lógica (condicionais e laços) dentro dos testes, e tratar testes instáveis (flaky) como bugs a corrigir, não a ignorar.

## TDD e BDD

### Desenvolvimento guiado por testes (TDD)

TDD (Test-Driven Development), popularizado por Kent Beck, segue o ciclo vermelho-verde-refatorar:

1. **Vermelho:** escreva um teste pequeno para o próximo comportamento desejado e veja-o falhar.
2. **Verde:** escreva o código mínimo para o teste passar.
3. **Refatorar:** melhore o código (e os testes) mantendo todos os testes passando.

O TDD leva a código testável, com baixo acoplamento e cobertura natural, e funciona como especificação executável.

### Desenvolvimento guiado por comportamento (BDD)

BDD (Behavior-Driven Development) expressa requisitos como exemplos de comportamento em linguagem compreensível para o negócio, normalmente em Gherkin, e os automatiza com ferramentas como Cucumber (Java, JavaScript), Reqnroll (sucessor do SpecFlow no .NET), Behave e pytest-bdd (Python).

```gherkin
Funcionalidade: Cupom de desconto

  Cenário: Cupom válido aplicado a um pedido acima do mínimo
    Dado um carrinho com total de R$ 200,00
    E o cupom "BEMVINDO10" de 10% com mínimo de R$ 100,00
    Quando o cliente aplica o cupom
    Então o total do pedido deve ser R$ 180,00
```

## Dublês de teste (test doubles)

Dublês substituem dependências reais (banco, API externa, relógio, e-mail) durante os testes. A terminologia de Gerard Meszaros, popularizada por Martin Fowler:

| Dublê | O que é |
|---|---|
| Dummy | Objeto passado só para preencher parâmetros, nunca usado |
| Stub | Retorna respostas pré-definidas às chamadas |
| Spy | Stub que também registra como foi chamado, para verificação posterior |
| Mock | Objeto com expectativas sobre as chamadas que deve receber; o teste falha se não forem cumpridas |
| Fake | Implementação funcional simplificada (repositório em memória, banco SQLite em vez de PostgreSQL) |

Use dublês nas fronteiras do sistema (rede, serviços externos, tempo), não para cada classe interna; excesso de mocks deixa os testes frágeis e acoplados à implementação. Para dependências de infraestrutura (bancos, filas, caches), Testcontainers sobe contêineres reais descartáveis durante os testes, oferecendo integração realista e reproduzível.

## Cobertura de código

A cobertura mede a porcentagem do código executada pelos testes: de linhas (statements), de ramos (branches, cada caminho de um `if`), de funções e de condições. Cobertura alta não garante testes bons (um teste sem asserções também cobre código), mas cobertura baixa indica áreas sem proteção. Use a cobertura para encontrar lacunas, defina um mínimo razoável no CI e combine com revisão de testes e testes de mutação. Ferramentas: coverage.py e pytest-cov (Python), JaCoCo (Java), Coverlet (.NET), Istanbul/c8 e a cobertura do Vitest e do Jest (JavaScript), `go test -cover` (Go).

## Pytest

### O que é o pytest

Pytest é o framework de testes mais usado em Python. Ele descobre os testes automaticamente, usa o `assert` nativo do Python com mensagens detalhadas de falha (reescrita de asserções), tem um sistema poderoso de fixtures, parametrização, marcadores e centenas de plugins. Também executa testes escritos com o módulo `unittest` da biblioteca padrão.

### Descoberta de testes

Por padrão, o pytest procura arquivos `test_*.py` ou `*_test.py`, dentro deles funções `test_*` e classes `Test*` (sem `__init__`) com métodos `test_*`. A pasta e os padrões podem ser configurados em `pyproject.toml`, `pytest.ini`, `tox.ini` ou `setup.cfg`.

```python
import pytest

from loja.precos import aplicar_desconto


def test_aplica_desconto_percentual():
    assert aplicar_desconto(200.0, 10) == 180.0


def test_desconto_maior_que_cem_por_cento_gera_erro():
    with pytest.raises(ValueError, match="entre 0 e 100"):
        aplicar_desconto(100.0, 150)


def test_valores_monetarios_com_tolerancia():
    assert aplicar_desconto(10.0, 33.3) == pytest.approx(6.67, abs=0.01)
```

### Fixtures

Fixtures preparam e limpam recursos para os testes (dados, conexões, clientes HTTP, arquivos temporários). Um teste recebe a fixture declarando um parâmetro com o mesmo nome. O código após o `yield` é a limpeza (teardown). O escopo define por quanto tempo a fixture vive: `function` (padrão, uma por teste), `class`, `module`, `package` e `session` (uma para toda a execução). Fixtures podem depender de outras fixtures, e `autouse=True` aplica a fixture a todos os testes do escopo. Fixtures colocadas em um arquivo `conftest.py` ficam disponíveis para todos os testes da pasta e subpastas, sem importação.

```python
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from loja.app import criar_app
from loja.banco import Base, obter_sessao


@pytest.fixture(scope="session")
def engine():
    engine = create_engine("sqlite+pysqlite:///:memory:", future=True)
    Base.metadata.create_all(engine)
    yield engine
    engine.dispose()


@pytest.fixture
def sessao(engine):
    conexao = engine.connect()
    transacao = conexao.begin()
    sessao = sessionmaker(bind=conexao)()
    yield sessao
    sessao.close()
    transacao.rollback()
    conexao.close()


@pytest.fixture
def cliente(sessao):
    app = criar_app()
    app.dependency_overrides[obter_sessao] = lambda: sessao
    with TestClient(app) as c:
        yield c


def test_cria_produto(cliente):
    resposta = cliente.post("/produtos", json={"sku": "TEC-01", "nome": "Teclado", "preco": 150})
    assert resposta.status_code == 201
    assert resposta.json()["sku"] == "TEC-01"
```

Nesse exemplo, cada teste roda dentro de uma transação desfeita ao final, o que mantém os testes isolados sem recriar o banco.

### Fixtures embutidas do pytest

| Fixture | Para que serve |
|---|---|
| `tmp_path` | Pasta temporária única por teste (`pathlib.Path`) |
| `tmp_path_factory` | Pastas temporárias em escopos maiores |
| `monkeypatch` | Alterar atributos, variáveis de ambiente, dicionários e `sys.path` com desfazimento automático |
| `capsys` / `capfd` | Capturar o que foi escrito na saída padrão e de erro |
| `caplog` | Capturar registros do módulo `logging` |
| `request` | Informações sobre o teste e parâmetros da fixture |
| `recwarn` | Capturar avisos (warnings) |
| `pytestconfig` | Acesso à configuração e às opções de linha de comando |

```python
def test_le_configuracao_do_ambiente(monkeypatch, tmp_path):
    arquivo = tmp_path / "config.toml"
    arquivo.write_text('nivel = "debug"\n', encoding="utf-8")
    monkeypatch.setenv("APP_CONFIG", str(arquivo))
    from loja.config import carregar
    assert carregar().nivel == "debug"


def test_mensagem_no_log(caplog):
    import logging
    with caplog.at_level(logging.WARNING):
        logging.getLogger("loja").warning("estoque baixo para TEC-01")
    assert "estoque baixo" in caplog.text
```

### Parametrização

`@pytest.mark.parametrize` executa o mesmo teste com várias entradas, gerando um caso de teste para cada conjunto. Fixtures também podem ser parametrizadas com `@pytest.fixture(params=[...])`.

```python
import pytest

from loja.validacao import cpf_valido


@pytest.mark.parametrize(
    ("cpf", "esperado"),
    [
        ("529.982.247-25", True),
        ("52998224725", True),
        ("111.111.111-11", False),
        ("123", False),
        ("", False),
    ],
    ids=["formatado", "so-digitos", "repetido", "curto", "vazio"],
)
def test_validacao_de_cpf(cpf, esperado):
    assert cpf_valido(cpf) is esperado
```

### Marcadores (marks)

- `@pytest.mark.skip(reason="...")`: pula o teste.
- `@pytest.mark.skipif(sys.platform == "win32", reason="...")`: pula sob condição.
- `@pytest.mark.xfail(reason="bug conhecido")`: espera que falhe; se passar, é relatado.
- `@pytest.mark.parametrize`: parametrização.
- `@pytest.mark.usefixtures("nome")`: usa uma fixture sem recebê-la como parâmetro.
- Marcadores personalizados (`@pytest.mark.lento`, `@pytest.mark.integracao`) devem ser registrados na configuração e permitem selecionar testes com `-m`.

### Configuração do pytest no pyproject.toml

```toml
[tool.pytest.ini_options]
testpaths = ["tests"]
addopts = "-ra --strict-markers --strict-config"
markers = [
    "lento: testes demorados",
    "integracao: testes que usam serviços reais",
]
filterwarnings = ["error"]
```

### Comandos úteis do pytest

| Comando | O que faz |
|---|---|
| `pytest` | Executa todos os testes encontrados |
| `pytest tests/test_precos.py` | Executa um arquivo |
| `pytest tests/test_precos.py::test_aplica_desconto_percentual` | Executa um teste específico |
| `pytest -k "desconto and not erro"` | Seleciona por expressão sobre os nomes |
| `pytest -m "not lento"` | Seleciona por marcador |
| `pytest -x` / `--maxfail=3` | Para na primeira falha / após três |
| `pytest -v` / `-q` | Mais ou menos detalhes |
| `pytest -s` | Mostra os `print` (desliga a captura) |
| `pytest --lf` / `--ff` | Roda só os que falharam por último / primeiro os que falharam |
| `pytest --pdb` | Abre o depurador na falha |
| `pytest --durations=10` | Mostra os testes mais lentos |
| `pytest -n auto` | Executa em paralelo (plugin pytest-xdist) |
| `pytest --cov=loja --cov-report=term-missing` | Cobertura com linhas não cobertas (plugin pytest-cov) |
| `pytest --collect-only` | Lista os testes sem executar |

### Plugins populares do pytest

pytest-cov (cobertura), pytest-xdist (execução paralela e distribuída), pytest-asyncio e anyio (testes de código assíncrono com `async def`), pytest-mock (fixture `mocker` sobre `unittest.mock`), pytest-django, pytest-httpx e respx (simular requisições HTTP do httpx), responses (simular `requests`), pytest-benchmark (medição de desempenho), pytest-randomly (ordem aleatória para revelar dependências entre testes), pytest-timeout, pytest-bdd, hypothesis (testes baseados em propriedades) e syrupy (testes de snapshot).

```python
import pytest

from loja.cotacao import converter


@pytest.mark.asyncio
async def test_converte_usando_cotacao(mocker):
    buscar = mocker.patch("loja.cotacao.buscar_cotacao", return_value=5.0)
    assert await converter(10.0, "USD", "BRL") == 50.0
    buscar.assert_awaited_once_with("USD", "BRL")
```

### unittest.mock

O módulo `unittest.mock` da biblioteca padrão oferece `Mock`, `MagicMock`, `AsyncMock` e `patch`. Regra importante: aplique o `patch` onde o objeto é usado, não onde foi definido. Se `loja/pedidos.py` faz `from loja.email import enviar`, o patch correto é `patch("loja.pedidos.enviar")`. Use `autospec=True` para que o mock respeite a assinatura real e acuse chamadas inválidas.

## Testes em outras linguagens

### JUnit 5 e Mockito (Java)

```java
@ExtendWith(MockitoExtension.class)
class ServicoDePedidosTest {

    @Mock RepositorioDePedidos repositorio;
    @Mock GatewayDePagamento pagamento;
    @InjectMocks ServicoDePedidos servico;

    @Test
    void deveConfirmarPedidoQuandoPagamentoAprovado() {
        var pedido = new Pedido(42L, new BigDecimal("150.00"));
        when(repositorio.buscar(42L)).thenReturn(Optional.of(pedido));
        when(pagamento.cobrar(any())).thenReturn(Resultado.APROVADO);

        servico.confirmar(42L);

        assertThat(pedido.status()).isEqualTo(Status.PAGO);
        verify(repositorio).salvar(pedido);
    }

    @ParameterizedTest
    @CsvSource({"100.00, 10, 90.00", "50.00, 0, 50.00"})
    void deveAplicarDesconto(BigDecimal valor, int percentual, BigDecimal esperado) {
        assertThat(Precos.aplicarDesconto(valor, percentual)).isEqualByComparingTo(esperado);
    }
}
```

Anotações do JUnit 5: `@Test`, `@BeforeEach`, `@AfterEach`, `@BeforeAll`, `@AfterAll`, `@DisplayName`, `@Nested`, `@Disabled`, `@ParameterizedTest` com `@ValueSource`, `@CsvSource` e `@MethodSource`, `@Tag`, `@Timeout`. Asserções com `Assertions` do JUnit ou AssertJ (`assertThat(...)`, fluente). No Spring Boot: `@SpringBootTest`, `@WebMvcTest` com `MockMvc`, `@DataJpaTest` e `@MockitoBean`.

### Jest e Vitest (JavaScript e TypeScript)

Jest (Meta) e Vitest (do ecossistema Vite, com API compatível e mais rápido em projetos Vite e ESM) usam `describe`, `it`/`test`, `expect` com matchers (`toBe`, `toEqual`, `toThrow`, `toHaveBeenCalledWith`, `toMatchSnapshot`), `beforeEach`/`afterEach` e funções simuladas (`jest.fn`, `vi.fn`, `vi.mock`, `vi.spyOn`, timers falsos). Para componentes React, Vue e Svelte, a Testing Library testa pelo ponto de vista do usuário (buscar elementos por papel e texto, como `getByRole("button", { name: "Salvar" })`), e o MSW (Mock Service Worker) simula APIs na camada de rede.

```typescript
import { describe, expect, it, vi } from "vitest";
import { calcularFrete } from "./frete";

describe("calcularFrete", () => {
  it("é grátis acima de R$ 300", () => {
    expect(calcularFrete({ subtotal: 350, cep: "20000-000" })).toBe(0);
  });

  it("consulta a tabela da transportadora abaixo do mínimo", async () => {
    const tabela = vi.fn().mockResolvedValue(25);
    await expect(calcularFrete({ subtotal: 100, cep: "20000-000" }, tabela)).resolves.toBe(25);
    expect(tabela).toHaveBeenCalledWith("20000-000");
  });
});
```

### Outras ferramentas de teste por linguagem

- **C# / .NET:** xUnit, NUnit, MSTest, FluentAssertions, Moq, NSubstitute, Bogus, Verify (snapshots).
- **Go:** pacote `testing` (`func TestX(t *testing.T)`, testes em tabela, `t.Run`, benchmarks, fuzzing), testify, gomock.
- **Rust:** `#[test]` e `#[cfg(test)]`, `cargo test`, testes de documentação, proptest, mockall, criterion (benchmarks).
- **PHP:** PHPUnit, Pest. **Ruby:** RSpec, Minitest. **Swift:** XCTest e Swift Testing.

## Testes de ponta a ponta (E2E)

### Playwright

Playwright (Microsoft) automatiza Chromium, Firefox e WebKit com uma única API, em TypeScript/JavaScript, Python, Java e .NET. Recursos: espera automática por elementos (auto-wait), localizadores resilientes por papel e texto, asserções que tentam de novo até o estado esperado (web-first assertions), isolamento por contexto de navegador, execução paralela, emulação de dispositivos, interceptação de rede, gravação de testes (codegen), Trace Viewer (linha do tempo com capturas, rede e console para depurar falhas no CI), capturas para regressão visual e testes de API.

```typescript
import { expect, test } from "@playwright/test";

test("cliente conclui uma compra", async ({ page }) => {
  await page.goto("/");
  await page.getByRole("searchbox", { name: "Buscar" }).fill("teclado");
  await page.getByRole("link", { name: /Teclado mecânico/ }).click();
  await page.getByRole("button", { name: "Adicionar ao carrinho" }).click();
  await page.getByRole("link", { name: "Carrinho" }).click();
  await expect(page.getByTestId("total")).toHaveText("R$ 150,00");
  await page.getByRole("button", { name: "Finalizar compra" }).click();
  await expect(page.getByRole("heading", { name: "Pedido confirmado" })).toBeVisible();
});
```

### Cypress, Selenium e outros

Cypress roda os testes dentro do navegador, com ótima experiência de depuração (viagem no tempo pelos comandos), testes de componentes e simulação de rede; historicamente foi focado em Chromium e Firefox. Selenium WebDriver é o padrão mais antigo (W3C WebDriver), com suporte a muitas linguagens e navegadores e execução em grade (Selenium Grid). Para aplicativos móveis: Appium, Espresso (Android), XCUITest (iOS), Maestro e Detox (React Native).

## Testes de carga e desempenho

Testes de carga verificam latência, vazão e erros sob volume. Tipos: carga (volume esperado), estresse (acima do esperado, até quebrar), pico (spike, aumento súbito), resistência (soak, carga por horas para revelar vazamentos) e escalabilidade. Métricas: requisições por segundo, percentis de latência (p50, p95, p99), taxa de erros e uso de recursos.

```javascript k6
import http from "k6/http";
import { check, sleep } from "k6";

export const options = {
  stages: [
    { duration: "1m", target: 50 },
    { duration: "3m", target: 50 },
    { duration: "1m", target: 0 },
  ],
  thresholds: {
    http_req_failed: ["rate<0.01"],
    http_req_duration: ["p(95)<400"],
  },
};

export default function () {
  const resposta = http.get(`${__ENV.BASE_URL}/api/produtos?pagina=1`);
  check(resposta, { "status 200": (r) => r.status === 200 });
  sleep(1);
}
```

k6 (Grafana) usa scripts em JavaScript e limites (thresholds) que fazem o teste falhar no CI. JMeter (Apache) tem interface gráfica e muitos protocolos. Gatling usa Scala, Java ou Kotlin. Locust usa Python. Artillery usa YAML e JavaScript.

## Testes de contrato

Em microsserviços, testes de contrato orientados ao consumidor (consumer-driven contracts) garantem que mudanças no provedor não quebram os consumidores. Com o Pact, o consumidor escreve testes que geram um contrato (as requisições que faz e as respostas que espera), publicado em um Pact Broker; o provedor verifica, no seu CI, que atende a todos os contratos dos consumidores. Para APIs descritas em OpenAPI, ferramentas como Schemathesis e Dredd testam a implementação contra a especificação.

## Qualidade de código e análise estática

| Categoria | Ferramentas |
|---|---|
| Linters | ESLint, Biome, oxlint (JS/TS); Ruff, Pylint (Python); golangci-lint (Go); Clippy (Rust); Checkstyle, PMD, SpotBugs (Java); analisadores Roslyn (C#); ShellCheck (Bash); Hadolint (Dockerfile); TFLint (Terraform) |
| Formatadores | Prettier, Biome (JS/TS); Ruff format, Black (Python); gofmt; rustfmt; dotnet format; google-java-format, Spotless |
| Verificação de tipos | TypeScript (`tsc`), mypy, Pyright |
| Análise estática de qualidade e segurança (SAST) | SonarQube e SonarCloud, Semgrep, CodeQL, Snyk Code |
| Dependências (SCA) | Dependabot, Renovate, Snyk, OWASP Dependency-Check, npm audit, pip-audit, osv-scanner |
| Ganchos de commit | pre-commit (Python), Husky e lint-staged (JS) |
| Revisão de código | Pull requests com CI, CODEOWNERS, revisão assistida por IA |

Métricas de qualidade: complexidade ciclomática (número de caminhos independentes em uma função), complexidade cognitiva, duplicação, dívida técnica, cobertura e acoplamento. Um "quality gate" no CI bloqueia o merge quando o código novo não atinge os critérios definidos.

## Perguntas frequentes sobre testes

### Qual a diferença entre teste unitário e teste de integração?

O teste unitário verifica uma pequena parte do código isolada, sem banco, rede ou arquivos reais, e roda em milissegundos. O teste de integração verifica a colaboração entre partes reais, como o código e o banco de dados, e é mais lento, mas pega problemas que os unitários não pegam, como erros de SQL e configuração.

### Qual a diferença entre mock e stub?

O stub apenas devolve respostas prontas para que o teste avance. O mock, além disso, carrega expectativas sobre como deve ser chamado (quais métodos, com quais argumentos, quantas vezes) e o teste verifica essas interações.

### O que é uma fixture no pytest?

É uma função marcada com `@pytest.fixture` que prepara um recurso para os testes (dados, conexão, cliente HTTP, pasta temporária) e, depois do `yield`, faz a limpeza. Os testes recebem a fixture pelo nome do parâmetro, e o escopo (`function`, `module`, `session`) define quantas vezes ela é criada.

### Para que serve o conftest.py?

É um arquivo especial do pytest onde ficam fixtures, hooks e plugins locais compartilhados por todos os testes da pasta em que está e das subpastas, sem necessidade de importação.

### Como rodar só um teste no pytest?

Informe o caminho com o nome do teste: `pytest tests/test_precos.py::test_aplica_desconto_percentual`. Também é possível filtrar por parte do nome com `-k` ou por marcador com `-m`.

### O que é TDD?

É o desenvolvimento guiado por testes: escrever primeiro um teste que falha para o próximo comportamento, depois o código mínimo para passar e, por fim, refatorar com os testes verdes, repetindo o ciclo vermelho-verde-refatorar.

### Qual cobertura de testes é ideal?

Não existe um número mágico. Muitas equipes usam entre 70% e 90% como referência, mas o importante é cobrir bem as regras de negócio e os caminhos críticos, com asserções significativas. Cobertura de 100% com testes fracos protege menos que 80% com testes bons; testes de mutação ajudam a medir a qualidade real.

### O que é um teste flaky?

É um teste instável, que às vezes passa e às vezes falha sem mudança no código, normalmente por dependência de tempo, ordem de execução, estado compartilhado, rede ou esperas fixas. Deve ser corrigido (com esperas por condição, isolamento e dados determinísticos) ou isolado, porque mina a confiança na suíte.
