#define WIN32_LEAN_AND_MEAN
#ifndef UNICODE
#define UNICODE
#endif
#ifndef _UNICODE
#define _UNICODE
#endif
#include <windows.h>
#include <stdarg.h>
#include <stdio.h>
#include <string.h>
#include <wchar.h>

#define TITULO L"Nexo"
#define LIMITE 4096
#define FNV_INICIO 14695981039346656037ULL
#define FNV_PRIMO 1099511628211ULL

static wchar_t raiz[LIMITE];
static wchar_t python_venv[LIMITE];
static wchar_t pythonw_venv[LIMITE];
static HANDLE console_entrada = INVALID_HANDLE_VALUE;
static HANDLE console_saida = INVALID_HANDLE_VALUE;
static unsigned char bloco[65536];

static void montar(wchar_t *destino, const wchar_t *relativo)
{
    swprintf(destino, LIMITE, L"%ls\\%ls", raiz, relativo);
}

static BOOL existe(const wchar_t *relativo)
{
    wchar_t alvo[LIMITE];
    montar(alvo, relativo);
    return GetFileAttributesW(alvo) != INVALID_FILE_ATTRIBUTES;
}

static void avisar(const wchar_t *formato, ...)
{
    wchar_t texto[LIMITE];
    va_list argumentos;
    va_start(argumentos, formato);
    vswprintf(texto, LIMITE, formato, argumentos);
    va_end(argumentos);
    MessageBoxW(NULL, texto, TITULO, MB_OK | MB_ICONWARNING | MB_SETFOREGROUND);
}

static void escrever(const wchar_t *formato, ...)
{
    wchar_t texto[LIMITE];
    DWORD escritos;
    va_list argumentos;
    if (console_saida == INVALID_HANDLE_VALUE)
        return;
    va_start(argumentos, formato);
    vswprintf(texto, LIMITE, formato, argumentos);
    va_end(argumentos);
    WriteConsoleW(console_saida, texto, (DWORD)wcslen(texto), &escritos, NULL);
}

static void abrir_console(void)
{
    SECURITY_ATTRIBUTES herdavel = {sizeof(herdavel), NULL, TRUE};
    if (console_saida != INVALID_HANDLE_VALUE)
        return;
    AllocConsole();
    SetConsoleTitleW(L"Nexo - preparando o aplicativo");
    console_entrada = CreateFileW(L"CONIN$", GENERIC_READ | GENERIC_WRITE, FILE_SHARE_READ | FILE_SHARE_WRITE, &herdavel,
                                  OPEN_EXISTING, 0, NULL);
    console_saida = CreateFileW(L"CONOUT$", GENERIC_READ | GENERIC_WRITE, FILE_SHARE_READ | FILE_SHARE_WRITE, &herdavel,
                                OPEN_EXISTING, 0, NULL);
}

static void fechar_console(void)
{
    if (console_entrada != INVALID_HANDLE_VALUE)
        CloseHandle(console_entrada);
    if (console_saida != INVALID_HANDLE_VALUE)
        CloseHandle(console_saida);
    console_entrada = console_saida = INVALID_HANDLE_VALUE;
    FreeConsole();
}

static __declspec(noreturn) void falhar(const wchar_t *texto)
{
    wchar_t tecla[2];
    DWORD lidos;
    if (console_saida == INVALID_HANDLE_VALUE) {
        avisar(L"%ls", texto);
    } else {
        escrever(L"\n%ls\n\nPressione Enter para fechar.", texto);
        FlushConsoleInputBuffer(console_entrada);
        ReadConsoleW(console_entrada, tecla, 1, &lidos, NULL);
        fechar_console();
    }
    ExitProcess(1);
}

static DWORD executar(const wchar_t *comando, const wchar_t *pasta, BOOL visivel)
{
    wchar_t linha[LIMITE];
    STARTUPINFOW inicio;
    PROCESS_INFORMATION processo;
    DWORD codigo = (DWORD)-1;
    wcsncpy(linha, comando, LIMITE - 1);
    linha[LIMITE - 1] = L'\0';
    ZeroMemory(&inicio, sizeof(inicio));
    inicio.cb = sizeof(inicio);
    if (visivel) {
        inicio.dwFlags = STARTF_USESTDHANDLES;
        inicio.hStdInput = console_entrada;
        inicio.hStdOutput = console_saida;
        inicio.hStdError = console_saida;
    }
    if (!CreateProcessW(NULL, linha, NULL, NULL, visivel, visivel ? 0 : CREATE_NO_WINDOW, NULL, pasta, &inicio, &processo))
        return (DWORD)-1;
    WaitForSingleObject(processo.hProcess, INFINITE);
    GetExitCodeProcess(processo.hProcess, &codigo);
    CloseHandle(processo.hThread);
    CloseHandle(processo.hProcess);
    return codigo;
}

static unsigned long long misturar(unsigned long long hash, const void *dados, size_t tamanho)
{
    const unsigned char *bytes = (const unsigned char *)dados;
    for (size_t i = 0; i < tamanho; i++) {
        hash ^= bytes[i];
        hash *= FNV_PRIMO;
    }
    return hash;
}

static unsigned long long conteudo(unsigned long long hash, const wchar_t *relativo)
{
    wchar_t alvo[LIMITE];
    DWORD lidos;
    HANDLE arquivo;
    montar(alvo, relativo);
    arquivo = CreateFileW(alvo, GENERIC_READ, FILE_SHARE_READ | FILE_SHARE_WRITE, NULL, OPEN_EXISTING, FILE_ATTRIBUTE_NORMAL, NULL);
    if (arquivo == INVALID_HANDLE_VALUE)
        return misturar(hash, relativo, wcslen(relativo) * sizeof(wchar_t));
    while (ReadFile(arquivo, bloco, sizeof(bloco), &lidos, NULL) && lidos > 0)
        hash = misturar(hash, bloco, lidos);
    CloseHandle(arquivo);
    return hash;
}

static unsigned long long arvore(unsigned long long hash, const wchar_t *pasta)
{
    wchar_t busca[LIMITE];
    wchar_t filho[LIMITE];
    WIN32_FIND_DATAW item;
    HANDLE procura;
    swprintf(busca, LIMITE, L"%ls\\*", pasta);
    procura = FindFirstFileExW(busca, FindExInfoBasic, &item, FindExSearchNameMatch, NULL, FIND_FIRST_EX_LARGE_FETCH);
    if (procura == INVALID_HANDLE_VALUE)
        return hash;
    do {
        if (item.cFileName[0] == L'.' || !wcscmp(item.cFileName, L"node_modules") || !wcscmp(item.cFileName, L"dist"))
            continue;
        hash = misturar(hash, item.cFileName, wcslen(item.cFileName) * sizeof(wchar_t));
        if (item.dwFileAttributes & FILE_ATTRIBUTE_DIRECTORY) {
            swprintf(filho, LIMITE, L"%ls\\%ls", pasta, item.cFileName);
            hash = arvore(hash, filho);
        } else {
            hash = misturar(hash, &item.nFileSizeLow, sizeof(item.nFileSizeLow));
            hash = misturar(hash, &item.nFileSizeHigh, sizeof(item.nFileSizeHigh));
            hash = misturar(hash, &item.ftLastWriteTime, sizeof(item.ftLastWriteTime));
        }
    } while (FindNextFileW(procura, &item));
    FindClose(procura);
    return hash;
}

static void assinatura_python(char *saida)
{
    snprintf(saida, 17, "%016llx", conteudo(FNV_INICIO, L"requirements.txt"));
}

static void assinatura_interface(char *saida)
{
    wchar_t pasta[LIMITE];
    unsigned long long hash = conteudo(FNV_INICIO, L"frontend\\package-lock.json");
    montar(pasta, L"frontend");
    snprintf(saida, 17, "%016llx", arvore(hash, pasta));
}

static BOOL confere(const wchar_t *relativo, const char *assinatura)
{
    wchar_t alvo[LIMITE];
    char lido[17] = {0};
    DWORD lidos = 0;
    HANDLE arquivo;
    montar(alvo, relativo);
    arquivo = CreateFileW(alvo, GENERIC_READ, FILE_SHARE_READ, NULL, OPEN_EXISTING, FILE_ATTRIBUTE_NORMAL, NULL);
    if (arquivo == INVALID_HANDLE_VALUE)
        return FALSE;
    ReadFile(arquivo, lido, 16, &lidos, NULL);
    CloseHandle(arquivo);
    return lidos == 16 && !memcmp(lido, assinatura, 16);
}

static void gravar(const wchar_t *relativo, const char *assinatura)
{
    wchar_t alvo[LIMITE];
    DWORD escritos;
    HANDLE arquivo;
    montar(alvo, relativo);
    arquivo = CreateFileW(alvo, GENERIC_WRITE, 0, NULL, CREATE_ALWAYS, FILE_ATTRIBUTE_NORMAL, NULL);
    if (arquivo == INVALID_HANDLE_VALUE)
        return;
    WriteFile(arquivo, assinatura, 16, &escritos, NULL);
    CloseHandle(arquivo);
}

static BOOL localizar_python(wchar_t *escolhido)
{
    static const wchar_t *candidatos[] = {L"py -3.12", L"py -3.13", L"py -3.11", L"python"};
    wchar_t linha[LIMITE];
    for (size_t i = 0; i < sizeof(candidatos) / sizeof(candidatos[0]); i++) {
        swprintf(linha, LIMITE,
                 L"%ls -c \"import sys; sys.exit(0 if sys.version_info >= (3, 11) and sys.maxsize > 2**32 else 1)\"",
                 candidatos[i]);
        if (executar(linha, raiz, FALSE) == 0) {
            wcscpy(escolhido, candidatos[i]);
            return TRUE;
        }
    }
    return FALSE;
}

static void etapa(const wchar_t *texto)
{
    escrever(L"\n==> %ls\n\n", texto);
}

static void preparar_python(const char *assinatura)
{
    wchar_t base[32];
    wchar_t linha[LIMITE];
    if (!existe(L".venv\\Scripts\\python.exe")) {
        etapa(L"Criando o ambiente Python em .venv");
        if (!localizar_python(base))
            falhar(L"Python 3.11 ou mais recente (64 bits) não encontrado.\n"
                   L"Instale o Python 3.12 em https://www.python.org/downloads/ e abra o Nexo.exe de novo.");
        swprintf(linha, LIMITE, L"%ls -m venv \"%ls\\.venv\"", base, raiz);
        if (executar(linha, raiz, TRUE) != 0 || !existe(L".venv\\Scripts\\python.exe"))
            falhar(L"Não foi possível criar o ambiente .venv.");
    }
    etapa(L"Instalando as dependências do Python (na primeira vez leva alguns minutos)");
    swprintf(linha, LIMITE, L"\"%ls\" -m pip install --upgrade pip --disable-pip-version-check", python_venv);
    if (executar(linha, raiz, TRUE) != 0)
        falhar(L"Não foi possível atualizar o pip. Confira a conexão com a internet.");
    swprintf(linha, LIMITE, L"\"%ls\" -m pip install -r \"%ls\\requirements.txt\" --disable-pip-version-check", python_venv, raiz);
    if (executar(linha, raiz, TRUE) != 0)
        falhar(L"Não foi possível instalar as dependências do Python. Confira a conexão com a internet.");
    if (!existe(L".venv\\Scripts\\pythonw.exe"))
        falhar(L"O ambiente .venv está incompleto. Apague a pasta .venv e abra o Nexo.exe de novo.");
    gravar(L".venv\\nexo-python.txt", assinatura);
}

static void preparar_interface(void)
{
    wchar_t pasta[LIMITE];
    wchar_t npm[LIMITE];
    char assinatura[17];
    etapa(L"Compilando a interface");
    if (!SearchPathW(NULL, L"npm.cmd", NULL, LIMITE, npm, NULL))
        falhar(L"Node.js não encontrado.\nInstale o Node.js 22 em https://nodejs.org e abra o Nexo.exe de novo.");
    montar(pasta, L"frontend");
    if (executar(L"cmd.exe /d /c npm.cmd ci --no-audit --no-fund", pasta, TRUE) != 0)
        falhar(L"Não foi possível instalar as dependências da interface. Confira a conexão com a internet.");
    if (executar(L"cmd.exe /d /c npm.cmd run build", pasta, TRUE) != 0 || !existe(L"frontend\\dist\\index.html"))
        falhar(L"Não foi possível compilar a interface.");
    assinatura_interface(assinatura);
    gravar(L"frontend\\dist\\.nexo-interface", assinatura);
}

static int iniciar(void)
{
    wchar_t registro[LIMITE];
    wchar_t linha[LIMITE];
    SECURITY_ATTRIBUTES herdavel = {sizeof(herdavel), NULL, TRUE};
    STARTUPINFOW inicio;
    PROCESS_INFORMATION processo;
    DWORD codigo = 0;
    HANDLE erros;
    montar(registro, L".venv\\nexo-inicio.log");
    erros = CreateFileW(registro, GENERIC_WRITE, FILE_SHARE_READ | FILE_SHARE_WRITE | FILE_SHARE_DELETE, &herdavel,
                        CREATE_ALWAYS, FILE_ATTRIBUTE_NORMAL, NULL);
    ZeroMemory(&inicio, sizeof(inicio));
    inicio.cb = sizeof(inicio);
    if (erros != INVALID_HANDLE_VALUE) {
        inicio.dwFlags = STARTF_USESTDHANDLES;
        inicio.hStdError = erros;
    }
    swprintf(linha, LIMITE, L"\"%ls\" -m nexo", pythonw_venv);
    if (!CreateProcessW(NULL, linha, NULL, NULL, erros != INVALID_HANDLE_VALUE, 0, NULL, raiz, &inicio, &processo)) {
        codigo = GetLastError();
        if (erros != INVALID_HANDLE_VALUE)
            CloseHandle(erros);
        avisar(L"Não foi possível abrir o Nexo (erro %lu).", codigo);
        return 1;
    }
    if (erros != INVALID_HANDLE_VALUE)
        CloseHandle(erros);
    if (WaitForSingleObject(processo.hProcess, 15000) == WAIT_OBJECT_0) {
        GetExitCodeProcess(processo.hProcess, &codigo);
        if (codigo != 0)
            avisar(L"O Nexo fechou ao abrir (código %lu).\n\nDetalhes em:\n%ls\n%%LOCALAPPDATA%%\\Nexo\\logs\\nexo.log",
                   codigo, registro);
    }
    CloseHandle(processo.hThread);
    CloseHandle(processo.hProcess);
    return codigo == 0 ? 0 : 1;
}

int WINAPI wWinMain(HINSTANCE instancia, HINSTANCE anterior, PWSTR argumentos, int exibicao)
{
    char python[17];
    char interface[17];
    wchar_t *barra;
    BOOL precisa_python;
    BOOL precisa_interface;
    (void)instancia;
    (void)anterior;
    (void)argumentos;
    (void)exibicao;
    if (!GetModuleFileNameW(NULL, raiz, LIMITE) || !(barra = wcsrchr(raiz, L'\\')))
        return 1;
    *barra = L'\0';
    SetCurrentDirectoryW(raiz);
    if (!existe(L"nexo\\__main__.py") || !existe(L"requirements.txt") || !existe(L"frontend\\package.json")) {
        avisar(L"Deixe o Nexo.exe na pasta raiz do projeto, junto do requirements.txt e das pastas nexo e frontend.");
        return 1;
    }
    montar(python_venv, L".venv\\Scripts\\python.exe");
    montar(pythonw_venv, L".venv\\Scripts\\pythonw.exe");
    assinatura_python(python);
    assinatura_interface(interface);
    precisa_python = !existe(L".venv\\Scripts\\pythonw.exe") || !confere(L".venv\\nexo-python.txt", python);
    precisa_interface = !existe(L"frontend\\dist\\index.html") || !confere(L"frontend\\dist\\.nexo-interface", interface);
    if (precisa_python || precisa_interface) {
        abrir_console();
        escrever(L"Nexo: preparando o aplicativo nesta pasta.\n"
                 L"Isso acontece na primeira vez e depois de atualizações. Não feche esta janela.\n");
        if (precisa_python)
            preparar_python(python);
        if (precisa_interface)
            preparar_interface();
        escrever(L"\nPronto. Abrindo o Nexo...\n");
        Sleep(1200);
        fechar_console();
    }
    return iniciar();
}
