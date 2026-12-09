# C# e a plataforma .NET
> A linguagem da Microsoft para back-ends, aplicações Windows, jogos com Unity, aplicações multiplataforma e serviços em nuvem.

## Linguagem C#

### Origem e características do C#

O C# (lê-se "C sharp") foi criado por Anders Hejlsberg na Microsoft e lançado em 2002 com o .NET Framework. É uma linguagem orientada a objetos e multiparadigma, com tipagem estática e forte, coleta de lixo, genéricos reais (reificados, preservados em tempo de execução), LINQ, `async/await` (o C# popularizou esse modelo em 2012) e pattern matching. O código C# é compilado pelo compilador Roslyn para IL (Intermediate Language), que roda no CLR (Common Language Runtime) com compilação JIT, ou é compilado antecipadamente com Native AOT.

### .NET Framework, .NET Core e .NET moderno

- **.NET Framework (2002–4.8.x):** só para Windows; continua recebendo correções de segurança, mas sem novos recursos.
- **.NET Core (2016–3.1):** reescrita multiplataforma (Windows, Linux, macOS) e de código aberto.
- **.NET 5 em diante:** unificação sob o nome .NET. Versões pares são LTS (três anos de suporte) e ímpares são STS (Standard-Term Support, 24 meses desde o .NET 9). O .NET 10 é LTS, lançado em novembro de 2025 com suporte até novembro de 2028, junto com o C# 14. Novas versões saem todo mês de novembro.

### Sintaxe básica do C#

```csharp
using System;
using System.Collections.Generic;
using System.Linq;

public record Produto(int Id, string Nome, string Categoria, decimal Preco);

public static class Programa
{
    public static void Main()
    {
        var produtos = new List<Produto>
        {
            new(1, "Notebook", "Informática", 4500m),
            new(2, "Mouse", "Informática", 90m),
            new(3, "Cadeira", "Móveis", 800m),
        };

        var resumo = produtos
            .Where(p => p.Preco > 50m)
            .GroupBy(p => p.Categoria)
            .Select(g => new { Categoria = g.Key, Total = g.Sum(p => p.Preco), Quantidade = g.Count() })
            .OrderByDescending(x => x.Total);

        foreach (var item in resumo)
        {
            Console.WriteLine($"{item.Categoria}: {item.Quantidade} itens, total {item.Total:C}");
        }
    }
}
```

Desde o C# 9 é possível usar instruções de nível superior (top-level statements): o arquivo `Program.cs` pode conter o código diretamente, sem declarar a classe e o `Main`. Convenções de nomes no C#: classes, métodos, propriedades e namespaces em `PascalCase`; variáveis locais e parâmetros em `camelCase`; campos privados com `_camelCase`; interfaces começam com `I` (`IRepositorio`).

### Tipos de valor e tipos de referência

No C#, `struct`, `enum` e os tipos numéricos são tipos de valor: guardam o dado diretamente e são copiados na atribuição. `class`, `interface`, `delegate`, `string` e arrays são tipos de referência. `record` (C# 9) cria tipos de referência imutáveis com igualdade por valor; `record struct` (C# 10) faz o mesmo para tipos de valor. Com tipos de referência anuláveis habilitados (`<Nullable>enable</Nullable>`), `string` não aceita nulo e `string?` aceita, e o compilador avisa sobre possíveis desreferências nulas.

### Propriedades, eventos e delegates

Propriedades encapsulam campos com `get` e `set`, inclusive auto-propriedades (`public string Nome { get; set; }`), propriedades somente de inicialização (`init`) e propriedades obrigatórias (`required`). Delegates são tipos que representam métodos (`Func<T, TResult>`, `Action<T>`, `Predicate<T>`). Eventos (`event`) implementam o padrão observador sobre delegates. Expressões lambda (`x => x * 2`) criam delegates ou árvores de expressão.

### LINQ

LINQ (Language Integrated Query) permite consultar coleções, bancos de dados e XML com a mesma sintaxe. Há duas formas: sintaxe de métodos (`lista.Where(...).Select(...)`) e sintaxe de consulta (`from p in produtos where p.Preco > 100 select p.Nome`). Sobre `IEnumerable<T>` o LINQ executa em memória; sobre `IQueryable<T>` (Entity Framework Core) a expressão é traduzida para SQL. A execução é adiada até a enumeração; chamadas como `ToList()`, `Count()` e `First()` disparam a consulta.

### Programação assíncrona em C#

Métodos `async` retornam `Task`, `Task<T>` ou `ValueTask<T>`, e `await` espera o resultado sem bloquear a thread. Boas práticas: usar `async` de ponta a ponta (não chamar `.Result` ou `.Wait()`, que podem causar deadlocks), propagar `CancellationToken`, evitar `async void` exceto em handlers de eventos, e usar `IAsyncEnumerable<T>` com `await foreach` para fluxos de dados. `Task.WhenAll` executa tarefas em paralelo e espera todas; `Task.WhenAny` espera a primeira.

```csharp
public async Task<IReadOnlyList<string>> BaixarTitulosAsync(IEnumerable<string> urls, CancellationToken ct)
{
    using var http = new HttpClient();
    var tarefas = urls.Select(url => http.GetStringAsync(url, ct));
    var paginas = await Task.WhenAll(tarefas);
    return paginas.Select(p => p.Length > 60 ? p[..60] : p).ToList();
}
```

### Pattern matching em C#

O C# suporta padrões de tipo (`if (obj is Cliente c)`), padrões de propriedade (`pedido is { Status: "Pago", Total: > 100 }`), padrões relacionais (`< 0`, `>= 18`), padrões lógicos (`and`, `or`, `not`), padrões de lista (`[1, 2, ..]`) e expressões `switch`:

```csharp
string Classificar(decimal valor) => valor switch
{
    < 0 => "inválido",
    0 => "gratuito",
    <= 100 => "barato",
    <= 1000 => "médio",
    _ => "caro",
};
```

### Gerenciamento de memória e desempenho no .NET

O GC do .NET é geracional (gerações 0, 1 e 2, mais o Large Object Heap para objetos acima de 85 KB) e tem modos de estação de trabalho e servidor. `IDisposable` e a instrução `using` liberam recursos não gerenciados (arquivos, conexões) de forma determinística. Para desempenho, o .NET oferece `Span<T>`, `Memory<T>`, `stackalloc`, `ArrayPool<T>`, `ref struct` e Native AOT, além do BenchmarkDotNet para medições.

## Ecossistema .NET

### Tipos de aplicação

| Tecnologia | Para que serve |
|---|---|
| ASP.NET Core | APIs web, MVC, Razor Pages, Minimal APIs |
| Blazor | Interfaces web em C# (no servidor ou em WebAssembly) |
| SignalR | Comunicação em tempo real (WebSockets) |
| gRPC para .NET | Serviços gRPC de alto desempenho |
| Entity Framework Core | ORM para SQL Server, PostgreSQL, MySQL, SQLite, Cosmos DB |
| .NET MAUI | Aplicativos multiplataforma (Android, iOS, Windows, macOS) |
| WPF e Windows Forms | Aplicações desktop para Windows |
| Worker Service | Serviços em segundo plano |
| Azure Functions | Funções serverless |
| Unity | Motor de jogos que usa C# como linguagem de script |
| .NET Aspire | Orquestração local e observabilidade de aplicações distribuídas |

### CLI do .NET

```bash
dotnet new webapi -n Loja.Api
dotnet add package Microsoft.EntityFrameworkCore.SqlServer
dotnet build
dotnet test
dotnet run --project Loja.Api
dotnet publish -c Release -o ./publicado
dotnet ef migrations add CriarTabelaProdutos
dotnet ef database update
```

Pacotes vêm do NuGet. Um projeto é descrito por um arquivo `.csproj` (MSBuild) e vários projetos são agrupados em uma solução (`.sln` ou o formato mais novo `.slnx`).

### Testes e qualidade no .NET

Frameworks de teste: xUnit, NUnit e MSTest. Bibliotecas de apoio: FluentAssertions ou Shouldly (asserções), Moq ou NSubstitute (dublês de teste), Bogus (dados falsos), Testcontainers e `WebApplicationFactory` (testes de integração de APIs). Analisadores Roslyn, `dotnet format` e SonarAnalyzer ajudam na qualidade do código.

## Perguntas frequentes sobre C# e .NET

### Qual a diferença entre C# e .NET?

C# é a linguagem de programação. .NET é a plataforma: o runtime (CLR), a biblioteca de classes, o SDK e os frameworks (ASP.NET Core, EF Core, MAUI). O .NET também executa F# e Visual Basic.

### C# roda em Linux?

Sim. Desde o .NET Core, o .NET é multiplataforma e de código aberto. APIs ASP.NET Core rodam em Linux, em containers Docker e em qualquer nuvem. Apenas tecnologias específicas, como WPF e Windows Forms, continuam exclusivas do Windows.

### Qual a diferença entre struct e class em C#?

`struct` é tipo de valor: copiado na atribuição, normalmente alocado na pilha ou dentro de outro objeto, sem herança. `class` é tipo de referência: alocado no heap, compartilhado por referência e com herança. Use `struct` para valores pequenos e imutáveis, como coordenadas e dinheiro.

### O que é Entity Framework Core?

É o ORM oficial do .NET. Ele mapeia classes C# para tabelas, traduz consultas LINQ para SQL, controla mudanças nos objetos e gera migrações de esquema. Pontos de atenção: evitar o problema N+1 com `Include` ou projeções, usar `AsNoTracking` em consultas somente leitura e acompanhar o SQL gerado nos logs.

### Por que não usar .Result em código assíncrono?

`.Result` e `.Wait()` bloqueiam a thread até a tarefa terminar. Em ambientes com contexto de sincronização (aplicações desktop e o ASP.NET clássico) isso pode causar deadlock, e em qualquer ambiente desperdiça threads do pool. Use `await` em toda a cadeia de chamadas.

### Quais são os principais frameworks do C# e .NET?

- **ASP.NET Core:** framework web do .NET para APIs (controllers ou minimal APIs), aplicações MVC e Razor Pages, com alto desempenho e injeção de dependência nativa.
- **Blazor:** interfaces web interativas escritas em C#, rodando no servidor ou no navegador com WebAssembly.
- **Entity Framework Core:** ORM oficial do .NET, com LINQ e migrations; o Dapper é a alternativa leve (micro ORM).
- **.NET MAUI:** aplicativos mobile e desktop multiplataforma (Android, iOS, Windows, macOS) com um único código.
- **WPF, WinForms e WinUI:** aplicações desktop para Windows; o Avalonia leva interfaces em C# também para macOS e Linux.
- **SignalR:** comunicação em tempo real (WebSockets) em aplicações ASP.NET Core.
- **gRPC para .NET:** comunicação eficiente entre serviços.
- **Orleans:** framework de atores para sistemas distribuídos.
- **Unity:** engine de jogos que usa C# para a lógica dos jogos.
- **xUnit, NUnit e MSTest:** testes automatizados.
