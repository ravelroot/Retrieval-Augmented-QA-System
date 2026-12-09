#ifndef UNICODE
#define UNICODE
#endif
#ifndef _UNICODE
#define _UNICODE
#endif
#ifndef _WIN32_WINNT
#define _WIN32_WINNT 0x0A00
#endif
#ifndef WINVER
#define WINVER 0x0A00
#endif
#define WIN32_LEAN_AND_MEAN
#define COBJMACROS
#include <windows.h>
#include <dwmapi.h>
#include <shellapi.h>
#include <shlobj.h>
#include <shobjidl.h>
#include <stdarg.h>
#include <stdio.h>
#include <string.h>
#include <wchar.h>

#define TITULO L"Nexo"
#define CLASSE L"NexoInstalacao"
#define LIMITE 4096
#define CAMINHO_LONGO 32768
#define FNV_INICIO 14695981039346656037ULL
#define FNV_PRIMO 1099511628211ULL
#define WM_ESTADO (WM_APP + 1)
#define RELOGIO 1
#define ENCERRAR 2
#define LARGURA 600
#define ALTURA 476
#define MARGEM 40
#define ESTILO (WS_OVERLAPPED | WS_CAPTION | WS_SYSMENU | WS_MINIMIZEBOX)
#define URL_PYTHON L"https://www.python.org/downloads/windows/"
#define URL_NODE L"https://nodejs.org/pt-br/download"
#define APLICATIVO L"Ravelroot.Nexo"
#define DESCRICAO L"Agentes de IA que respondem com os seus documentos"

enum { ETAPA_AMBIENTE, ETAPA_PYTHON, ETAPA_INTERFACE, ETAPA_ABRIR, ETAPAS };
enum { PENDENTE, ATIVA, FEITA, PULADA, FALHOU };
enum { RODANDO, PRONTO, ERRO, CANCELANDO };
enum { NADA, BAIXAR_PYTHON, BAIXAR_NODE };
enum { BOTAO_DETALHES = 1, BOTAO_CANCELAR, BOTAO_FECHAR, BOTAO_REPETIR, BOTAO_BAIXAR };

typedef struct {
    float X;
    float Y;
} PontoF;

typedef struct {
    UINT32 versao;
    void *depuracao;
    BOOL sem_thread;
    BOOL sem_codecs;
} EntradaGdiplus;

int WINAPI GdiplusStartup(ULONG_PTR *token, const EntradaGdiplus *entrada, void *saida);
void WINAPI GdiplusShutdown(ULONG_PTR token);
int WINAPI GdipCreateFromHDC(HDC dc, void **grafico);
int WINAPI GdipDeleteGraphics(void *grafico);
int WINAPI GdipSetSmoothingMode(void *grafico, int modo);
int WINAPI GdipSetPixelOffsetMode(void *grafico, int modo);
int WINAPI GdipCreateSolidFill(DWORD cor, void **pincel);
int WINAPI GdipDeleteBrush(void *pincel);
int WINAPI GdipCreatePen1(DWORD cor, float largura, int unidade, void **caneta);
int WINAPI GdipDeletePen(void *caneta);
int WINAPI GdipSetPenLineCap197819(void *caneta, int inicio, int fim, int traco);
int WINAPI GdipSetPenLineJoin(void *caneta, int juncao);
int WINAPI GdipFillEllipse(void *grafico, void *pincel, float x, float y, float l, float a);
int WINAPI GdipDrawEllipse(void *grafico, void *caneta, float x, float y, float l, float a);
int WINAPI GdipDrawArc(void *grafico, void *caneta, float x, float y, float l, float a, float inicio, float giro);
int WINAPI GdipDrawLines(void *grafico, void *caneta, const PontoF *pontos, int total);
int WINAPI GdipFillPolygon(void *grafico, void *pincel, const PontoF *pontos, int total, int preenchimento);
int WINAPI GdipCreatePath(int preenchimento, void **caminho);
int WINAPI GdipDeletePath(void *caminho);
int WINAPI GdipAddPathArc(void *caminho, float x, float y, float l, float a, float inicio, float giro);
int WINAPI GdipClosePathFigure(void *caminho);
int WINAPI GdipFillPath(void *grafico, void *pincel, void *caminho);
int WINAPI GdipDrawPath(void *grafico, void *caneta, void *caminho);

typedef struct {
    COLORREF fundo;
    COLORREF texto;
    COLORREF suave;
    COLORREF trilho;
    COLORREF erro;
    COLORREF realce;
} Paleta;

typedef struct {
    RECT area;
    int id;
    BOOL primario;
    const wchar_t *texto;
} Botao;

typedef struct {
    int etapa[ETAPAS];
    DWORD inicio[ETAPAS];
    DWORD duracao[ETAPAS];
    LONG linhas;
    int fase;
    int acao;
    DWORD comeco;
    DWORD fim;
    wchar_t detalhe[512];
    wchar_t erro[512];
} Estado;

static const Paleta CLARO = {RGB(0xF5, 0xF4, 0xF4), RGB(0x00, 0x00, 0x00), RGB(0x5C, 0x5A, 0x5A), RGB(0xE3, 0xE1, 0xE0),
                             RGB(0xC4, 0x27, 0x1B), RGB(0xEA, 0xE8, 0xE7)};
static const Paleta ESCURO = {RGB(0x08, 0x08, 0x08), RGB(0xF5, 0xF4, 0xF4), RGB(0xA8, 0xA5, 0xA4), RGB(0x26, 0x25, 0x25),
                              RGB(0xE8, 0x9A, 0x87), RGB(0x1A, 0x19, 0x19)};
static const wchar_t *NOMES[ETAPAS] = {L"Ambiente Python", L"Dependências do Python", L"Interface", L"Abrir o Nexo"};
static const float PESOS[ETAPAS] = {10.0f, 60.0f, 25.0f, 5.0f};
static const float RITMOS[ETAPAS] = {4.0f, 120.0f, 40.0f, 1.0f};
static const float MARCA_N[] = {18.0f, 16.0f, 37.035f, 16.0f, 64.0f, 77.634f, 64.0f, 16.0f, 82.0f, 16.0f, 82.0f, 84.0f,
                                62.965f, 84.0f, 36.0f, 22.366f, 36.0f, 84.0f, 18.0f, 84.0f};
static const struct {
    const wchar_t *de;
    const wchar_t *para;
    BOOL inteiro;
} TRADUCOES[] = {
    {L"Collecting ", L"Buscando ", FALSE},
    {L"Downloading ", L"Baixando ", FALSE},
    {L"Using cached ", L"Do cache: ", FALSE},
    {L"Requirement already satisfied: ", L"Já instalado: ", FALSE},
    {L"Building wheel for ", L"Compilando ", FALSE},
    {L"Installing collected packages", L"Instalando os pacotes no .venv. É a etapa mais demorada.", TRUE},
    {L"Successfully installed", L"Pacotes do Python instalados.", TRUE},
    {L"Attempting uninstall", L"Atualizando um pacote já instalado.", TRUE},
};

static wchar_t raiz[LIMITE];
static wchar_t python_venv[LIMITE];
static wchar_t pythonw_venv[LIMITE];
static wchar_t registro_inicio[LIMITE];
static wchar_t registro_instalacao[LIMITE];
static unsigned char bloco[65536];
static wchar_t caminho_sistema[CAMINHO_LONGO];
static wchar_t caminho_usuario[CAMINHO_LONGO];
static wchar_t caminho_juntos[2 * CAMINHO_LONGO];
static wchar_t caminho_expandido[2 * CAMINHO_LONGO];

static CRITICAL_SECTION trava;
static Estado estado;
static volatile LONG cancelar;
static HANDLE trabalho = NULL;
static HANDLE trabalhador = NULL;
static HANDLE arquivo_registro = INVALID_HANDLE_VALUE;
static PROCESS_INFORMATION nexo;
static BOOL nexo_aberto = FALSE;
static BOOL primeira_vez = FALSE;

static HWND janela = NULL;
static UINT dpi = 96;
static Paleta cores;
static BOOL escuro = FALSE;
static HFONT fonte_titulo, fonte_texto, fonte_forte, fonte_pequena, fonte_botao;
static Botao botoes[3];
static int total_botoes = 0;
static int botao_sobre = -1;
static int botao_pressionado = -1;
static BOOL rastreando = FALSE;
static float progresso_visto = 0.0f;
static ULONG_PTR gdiplus = 0;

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
    MessageBoxW(janela, texto, TITULO, MB_OK | MB_ICONWARNING | MB_SETFOREGROUND);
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

static BOOL precisa_python(const char *assinatura)
{
    return !existe(L".venv\\Scripts\\pythonw.exe") || !confere(L".venv\\nexo-python.txt", assinatura);
}

static BOOL precisa_interface(const char *assinatura)
{
    return !existe(L"frontend\\dist\\index.html") || !confere(L"frontend\\dist\\.nexo-interface", assinatura);
}

static void duracao(wchar_t *saida, size_t tamanho, DWORD ms)
{
    DWORD segundos = ms / 1000;
    if (segundos < 60)
        swprintf(saida, tamanho, L"%lu s", segundos);
    else
        swprintf(saida, tamanho, L"%lu min %02lu s", segundos / 60, segundos % 60);
}

static void pasta_registros(wchar_t *destino)
{
    wchar_t base[LIMITE];
    if (GetEnvironmentVariableW(L"LOCALAPPDATA", base, LIMITE)) {
        swprintf(destino, LIMITE, L"%ls\\Nexo", base);
        CreateDirectoryW(destino, NULL);
        wcscat(destino, L"\\logs");
        if (CreateDirectoryW(destino, NULL) || GetLastError() == ERROR_ALREADY_EXISTS)
            return;
    }
    GetTempPathW(LIMITE, destino);
    destino[wcslen(destino) - 1] = L'\0';
}

static void registrar_bytes(const void *dados, DWORD tamanho)
{
    DWORD escritos;
    if (arquivo_registro != INVALID_HANDLE_VALUE)
        WriteFile(arquivo_registro, dados, tamanho, &escritos, NULL);
}

static void registrar(const wchar_t *formato, ...)
{
    wchar_t texto[LIMITE];
    char utf8[LIMITE * 3];
    int tamanho;
    va_list argumentos;
    va_start(argumentos, formato);
    vswprintf(texto, LIMITE, formato, argumentos);
    va_end(argumentos);
    tamanho = WideCharToMultiByte(CP_UTF8, 0, texto, -1, utf8, sizeof(utf8), NULL, NULL);
    if (tamanho > 1)
        registrar_bytes(utf8, (DWORD)(tamanho - 1));
}

static void abrir_registro(BOOL novo)
{
    wchar_t pasta[LIMITE];
    SYSTEMTIME agora;
    if (arquivo_registro != INVALID_HANDLE_VALUE)
        CloseHandle(arquivo_registro);
    pasta_registros(pasta);
    swprintf(registro_instalacao, LIMITE, L"%ls\\instalacao.log", pasta);
    arquivo_registro = CreateFileW(registro_instalacao, FILE_APPEND_DATA, FILE_SHARE_READ | FILE_SHARE_WRITE, NULL,
                                   novo ? CREATE_ALWAYS : OPEN_ALWAYS, FILE_ATTRIBUTE_NORMAL, NULL);
    if (novo)
        registrar_bytes("\xEF\xBB\xBF", 3);
    GetLocalTime(&agora);
    registrar(L"Nexo · preparação em %02u/%02u/%04u %02u:%02u:%02u\r\nPasta: %ls\r\n", agora.wDay, agora.wMonth,
              agora.wYear, agora.wHour, agora.wMinute, agora.wSecond, raiz);
}

static void avisar_janela(void)
{
    if (janela)
        PostMessageW(janela, WM_ESTADO, 0, 0);
}

static void detalhar(const wchar_t *formato, ...)
{
    wchar_t texto[512];
    va_list argumentos;
    va_start(argumentos, formato);
    vswprintf(texto, 512, formato, argumentos);
    va_end(argumentos);
    EnterCriticalSection(&trava);
    wcsncpy(estado.detalhe, texto, 511);
    estado.detalhe[511] = L'\0';
    LeaveCriticalSection(&trava);
}

static void limpar_ansi(wchar_t *texto)
{
    wchar_t *saida = texto;
    for (wchar_t *c = texto; *c; c++) {
        if (*c == 0x1B && c[1] == L'[') {
            c += 2;
            while (*c && !(*c >= 0x40 && *c <= 0x7E))
                c++;
            if (!*c)
                break;
            continue;
        }
        *saida++ = *c;
    }
    *saida = L'\0';
}

static void tratar_linha(const char *texto)
{
    wchar_t largo[2048];
    wchar_t humano[2048];
    wchar_t *inicio = largo;
    if (MultiByteToWideChar(CP_UTF8, MB_ERR_INVALID_CHARS, texto, -1, largo, 2048) <= 0 &&
        MultiByteToWideChar(CP_ACP, 0, texto, -1, largo, 2048) <= 0)
        return;
    limpar_ansi(largo);
    while (*inicio == L' ' || *inicio == L'\t')
        inicio++;
    if (!*inicio)
        return;
    wcsncpy(humano, inicio, 2047);
    humano[2047] = L'\0';
    for (size_t i = 0; i < sizeof(TRADUCOES) / sizeof(TRADUCOES[0]); i++) {
        size_t tamanho = wcslen(TRADUCOES[i].de);
        if (!wcsncmp(inicio, TRADUCOES[i].de, tamanho)) {
            if (TRADUCOES[i].inteiro)
                swprintf(humano, 2048, L"%ls", TRADUCOES[i].para);
            else
                swprintf(humano, 2048, L"%ls%ls", TRADUCOES[i].para, inicio + tamanho);
            break;
        }
    }
    EnterCriticalSection(&trava);
    wcsncpy(estado.detalhe, humano, 511);
    estado.detalhe[511] = L'\0';
    estado.linhas++;
    LeaveCriticalSection(&trava);
}

static void ler(HANDLE leitura)
{
    static char lido[4096];
    static char linha[2048];
    size_t usado = 0;
    DWORD quantidade;
    while (ReadFile(leitura, lido, sizeof(lido), &quantidade, NULL) && quantidade > 0) {
        registrar_bytes(lido, quantidade);
        for (DWORD i = 0; i < quantidade; i++) {
            char c = lido[i];
            if (c == '\n' || c == '\r') {
                if (usado) {
                    linha[usado] = '\0';
                    tratar_linha(linha);
                    usado = 0;
                }
            } else if (usado < sizeof(linha) - 1) {
                linha[usado++] = c;
            }
        }
    }
    if (usado) {
        linha[usado] = '\0';
        tratar_linha(linha);
    }
}

static BOOL cancelado(void)
{
    return InterlockedCompareExchange(&cancelar, 0, 0) != 0;
}

static DWORD rodar(const wchar_t *comando, const wchar_t *pasta)
{
    wchar_t linha[LIMITE];
    SECURITY_ATTRIBUTES herdavel = {sizeof(herdavel), NULL, TRUE};
    STARTUPINFOW inicio;
    PROCESS_INFORMATION processo;
    HANDLE leitura, escrita, nulo;
    DWORD codigo = (DWORD)-1;
    if (cancelado())
        return codigo;
    registrar(L"\r\n> %ls\r\n", comando);
    if (!CreatePipe(&leitura, &escrita, &herdavel, 0))
        return codigo;
    SetHandleInformation(leitura, HANDLE_FLAG_INHERIT, 0);
    nulo = CreateFileW(L"NUL", GENERIC_READ, FILE_SHARE_READ | FILE_SHARE_WRITE, &herdavel, OPEN_EXISTING, 0, NULL);
    wcsncpy(linha, comando, LIMITE - 1);
    linha[LIMITE - 1] = L'\0';
    ZeroMemory(&inicio, sizeof(inicio));
    inicio.cb = sizeof(inicio);
    inicio.dwFlags = STARTF_USESTDHANDLES;
    inicio.hStdInput = nulo;
    inicio.hStdOutput = escrita;
    inicio.hStdError = escrita;
    if (!CreateProcessW(NULL, linha, NULL, NULL, TRUE, CREATE_NO_WINDOW | CREATE_SUSPENDED, NULL, pasta, &inicio, &processo)) {
        registrar(L"Não foi possível iniciar o comando (erro %lu).\r\n", GetLastError());
        CloseHandle(leitura);
        CloseHandle(escrita);
        if (nulo != INVALID_HANDLE_VALUE)
            CloseHandle(nulo);
        return codigo;
    }
    if (trabalho)
        AssignProcessToJobObject(trabalho, processo.hProcess);
    ResumeThread(processo.hThread);
    CloseHandle(escrita);
    if (nulo != INVALID_HANDLE_VALUE)
        CloseHandle(nulo);
    ler(leitura);
    CloseHandle(leitura);
    WaitForSingleObject(processo.hProcess, INFINITE);
    GetExitCodeProcess(processo.hProcess, &codigo);
    CloseHandle(processo.hThread);
    CloseHandle(processo.hProcess);
    registrar(L"\r\n[código de saída %lu]\r\n", codigo);
    return cancelado() ? (DWORD)-1 : codigo;
}

static void comecar(int etapa, const wchar_t *detalhe)
{
    EnterCriticalSection(&trava);
    estado.etapa[etapa] = ATIVA;
    estado.inicio[etapa] = GetTickCount();
    estado.linhas = 0;
    wcsncpy(estado.detalhe, detalhe, 511);
    estado.detalhe[511] = L'\0';
    LeaveCriticalSection(&trava);
    avisar_janela();
}

static void terminar(int etapa)
{
    EnterCriticalSection(&trava);
    estado.etapa[etapa] = FEITA;
    estado.duracao[etapa] = GetTickCount() - estado.inicio[etapa];
    LeaveCriticalSection(&trava);
    avisar_janela();
}

static BOOL falhar(int etapa, int acao, const wchar_t *texto)
{
    if (cancelado())
        return FALSE;
    registrar(L"\r\n%ls\r\n", texto);
    EnterCriticalSection(&trava);
    estado.etapa[etapa] = FALHOU;
    estado.duracao[etapa] = GetTickCount() - estado.inicio[etapa];
    estado.fase = ERRO;
    estado.acao = acao;
    estado.fim = GetTickCount();
    wcsncpy(estado.erro, texto, 511);
    estado.erro[511] = L'\0';
    LeaveCriticalSection(&trava);
    avisar_janela();
    return FALSE;
}

static BOOL localizar_python(wchar_t *escolhido)
{
    static const wchar_t *candidatos[] = {L"py -3.12", L"py -3.13", L"py -3.11", L"python"};
    wchar_t linha[LIMITE];
    for (size_t i = 0; i < sizeof(candidatos) / sizeof(candidatos[0]); i++) {
        swprintf(linha, LIMITE,
                 L"%ls -c \"import sys; sys.exit(0 if sys.version_info >= (3, 11) and sys.maxsize > 2**32 else 1)\"",
                 candidatos[i]);
        if (rodar(linha, raiz) == 0) {
            wcscpy(escolhido, candidatos[i]);
            return TRUE;
        }
    }
    return FALSE;
}

static BOOL criar_ambiente(void)
{
    wchar_t base[32];
    wchar_t linha[LIMITE];
    comecar(ETAPA_AMBIENTE, L"Procurando o Python 3.11 ou mais recente");
    if (!localizar_python(base))
        return falhar(ETAPA_AMBIENTE, BAIXAR_PYTHON, L"O Nexo precisa do Python 3.11 ou mais recente, de 64 bits. Instale o "
                                                     L"Python 3.12 e clique em Tentar de novo.");
    detalhar(L"Criando o ambiente .venv com %ls", base);
    swprintf(linha, LIMITE, L"%ls -m venv \"%ls\\.venv\"", base, raiz);
    if (rodar(linha, raiz) != 0 || !existe(L".venv\\Scripts\\python.exe"))
        return falhar(ETAPA_AMBIENTE, NADA, L"Não foi possível criar o ambiente .venv. Veja os detalhes e tente de novo.");
    terminar(ETAPA_AMBIENTE);
    return TRUE;
}

static BOOL instalar_python(const char *assinatura)
{
    wchar_t linha[LIMITE];
    comecar(ETAPA_PYTHON, L"Atualizando o pip");
    swprintf(linha, LIMITE, L"\"%ls\" -m pip install --upgrade pip --disable-pip-version-check --no-input --progress-bar off",
             python_venv);
    if (rodar(linha, raiz) != 0)
        return falhar(ETAPA_PYTHON, NADA, L"Não foi possível atualizar o pip. Confira a conexão com a internet e tente de "
                                          L"novo.");
    detalhar(L"Lendo a lista de dependências");
    swprintf(linha, LIMITE, L"\"%ls\" -m pip install -r \"%ls\\requirements.txt\" --disable-pip-version-check --no-input "
                            L"--progress-bar off", python_venv, raiz);
    if (rodar(linha, raiz) != 0)
        return falhar(ETAPA_PYTHON, NADA, L"Não foi possível instalar as dependências do Python. Confira a conexão com a "
                                          L"internet e tente de novo.");
    if (!existe(L".venv\\Scripts\\pythonw.exe"))
        return falhar(ETAPA_PYTHON, NADA, L"O ambiente .venv ficou incompleto. Apague a pasta .venv e tente de novo.");
    gravar(L".venv\\nexo-python.txt", assinatura);
    terminar(ETAPA_PYTHON);
    return TRUE;
}

static BOOL compilar_interface(void)
{
    wchar_t pasta[LIMITE];
    wchar_t npm[LIMITE];
    char assinatura[17];
    comecar(ETAPA_INTERFACE, L"Procurando o Node.js");
    if (!SearchPathW(NULL, L"npm.cmd", NULL, LIMITE, npm, NULL))
        return falhar(ETAPA_INTERFACE, BAIXAR_NODE, L"O Nexo precisa do Node.js 20.19 ou mais recente para montar a "
                                                    L"interface. Instale o Node.js 22 e clique em Tentar de novo.");
    montar(pasta, L"frontend");
    detalhar(L"Instalando as dependências da interface");
    if (rodar(L"cmd.exe /d /c npm.cmd ci --no-audit --no-fund", pasta) != 0)
        return falhar(ETAPA_INTERFACE, NADA, L"Não foi possível instalar as dependências da interface. Confira a conexão "
                                             L"com a internet e tente de novo.");
    detalhar(L"Compilando a interface");
    if (rodar(L"cmd.exe /d /c npm.cmd run build", pasta) != 0 || !existe(L"frontend\\dist\\index.html"))
        return falhar(ETAPA_INTERFACE, NADA, L"Não foi possível compilar a interface. Veja os detalhes e tente de novo.");
    assinatura_interface(assinatura);
    gravar(L"frontend\\dist\\.nexo-interface", assinatura);
    terminar(ETAPA_INTERFACE);
    return TRUE;
}

static DWORD WINAPI trabalhar(LPVOID parametro)
{
    char python[17];
    char visual[17];
    BOOL ambiente, dependencias, tela;
    abrir_registro(parametro == NULL);
    assinatura_python(python);
    assinatura_interface(visual);
    ambiente = existe(L".venv\\Scripts\\python.exe");
    dependencias = precisa_python(python);
    tela = precisa_interface(visual);
    EnterCriticalSection(&trava);
    ZeroMemory(&estado, sizeof(estado));
    estado.etapa[ETAPA_AMBIENTE] = ambiente ? PULADA : PENDENTE;
    estado.etapa[ETAPA_PYTHON] = dependencias ? PENDENTE : PULADA;
    estado.etapa[ETAPA_INTERFACE] = tela ? PENDENTE : PULADA;
    estado.etapa[ETAPA_ABRIR] = PENDENTE;
    estado.fase = RODANDO;
    estado.comeco = GetTickCount();
    wcscpy(estado.detalhe, L"Preparando");
    LeaveCriticalSection(&trava);
    avisar_janela();
    if (!ambiente && !criar_ambiente())
        return 0;
    if (dependencias && !instalar_python(python))
        return 0;
    if (tela && !compilar_interface())
        return 0;
    if (cancelado())
        return 0;
    EnterCriticalSection(&trava);
    estado.etapa[ETAPA_ABRIR] = ATIVA;
    estado.inicio[ETAPA_ABRIR] = GetTickCount();
    estado.fase = PRONTO;
    estado.fim = GetTickCount();
    wcscpy(estado.detalhe, L"Abrindo o Nexo");
    LeaveCriticalSection(&trava);
    registrar(L"\r\nPreparação concluída.\r\n");
    avisar_janela();
    return 0;
}

static void atualizar_caminho(void)
{
    DWORD tamanho = sizeof(caminho_sistema);
    DWORD tipos = RRF_RT_REG_SZ | RRF_RT_REG_EXPAND_SZ | RRF_NOEXPAND;
    caminho_sistema[0] = caminho_usuario[0] = L'\0';
    RegGetValueW(HKEY_LOCAL_MACHINE, L"SYSTEM\\CurrentControlSet\\Control\\Session Manager\\Environment", L"Path", tipos,
                 NULL, caminho_sistema, &tamanho);
    tamanho = sizeof(caminho_usuario);
    RegGetValueW(HKEY_CURRENT_USER, L"Environment", L"Path", tipos, NULL, caminho_usuario, &tamanho);
    if (!caminho_sistema[0] && !caminho_usuario[0])
        return;
    swprintf(caminho_juntos, 2 * CAMINHO_LONGO, L"%ls;%ls", caminho_sistema, caminho_usuario);
    if (ExpandEnvironmentStringsW(caminho_juntos, caminho_expandido, 2 * CAMINHO_LONGO))
        SetEnvironmentVariableW(L"PATH", caminho_expandido);
}

static void iniciar_trabalho(BOOL repetir)
{
    if (trabalhador) {
        WaitForSingleObject(trabalhador, INFINITE);
        CloseHandle(trabalhador);
    }
    if (repetir)
        atualizar_caminho();
    InterlockedExchange(&cancelar, 0);
    progresso_visto = 0.0f;
    EnterCriticalSection(&trava);
    estado.fase = RODANDO;
    estado.comeco = GetTickCount();
    LeaveCriticalSection(&trava);
    trabalhador = CreateThread(NULL, 0, trabalhar, repetir ? (LPVOID)1 : NULL, 0, NULL);
    if (janela)
        SetTimer(janela, RELOGIO, 33, NULL);
}

static BOOL lancar(PROCESS_INFORMATION *processo)
{
    wchar_t linha[LIMITE];
    SECURITY_ATTRIBUTES herdavel = {sizeof(herdavel), NULL, TRUE};
    STARTUPINFOW inicio;
    HANDLE erros;
    BOOL criado;
    erros = CreateFileW(registro_inicio, GENERIC_WRITE, FILE_SHARE_READ | FILE_SHARE_WRITE | FILE_SHARE_DELETE, &herdavel,
                        CREATE_ALWAYS, FILE_ATTRIBUTE_NORMAL, NULL);
    ZeroMemory(&inicio, sizeof(inicio));
    inicio.cb = sizeof(inicio);
    if (erros != INVALID_HANDLE_VALUE) {
        inicio.dwFlags = STARTF_USESTDHANDLES;
        inicio.hStdError = erros;
    }
    swprintf(linha, LIMITE, L"\"%ls\" -m nexo", pythonw_venv);
    criado = CreateProcessW(NULL, linha, NULL, NULL, erros != INVALID_HANDLE_VALUE, 0, NULL, raiz, &inicio, processo);
    if (!criado)
        avisar(L"Não foi possível abrir o Nexo (erro %lu).", GetLastError());
    if (erros != INVALID_HANDLE_VALUE)
        CloseHandle(erros);
    return criado;
}

static int vigiar(PROCESS_INFORMATION *processo, DWORD espera)
{
    DWORD codigo = 0;
    if (WaitForSingleObject(processo->hProcess, espera) == WAIT_OBJECT_0) {
        GetExitCodeProcess(processo->hProcess, &codigo);
        if (codigo != 0)
            avisar(L"O Nexo fechou ao abrir (código %lu).\n\nDetalhes em:\n%ls\n%%LOCALAPPDATA%%\\Nexo\\logs\\nexo.log",
                   codigo, registro_inicio);
    }
    CloseHandle(processo->hThread);
    CloseHandle(processo->hProcess);
    return codigo == 0 ? 0 : 1;
}

static int px(float valor)
{
    return (int)(valor * (float)dpi / 96.0f + 0.5f);
}

static float pf(float valor)
{
    return valor * (float)dpi / 96.0f;
}

static DWORD argb(COLORREF cor)
{
    return 0xFF000000u | ((DWORD)GetRValue(cor) << 16) | ((DWORD)GetGValue(cor) << 8) | (DWORD)GetBValue(cor);
}

static BOOL tema_escuro(void)
{
    wchar_t caminho[LIMITE];
    char texto[512] = {0};
    DWORD lidos = 0;
    DWORD valor = 1;
    DWORD tamanho = sizeof(valor);
    HANDLE arquivo;
    if (GetEnvironmentVariableW(L"LOCALAPPDATA", caminho, LIMITE)) {
        wcscat(caminho, L"\\Nexo\\janela.json");
        arquivo = CreateFileW(caminho, GENERIC_READ, FILE_SHARE_READ | FILE_SHARE_WRITE, NULL, OPEN_EXISTING, 0, NULL);
        if (arquivo != INVALID_HANDLE_VALUE) {
            ReadFile(arquivo, texto, sizeof(texto) - 1, &lidos, NULL);
            CloseHandle(arquivo);
            if (strstr(texto, "\"dark\""))
                return TRUE;
            if (strstr(texto, "\"light\""))
                return FALSE;
        }
    }
    if (RegGetValueW(HKEY_CURRENT_USER, L"Software\\Microsoft\\Windows\\CurrentVersion\\Themes\\Personalize",
                     L"AppsUseLightTheme", RRF_RT_REG_DWORD, NULL, &valor, &tamanho) == ERROR_SUCCESS)
        return valor == 0;
    return FALSE;
}

static HFONT criar_fonte(int altura, int peso, const wchar_t *nome)
{
    wchar_t face[LF_FACESIZE];
    HDC dc = GetDC(NULL);
    HFONT fonte = CreateFontW(-px((float)altura), 0, 0, 0, peso, FALSE, FALSE, FALSE, DEFAULT_CHARSET, OUT_TT_PRECIS,
                              CLIP_DEFAULT_PRECIS, CLEARTYPE_QUALITY, DEFAULT_PITCH | FF_SWISS, nome);
    HGDIOBJ antes = SelectObject(dc, fonte);
    GetTextFaceW(dc, LF_FACESIZE, face);
    SelectObject(dc, antes);
    ReleaseDC(NULL, dc);
    if (!_wcsicmp(face, nome))
        return fonte;
    DeleteObject(fonte);
    return CreateFontW(-px((float)altura), 0, 0, 0, peso, FALSE, FALSE, FALSE, DEFAULT_CHARSET, OUT_TT_PRECIS,
                       CLIP_DEFAULT_PRECIS, CLEARTYPE_QUALITY, DEFAULT_PITCH | FF_SWISS, L"Segoe UI");
}

static void apagar_fontes(void)
{
    HFONT fontes[] = {fonte_titulo, fonte_texto, fonte_forte, fonte_pequena, fonte_botao};
    for (size_t i = 0; i < sizeof(fontes) / sizeof(fontes[0]); i++)
        if (fontes[i])
            DeleteObject(fontes[i]);
}

static void criar_fontes(void)
{
    apagar_fontes();
    fonte_titulo = criar_fonte(24, FW_SEMIBOLD, L"Segoe UI Variable Display");
    fonte_texto = criar_fonte(15, FW_NORMAL, L"Segoe UI Variable Text");
    fonte_forte = criar_fonte(15, FW_SEMIBOLD, L"Segoe UI Variable Text");
    fonte_pequena = criar_fonte(13, FW_NORMAL, L"Segoe UI Variable Text");
    fonte_botao = criar_fonte(14, FW_SEMIBOLD, L"Segoe UI Variable Text");
}

static void aplicar_tema(void)
{
    BOOL ativo = escuro;
    COLORREF fundo = cores.fundo;
    COLORREF texto = cores.texto;
    DwmSetWindowAttribute(janela, 20, &ativo, sizeof(ativo));
    DwmSetWindowAttribute(janela, 35, &fundo, sizeof(fundo));
    DwmSetWindowAttribute(janela, 36, &texto, sizeof(texto));
}

static void tamanho_janela(UINT escala, int *largura, int *altura)
{
    RECT area = {0, 0, MulDiv(LARGURA, (int)escala, 96), MulDiv(ALTURA, (int)escala, 96)};
    AdjustWindowRectExForDpi(&area, ESTILO, FALSE, 0, escala);
    *largura = area.right - area.left;
    *altura = area.bottom - area.top;
}

static void *arredondado(float x, float y, float largura, float altura, float raio)
{
    void *caminho = NULL;
    float d = raio * 2.0f;
    GdipCreatePath(0, &caminho);
    GdipAddPathArc(caminho, x, y, d, d, 180.0f, 90.0f);
    GdipAddPathArc(caminho, x + largura - d, y, d, d, 270.0f, 90.0f);
    GdipAddPathArc(caminho, x + largura - d, y + altura - d, d, d, 0.0f, 90.0f);
    GdipAddPathArc(caminho, x, y + altura - d, d, d, 90.0f, 90.0f);
    GdipClosePathFigure(caminho);
    return caminho;
}

static void preencher(void *grafico, void *caminho, COLORREF cor)
{
    void *pincel = NULL;
    GdipCreateSolidFill(argb(cor), &pincel);
    GdipFillPath(grafico, pincel, caminho);
    GdipDeleteBrush(pincel);
}

static void *caneta(COLORREF cor, float largura)
{
    void *resultado = NULL;
    GdipCreatePen1(argb(cor), largura, 2, &resultado);
    GdipSetPenLineCap197819(resultado, 2, 2, 0);
    GdipSetPenLineJoin(resultado, 2);
    return resultado;
}

static void desenhar_marca(void *grafico, float x, float y, float lado)
{
    PontoF pontos[10];
    void *caminho = arredondado(x, y, lado, lado, lado * 0.12f);
    void *borda = caneta(RGB(0x2B, 0x2A, 0x2A), pf(1.0f));
    void *pincel = NULL;
    preencher(grafico, caminho, RGB(0, 0, 0));
    GdipDrawPath(grafico, borda, caminho);
    GdipDeletePen(borda);
    GdipDeletePath(caminho);
    for (int i = 0; i < 10; i++) {
        pontos[i].X = x + (20.6f + 0.588f * MARCA_N[2 * i]) * lado / 100.0f;
        pontos[i].Y = y + (20.6f + 0.588f * MARCA_N[2 * i + 1]) * lado / 100.0f;
    }
    GdipCreateSolidFill(0xFFFFFFFFu, &pincel);
    GdipFillPolygon(grafico, pincel, pontos, 10, 0);
    GdipDeleteBrush(pincel);
}

static void desenhar_marcador(void *grafico, int situacao, float cx, float cy, float raio, DWORD tique)
{
    void *pincel = NULL;
    void *traco;
    PontoF pontos[3];
    if (situacao == PENDENTE || situacao == ATIVA) {
        traco = caneta(cores.trilho, pf(situacao == ATIVA ? 2.0f : 1.5f));
        GdipDrawEllipse(grafico, traco, cx - raio, cy - raio, raio * 2.0f, raio * 2.0f);
        GdipDeletePen(traco);
        if (situacao == ATIVA) {
            traco = caneta(cores.texto, pf(2.0f));
            GdipDrawArc(grafico, traco, cx - raio, cy - raio, raio * 2.0f, raio * 2.0f, (float)(tique % 1000) * 0.36f, 100.0f);
            GdipDeletePen(traco);
        }
        return;
    }
    GdipCreateSolidFill(argb(situacao == FALHOU ? cores.erro : situacao == PULADA ? cores.trilho : cores.texto), &pincel);
    GdipFillEllipse(grafico, pincel, cx - raio, cy - raio, raio * 2.0f, raio * 2.0f);
    GdipDeleteBrush(pincel);
    traco = caneta(situacao == PULADA ? cores.suave : cores.fundo, pf(1.8f));
    if (situacao == FALHOU) {
        pontos[0].X = cx - raio * 0.36f;
        pontos[0].Y = cy - raio * 0.36f;
        pontos[1].X = cx + raio * 0.36f;
        pontos[1].Y = cy + raio * 0.36f;
        GdipDrawLines(grafico, traco, pontos, 2);
        pontos[0].Y = cy + raio * 0.36f;
        pontos[1].Y = cy - raio * 0.36f;
        GdipDrawLines(grafico, traco, pontos, 2);
    } else {
        pontos[0].X = cx - raio * 0.42f;
        pontos[0].Y = cy + raio * 0.02f;
        pontos[1].X = cx - raio * 0.12f;
        pontos[1].Y = cy + raio * 0.32f;
        pontos[2].X = cx + raio * 0.44f;
        pontos[2].Y = cy - raio * 0.30f;
        GdipDrawLines(grafico, traco, pontos, 3);
    }
    GdipDeletePen(traco);
}

static float alvo(const Estado *visto)
{
    float total = 0.0f;
    if (visto->fase == PRONTO)
        return 1.0f;
    for (int i = 0; i < ETAPAS; i++) {
        if (visto->etapa[i] == FEITA || visto->etapa[i] == PULADA)
            total += PESOS[i];
        else if (visto->etapa[i] == ATIVA)
            total += PESOS[i] * (float)visto->linhas / ((float)visto->linhas + RITMOS[i]);
    }
    return total / 100.0f;
}

static void montar_botoes(HDC dc, const Estado *visto)
{
    const wchar_t *textos[3];
    int ids[3];
    BOOL primarios[3] = {FALSE, FALSE, FALSE};
    int direita = px(LARGURA - MARGEM);
    SIZE medida;
    total_botoes = 0;
    if (visto->fase == RODANDO) {
        textos[0] = L"Ver detalhes";
        ids[0] = BOTAO_DETALHES;
        textos[1] = L"Cancelar";
        ids[1] = BOTAO_CANCELAR;
        total_botoes = 2;
    } else if (visto->fase == ERRO) {
        textos[0] = L"Ver detalhes";
        ids[0] = BOTAO_DETALHES;
        if (visto->acao != NADA) {
            textos[1] = L"Tentar de novo";
            ids[1] = BOTAO_REPETIR;
            textos[2] = visto->acao == BAIXAR_PYTHON ? L"Baixar o Python" : L"Baixar o Node.js";
            ids[2] = BOTAO_BAIXAR;
        } else {
            textos[1] = L"Fechar";
            ids[1] = BOTAO_FECHAR;
            textos[2] = L"Tentar de novo";
            ids[2] = BOTAO_REPETIR;
        }
        primarios[2] = TRUE;
        total_botoes = 3;
    }
    SelectObject(dc, fonte_botao);
    for (int i = total_botoes - 1; i >= 0; i--) {
        GetTextExtentPoint32W(dc, textos[i], (int)wcslen(textos[i]), &medida);
        botoes[i].area.right = direita;
        botoes[i].area.left = direita - medida.cx - px(32.0f);
        botoes[i].area.top = px(ALTURA - 64);
        botoes[i].area.bottom = px(ALTURA - 32);
        botoes[i].id = ids[i];
        botoes[i].primario = primarios[i];
        botoes[i].texto = textos[i];
        direita = botoes[i].area.left - px(8.0f);
    }
    if (botao_sobre >= total_botoes)
        botao_sobre = -1;
}

static void escrever(HDC dc, HFONT fonte, COLORREF cor, const wchar_t *texto, int esquerda, int topo, int direita, int base,
                     UINT formato)
{
    RECT area = {esquerda, topo, direita, base};
    SelectObject(dc, fonte);
    SetTextColor(dc, cor);
    DrawTextW(dc, texto, -1, &area, formato | DT_NOPREFIX);
}

static void pintar(HDC destino, const RECT *cliente)
{
    Estado visto;
    HDC dc = CreateCompatibleDC(destino);
    HBITMAP imagem = CreateCompatibleBitmap(destino, cliente->right, cliente->bottom);
    HGDIOBJ antiga = SelectObject(dc, imagem);
    HBRUSH fundo = CreateSolidBrush(cores.fundo);
    HGDIOBJ fonte_antiga = SelectObject(dc, fonte_texto);
    void *grafico = NULL;
    DWORD agora = GetTickCount();
    const wchar_t *titulo;
    const wchar_t *subtitulo;
    wchar_t tempo[64];
    wchar_t direita[64];
    float barra_x = pf(MARGEM), barra_y = pf(356.0f), barra_l = pf(LARGURA - 2 * MARGEM), barra_a = pf(4.0f);
    float valor;
    EnterCriticalSection(&trava);
    visto = estado;
    LeaveCriticalSection(&trava);
    progresso_visto += (alvo(&visto) - progresso_visto) * 0.12f;
    if (visto.fase == PRONTO && progresso_visto > 0.995f)
        progresso_visto = 1.0f;
    FillRect(dc, cliente, fundo);
    DeleteObject(fundo);
    SetBkMode(dc, TRANSPARENT);
    montar_botoes(dc, &visto);
    GdipCreateFromHDC(dc, &grafico);
    GdipSetSmoothingMode(grafico, 4);
    GdipSetPixelOffsetMode(grafico, 4);
    desenhar_marca(grafico, pf(MARGEM), pf(36.0f), pf(44.0f));
    for (int i = 0; i < ETAPAS; i++)
        desenhar_marcador(grafico, visto.etapa[i], pf(MARGEM + 9.0f), pf(200.0f + 36.0f * (float)i + 18.0f), pf(9.0f), agora);
    {
        void *trilho = arredondado(barra_x, barra_y, barra_l, barra_a, barra_a / 2.0f);
        preencher(grafico, trilho, cores.trilho);
        GdipDeletePath(trilho);
        valor = progresso_visto < 0.0f ? 0.0f : progresso_visto > 1.0f ? 1.0f : progresso_visto;
        if (valor * barra_l >= barra_a) {
            void *cheio = arredondado(barra_x, barra_y, valor * barra_l, barra_a, barra_a / 2.0f);
            preencher(grafico, cheio, visto.fase == ERRO ? cores.erro : cores.texto);
            GdipDeletePath(cheio);
        }
    }
    for (int i = 0; i < total_botoes; i++) {
        RECT *area = &botoes[i].area;
        void *forma = arredondado((float)area->left + 0.5f, (float)area->top + 0.5f, (float)(area->right - area->left) - 1.0f,
                                  (float)(area->bottom - area->top) - 1.0f, pf(6.0f));
        if (botoes[i].primario) {
            preencher(grafico, forma, cores.texto);
        } else {
            void *borda = caneta(cores.trilho, pf(1.0f));
            if (i == botao_sobre)
                preencher(grafico, forma, cores.realce);
            GdipDrawPath(grafico, borda, forma);
            GdipDeletePen(borda);
        }
        GdipDeletePath(forma);
    }
    GdipDeleteGraphics(grafico);
    if (visto.fase == ERRO) {
        titulo = L"Não foi possível concluir";
        subtitulo = visto.erro;
    } else if (visto.fase == PRONTO) {
        titulo = L"Tudo pronto";
        subtitulo = L"Abrindo o Nexo. Nas próximas vezes, ele abre direto.";
    } else if (visto.fase == CANCELANDO) {
        titulo = L"Cancelando";
        subtitulo = L"Parando os processos. O que já foi baixado fica guardado para a próxima vez.";
    } else if (primeira_vez) {
        titulo = L"Instalando o Nexo";
        subtitulo = L"Na primeira vez, o Nexo prepara o Python e a interface nesta pasta. Leva alguns minutos e não precisa "
                    L"de nada seu.";
    } else {
        titulo = L"Atualizando o Nexo";
        subtitulo = L"O projeto mudou desde a última abertura. O Nexo prepara só o que for preciso e abre em seguida.";
    }
    escrever(dc, fonte_titulo, visto.fase == ERRO ? cores.erro : cores.texto, titulo, px(MARGEM), px(96.0f),
             px(LARGURA - MARGEM), px(132.0f), DT_SINGLELINE | DT_VCENTER);
    escrever(dc, fonte_texto, visto.fase == ERRO ? cores.texto : cores.suave, subtitulo, px(MARGEM), px(136.0f),
             px(LARGURA - MARGEM), px(184.0f), DT_WORDBREAK | DT_END_ELLIPSIS);
    for (int i = 0; i < ETAPAS; i++) {
        int topo = px(200.0f + 36.0f * (float)i);
        int base = px(236.0f + 36.0f * (float)i);
        int situacao = visto.etapa[i];
        COLORREF cor = situacao == PENDENTE ? cores.suave : situacao == FALHOU ? cores.erro : cores.texto;
        direita[0] = L'\0';
        if (situacao == FEITA && i != ETAPA_ABRIR)
            duracao(direita, 64, visto.duracao[i]);
        else if (situacao == ATIVA && i != ETAPA_ABRIR)
            duracao(direita, 64, agora - visto.inicio[i]);
        else if (situacao == PULADA)
            wcscpy(direita, L"já pronto");
        else if (situacao == FALHOU)
            wcscpy(direita, L"falhou");
        escrever(dc, situacao == ATIVA ? fonte_forte : fonte_texto, cor, NOMES[i], px(MARGEM + 32.0f), topo,
                 px(LARGURA - MARGEM - 120.0f), base, DT_SINGLELINE | DT_VCENTER | DT_END_ELLIPSIS);
        escrever(dc, fonte_pequena, situacao == FALHOU ? cores.erro : cores.suave, direita, px(LARGURA - MARGEM - 120.0f), topo,
                 px(LARGURA - MARGEM), base, DT_SINGLELINE | DT_VCENTER | DT_RIGHT);
    }
    duracao(tempo, 64, (visto.fase == RODANDO || visto.fase == CANCELANDO ? agora : visto.fim) - visto.comeco);
    escrever(dc, fonte_pequena, cores.suave,
             visto.fase == ERRO ? L"O registro completo está em Ver detalhes." : visto.detalhe, px(MARGEM), px(370.0f),
             px(LARGURA - MARGEM - 110.0f), px(392.0f), DT_SINGLELINE | DT_VCENTER | DT_END_ELLIPSIS);
    escrever(dc, fonte_pequena, cores.suave, tempo, px(LARGURA - MARGEM - 110.0f), px(370.0f), px(LARGURA - MARGEM),
             px(392.0f), DT_SINGLELINE | DT_VCENTER | DT_RIGHT);
    for (int i = 0; i < total_botoes; i++) {
        RECT *area = &botoes[i].area;
        escrever(dc, fonte_botao, botoes[i].primario ? cores.fundo : cores.texto, botoes[i].texto, area->left, area->top,
                 area->right, area->bottom, DT_SINGLELINE | DT_VCENTER | DT_CENTER);
    }
    BitBlt(destino, 0, 0, cliente->right, cliente->bottom, dc, 0, 0, SRCCOPY);
    SelectObject(dc, fonte_antiga);
    SelectObject(dc, antiga);
    DeleteObject(imagem);
    DeleteDC(dc);
}

static int botao_em(int x, int y)
{
    POINT ponto = {x, y};
    for (int i = 0; i < total_botoes; i++)
        if (PtInRect(&botoes[i].area, ponto))
            return i;
    return -1;
}

static int fase_atual(void)
{
    int fase;
    EnterCriticalSection(&trava);
    fase = estado.fase;
    LeaveCriticalSection(&trava);
    return fase;
}

static void abrir_detalhes(void)
{
    wchar_t parametros[LIMITE];
    swprintf(parametros, LIMITE, L"\"%ls\"", registro_instalacao);
    ShellExecuteW(janela, L"open", L"notepad.exe", parametros, NULL, SW_SHOWNORMAL);
}

static void pedir_fechamento(void)
{
    if (fase_atual() != RODANDO) {
        DestroyWindow(janela);
        return;
    }
    if (MessageBoxW(janela, L"Cancelar a instalação? O que já foi baixado fica guardado para a próxima vez.", TITULO,
                    MB_YESNO | MB_ICONQUESTION | MB_DEFBUTTON2) != IDYES)
        return;
    InterlockedExchange(&cancelar, 1);
    EnterCriticalSection(&trava);
    estado.fase = CANCELANDO;
    LeaveCriticalSection(&trava);
    InvalidateRect(janela, NULL, FALSE);
    UpdateWindow(janela);
    if (trabalho)
        TerminateJobObject(trabalho, 1);
    if (trabalhador)
        WaitForSingleObject(trabalhador, 10000);
    registrar(L"\r\nInstalação cancelada.\r\n");
    DestroyWindow(janela);
}

static void acionar(int id)
{
    int acao;
    switch (id) {
    case BOTAO_DETALHES:
        abrir_detalhes();
        break;
    case BOTAO_CANCELAR:
        pedir_fechamento();
        break;
    case BOTAO_FECHAR:
        DestroyWindow(janela);
        break;
    case BOTAO_REPETIR:
        iniciar_trabalho(TRUE);
        InvalidateRect(janela, NULL, FALSE);
        break;
    case BOTAO_BAIXAR:
        EnterCriticalSection(&trava);
        acao = estado.acao;
        LeaveCriticalSection(&trava);
        ShellExecuteW(janela, L"open", acao == BAIXAR_PYTHON ? URL_PYTHON : URL_NODE, NULL, NULL, SW_SHOWNORMAL);
        break;
    default:
        break;
    }
}

static void quando_mudar(void)
{
    int fase = fase_atual();
    if (fase == PRONTO && !nexo_aberto) {
        nexo_aberto = lancar(&nexo);
        EnterCriticalSection(&trava);
        estado.etapa[ETAPA_ABRIR] = nexo_aberto ? FEITA : FALHOU;
        if (!nexo_aberto) {
            estado.fase = ERRO;
            estado.acao = NADA;
            wcscpy(estado.erro, L"Tudo foi preparado, mas o Nexo não abriu. Veja os detalhes e tente de novo.");
        }
        LeaveCriticalSection(&trava);
        if (nexo_aberto)
            SetTimer(janela, ENCERRAR, 1600, NULL);
    }
    if (fase == ERRO)
        MessageBeep(MB_ICONWARNING);
    InvalidateRect(janela, NULL, FALSE);
}

static LRESULT CALLBACK procedimento(HWND alvo_janela, UINT mensagem, WPARAM w, LPARAM l)
{
    switch (mensagem) {
    case WM_ESTADO:
        quando_mudar();
        return 0;
    case WM_TIMER:
        if (w == ENCERRAR) {
            KillTimer(alvo_janela, ENCERRAR);
            DestroyWindow(alvo_janela);
            return 0;
        }
        if (fase_atual() == ERRO && progresso_visto >= alvo(&estado) - 0.002f)
            KillTimer(alvo_janela, RELOGIO);
        InvalidateRect(alvo_janela, NULL, FALSE);
        return 0;
    case WM_ERASEBKGND:
        return 1;
    case WM_PAINT: {
        PAINTSTRUCT pintura;
        RECT cliente;
        HDC dc = BeginPaint(alvo_janela, &pintura);
        GetClientRect(alvo_janela, &cliente);
        pintar(dc, &cliente);
        EndPaint(alvo_janela, &pintura);
        return 0;
    }
    case WM_MOUSEMOVE: {
        int sobre = botao_em((short)LOWORD(l), (short)HIWORD(l));
        if (!rastreando) {
            TRACKMOUSEEVENT rastro = {sizeof(rastro), TME_LEAVE, alvo_janela, 0};
            rastreando = TrackMouseEvent(&rastro);
        }
        if (sobre != botao_sobre) {
            botao_sobre = sobre;
            InvalidateRect(alvo_janela, NULL, FALSE);
        }
        return 0;
    }
    case WM_MOUSELEAVE:
        rastreando = FALSE;
        if (botao_sobre != -1) {
            botao_sobre = -1;
            InvalidateRect(alvo_janela, NULL, FALSE);
        }
        return 0;
    case WM_SETCURSOR:
        if (LOWORD(l) == HTCLIENT && botao_sobre >= 0) {
            SetCursor(LoadCursorW(NULL, IDC_HAND));
            return TRUE;
        }
        break;
    case WM_LBUTTONDOWN:
        botao_pressionado = botao_em((short)LOWORD(l), (short)HIWORD(l));
        if (botao_pressionado >= 0)
            SetCapture(alvo_janela);
        return 0;
    case WM_LBUTTONUP: {
        int solto = botao_em((short)LOWORD(l), (short)HIWORD(l));
        int pressionado = botao_pressionado;
        botao_pressionado = -1;
        ReleaseCapture();
        if (pressionado >= 0 && pressionado == solto)
            acionar(botoes[pressionado].id);
        return 0;
    }
    case WM_KEYDOWN:
        if (w == VK_ESCAPE) {
            SendMessageW(alvo_janela, WM_CLOSE, 0, 0);
            return 0;
        }
        if (w == VK_RETURN && fase_atual() == ERRO && total_botoes > 0) {
            acionar(botoes[total_botoes - 1].id);
            return 0;
        }
        break;
    case WM_DPICHANGED: {
        RECT *sugerido = (RECT *)l;
        int largura, altura;
        dpi = HIWORD(w);
        criar_fontes();
        tamanho_janela(dpi, &largura, &altura);
        SetWindowPos(alvo_janela, NULL, sugerido->left, sugerido->top, largura, altura, SWP_NOZORDER | SWP_NOACTIVATE);
        InvalidateRect(alvo_janela, NULL, FALSE);
        return 0;
    }
    case WM_SETTINGCHANGE:
        if (l && !wcscmp((const wchar_t *)l, L"ImmersiveColorSet")) {
            escuro = tema_escuro();
            cores = escuro ? ESCURO : CLARO;
            aplicar_tema();
            InvalidateRect(alvo_janela, NULL, FALSE);
        }
        break;
    case WM_CLOSE:
        pedir_fechamento();
        return 0;
    case WM_DESTROY:
        KillTimer(alvo_janela, RELOGIO);
        PostQuitMessage(0);
        return 0;
    default:
        break;
    }
    return DefWindowProcW(alvo_janela, mensagem, w, l);
}

static BOOL abrir_janela(HINSTANCE instancia)
{
    WNDCLASSEXW classe;
    POINT cursor;
    MONITORINFO monitor;
    int largura, altura;
    ZeroMemory(&classe, sizeof(classe));
    classe.cbSize = sizeof(classe);
    classe.style = CS_HREDRAW | CS_VREDRAW;
    classe.lpfnWndProc = procedimento;
    classe.hInstance = instancia;
    classe.hIcon = (HICON)LoadImageW(instancia, MAKEINTRESOURCEW(1), IMAGE_ICON, GetSystemMetrics(SM_CXICON),
                                     GetSystemMetrics(SM_CYICON), 0);
    classe.hIconSm = (HICON)LoadImageW(instancia, MAKEINTRESOURCEW(1), IMAGE_ICON, GetSystemMetrics(SM_CXSMICON),
                                       GetSystemMetrics(SM_CYSMICON), 0);
    classe.hCursor = LoadCursorW(NULL, IDC_ARROW);
    classe.lpszClassName = CLASSE;
    if (!RegisterClassExW(&classe))
        return FALSE;
    GetCursorPos(&cursor);
    janela = CreateWindowExW(0, CLASSE, TITULO, ESTILO, cursor.x, cursor.y, 100, 100, NULL, NULL, instancia, NULL);
    if (!janela)
        return FALSE;
    dpi = GetDpiForWindow(janela);
    if (!dpi)
        dpi = 96;
    escuro = tema_escuro();
    cores = escuro ? ESCURO : CLARO;
    criar_fontes();
    aplicar_tema();
    tamanho_janela(dpi, &largura, &altura);
    monitor.cbSize = sizeof(monitor);
    GetMonitorInfoW(MonitorFromPoint(cursor, MONITOR_DEFAULTTONEAREST), &monitor);
    SetWindowPos(janela, NULL, monitor.rcWork.left + (monitor.rcWork.right - monitor.rcWork.left - largura) / 2,
                 monitor.rcWork.top + (monitor.rcWork.bottom - monitor.rcWork.top - altura) / 2, largura, altura,
                 SWP_NOZORDER | SWP_NOACTIVATE);
    ShowWindow(janela, SW_SHOWNORMAL);
    UpdateWindow(janela);
    SetForegroundWindow(janela);
    return TRUE;
}

static const PROPERTYKEY CHAVE_APLICATIVO = {{0x9F4C2855, 0x9F79, 0x4B39, {0xA8, 0xD0, 0xE1, 0xD4, 0x2D, 0xE1, 0xD5, 0xF3}}, 5};

static BOOL atalho_valido(const wchar_t *destino)
{
    wchar_t alvo[LIMITE];
    IShellLinkW *atalho = NULL;
    IPersistFile *arquivo = NULL;
    BOOL valido = FALSE;
    if (GetFileAttributesW(destino) == INVALID_FILE_ATTRIBUTES)
        return FALSE;
    if (FAILED(CoCreateInstance(&CLSID_ShellLink, NULL, CLSCTX_INPROC_SERVER, &IID_IShellLinkW, (void **)&atalho)))
        return TRUE;
    if (SUCCEEDED(IShellLinkW_QueryInterface(atalho, &IID_IPersistFile, (void **)&arquivo))) {
        if (SUCCEEDED(IPersistFile_Load(arquivo, destino, STGM_READ)) &&
            IShellLinkW_GetPath(atalho, alvo, LIMITE, NULL, 0) == S_OK)
            valido = GetFileAttributesW(alvo) != INVALID_FILE_ATTRIBUTES;
        IPersistFile_Release(arquivo);
    }
    IShellLinkW_Release(atalho);
    return valido;
}

static void gravar_atalho(const wchar_t *destino, const wchar_t *executavel)
{
    IShellLinkW *atalho = NULL;
    IPersistFile *arquivo = NULL;
    IPropertyStore *propriedades = NULL;
    PROPVARIANT valor;
    if (FAILED(CoCreateInstance(&CLSID_ShellLink, NULL, CLSCTX_INPROC_SERVER, &IID_IShellLinkW, (void **)&atalho)))
        return;
    IShellLinkW_SetPath(atalho, executavel);
    IShellLinkW_SetWorkingDirectory(atalho, raiz);
    IShellLinkW_SetIconLocation(atalho, executavel, 0);
    IShellLinkW_SetDescription(atalho, DESCRICAO);
    if (SUCCEEDED(IShellLinkW_QueryInterface(atalho, &IID_IPropertyStore, (void **)&propriedades))) {
        PropVariantInit(&valor);
        valor.vt = VT_LPWSTR;
        valor.pwszVal = (LPWSTR)APLICATIVO;
        if (SUCCEEDED(IPropertyStore_SetValue(propriedades, &CHAVE_APLICATIVO, &valor)))
            IPropertyStore_Commit(propriedades);
        IPropertyStore_Release(propriedades);
    }
    if (SUCCEEDED(IShellLinkW_QueryInterface(atalho, &IID_IPersistFile, (void **)&arquivo))) {
        if (SUCCEEDED(IPersistFile_Save(arquivo, destino, TRUE)))
            SHChangeNotify(SHCNE_CREATE, SHCNF_PATHW | SHCNF_FLUSHNOWAIT, destino, NULL);
        IPersistFile_Release(arquivo);
    }
    IShellLinkW_Release(atalho);
}

static void registrar_no_menu(void)
{
    wchar_t executavel[LIMITE];
    wchar_t destino[LIMITE];
    PWSTR programas = NULL;
    if (!GetModuleFileNameW(NULL, executavel, LIMITE))
        return;
    if (FAILED(SHGetKnownFolderPath(&FOLDERID_Programs, KF_FLAG_CREATE, NULL, &programas)))
        return;
    swprintf(destino, LIMITE, L"%ls\\%ls.lnk", programas, TITULO);
    CoTaskMemFree(programas);
    if (FAILED(CoInitializeEx(NULL, COINIT_APARTMENTTHREADED | COINIT_DISABLE_OLE1DDE)))
        return;
    if (!atalho_valido(destino))
        gravar_atalho(destino, executavel);
    CoUninitialize();
}

static HANDLE criar_trabalho(void)
{
    JOBOBJECT_EXTENDED_LIMIT_INFORMATION limites;
    HANDLE resultado = CreateJobObjectW(NULL, NULL);
    if (!resultado)
        return NULL;
    ZeroMemory(&limites, sizeof(limites));
    limites.BasicLimitInformation.LimitFlags = JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE;
    SetInformationJobObject(resultado, JobObjectExtendedLimitInformation, &limites, sizeof(limites));
    return resultado;
}

int WINAPI wWinMain(HINSTANCE instancia, HINSTANCE anterior, PWSTR argumentos, int exibicao)
{
    char python[17];
    char visual[17];
    wchar_t *barra;
    EntradaGdiplus entrada = {1, NULL, FALSE, FALSE};
    MSG mensagem;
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
    montar(registro_inicio, L".venv\\nexo-inicio.log");
    SetEnvironmentVariableW(L"PYTHONIOENCODING", L"utf-8");
    SetEnvironmentVariableW(L"NO_COLOR", L"1");
    SetEnvironmentVariableW(L"npm_config_color", L"false");
    registrar_no_menu();
    assinatura_python(python);
    assinatura_interface(visual);
    if (!precisa_python(python) && !precisa_interface(visual)) {
        if (!lancar(&nexo))
            return 1;
        return vigiar(&nexo, 15000);
    }
    InitializeCriticalSection(&trava);
    primeira_vez = !existe(L".venv\\Scripts\\python.exe");
    trabalho = criar_trabalho();
    GdiplusStartup(&gdiplus, &entrada, NULL);
    if (!abrir_janela(instancia)) {
        avisar(L"Não foi possível abrir a janela de instalação.");
        return 1;
    }
    iniciar_trabalho(FALSE);
    while (GetMessageW(&mensagem, NULL, 0, 0) > 0) {
        TranslateMessage(&mensagem);
        DispatchMessageW(&mensagem);
    }
    janela = NULL;
    if (trabalhador) {
        WaitForSingleObject(trabalhador, 10000);
        CloseHandle(trabalhador);
    }
    if (trabalho)
        CloseHandle(trabalho);
    if (arquivo_registro != INVALID_HANDLE_VALUE)
        CloseHandle(arquivo_registro);
    apagar_fontes();
    GdiplusShutdown(gdiplus);
    return nexo_aberto ? vigiar(&nexo, 13000) : 1;
}
