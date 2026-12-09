from __future__ import annotations

import re
import threading
import unicodedata
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from functools import lru_cache

import snowballstemmer

TOKEN = re.compile(r"\d+(?:[.,:/-]\d+)*|[a-z]+")
LAUGH = re.compile(r"(k{2,}|(ha){2,}h?|(he){2,}h?|(rs){2,}|(hu){2,}|kk+)")
ELONGATED = re.compile(r"([a-z])\1{2,}")

STOPWORDS = frozenset("""
a o as os um uma uns umas de do da dos das d e em no na nos nas num numa por pelo pela pelos pelas para pra pro pras pros
p com sem que q se ao aos ou mas nem ja tambem tb so ainda entao isso isto esse essa esses essas este esta estes estas
aquele aquela aquilo ele ela eles elas eu tu voce voces vc vcs nos me mim te ti lhe lhes meu minha meus minhas teu tua seu
sua seus suas nosso nossa dele dela deles delas comigo contigo conosco
e eh ser sou somos sao era eram foi foram sera seria estar esta estou estamos estao estava estavam estive esteve ta to tou
tava tavam ter tem tenho temos tinha tinham teve tive terei teria haver ha havia houve fazer faz faco fazem fiz fez feito
fazendo poder pode posso podem podemos poderia consigo consegue conseguir dar da dou dao dei deu ir vai vou vamos vao ia
fui querer quero queria queremos quer qro kero saber sei sabe sabia gostaria gostar precisar preciso
o que oque oq qual quais quanto quanta quantos quantas como onde quando quem porque porq pq por que qnd qdo qto qnto qts
cade kd
acontece acontecer aconteceu ficar fica fico fiquei ficou colocar coloca coloco usar uso usa tirar tiro tira pegar pego ver
vejo achar acho deixar deixa botar mexer mexo entender entendi vem vir veio resolver resolve possivel sempre vez vezes
depois antes la gente pessoal galera algum alguma tipo cada
nao n sim s ok ne neh ai la aqui ali agora hoje entao assim tipo meio bem mal muito muita muitos muitas mt mto pouco
mais menos todo toda todos todas tudo td algo alguem algum alguma alguns algumas nada nenhum nenhuma ninguem outro outra outros
coisa coisas negocio parada treco bagulho cara mano amigo amiga moco moca senhor senhora sr sra favor pfv pfvr pls plz
oi ola opa ei eai obrigado obrigada obg vlw valeu blz beleza bom boa tchau duvida duvidas pergunta
ajuda ajudar explica explicar diz dizer fala falar informar informa informacao forma formas modo modos meio meios opcao
opcoes mostra mostrar ensina ensinar manda mandar sai levo trago trazer diferenca diferencas comparar comparacao versus vs
significa significado hm hmm hum humm uhum aham ah ahn eh
quiser quisesse queira queiram serve servem servir serviria resumo resume resuma resumir simplifica simplificar
indica indicaria indique indicar recomenda recomendaria recomende recomendar sugere sugeriria sugira sugerir
the of and to in is are for on with by an be this that it as at from or what how do does can
""".split())

QUESTION = frozenset("quanto quanta quantos quantas qual quais como onde quando quem porque prazo".split())
COMPARE = re.compile(r"\b(diferenca|diferencas|diferente|comparar|compara|comparacao|versus|vs)\b|"
                     r"\bentre (o|a|os|as)?\s*\w+ e (o|a|os|as)?\s*\w+|"
                     r"\b(melhor|pior)\b.{0,60}\bou\b|\bou\b.{0,60}\b(melhor|pior)\b")
RECOMMEND = re.compile(r"\b(melhor|melhores|indica|indicaria|indique|recomenda|recomendaria|recomende|recomendacao|"
                       r"sugere|sugeriria|sugira|sugestao|devo (usar|escolher|aprender|comecar)|vale a pena|"
                       r"qual (usar|escolher)|o ideal|mais indicad[oa]s?)\b")
LISTS = re.compile(r"\b(qua(l|is) (sao|seriam|existem|tem)|quais (os|as)|liste|listar|lista de|cite|citar|enumere|"
                   r"principais|tipos de|exemplos de)\b")
DEFINE = re.compile(r"^(o que|oq|oque|que) (e|sao|seria|significa)\b|^(define|defina|conceito de|significado de)\b")
PURPOSE = re.compile(r"\b(pra|para) (que|q) (serve|servem|e usad[oa]s?)\b|\bquando (usar|utilizar)\b|"
                     r"\bpor que usar\b")
NUMBER_ASK = re.compile(r"\b(quanto|quanta|quantos|quantas|qual (o|a) (valor|preco|prazo|numero|telefone|horario)|"
                        r"que horas|quando|prazo|tempo|preco|valor|numero|telefone|horario)\b")
HOW_ASK = re.compile(r"\b(como|passo|passos|procedimento|o que (eu )?faco|que (eu )?faco|oq (eu )?faco|como faz|"
                     r"como que|o que fazer)\b")
CALCULATION = re.compile(r"\b(total|totais|ao todo|no total|somar|soma|somando|somados?|somadas?|por ano|ao ano|anual|"
                         r"anuais|calcul\w*|multiplic\w*|divid\w* por|quanto (fica|sai|da|pago|vou pagar|gasto|vou gastar) "
                         r"(no total|ao todo|por ano|ao ano|com|somando|junto))\b")
MULTI = re.compile(r"\S\s+(e|tambem|alem disso|mais)\s+(qual|quais|quanto|quanta|quantos|quantas|como|quando|onde|"
                   r"quem|por que|porque|o que)\b")
YES_NO = re.compile(r"^(posso|pode|da pra|tem|existe|aceita|funciona|cobra|cobram|precisa|e possivel|consigo|vai|"
                    r"vao|inclui|abre|abrem|atende|atendem)\b")

SLANG = {
    "poo": "poo orientacao objetos", "oop": "poo orientacao objetos",
    "vc": "voce", "vcs": "voces", "voceis": "voces", "q": "que", "oq": "o que", "oque": "o que", "pq": "porque",
    "porq": "porque", "tb": "tambem", "tbm": "tambem", "tbem": "tambem", "qnd": "quando", "qdo": "quando",
    "qndo": "quando", "qto": "quanto", "qnto": "quanto", "qt": "quanto", "qta": "quanta", "qts": "quantos",
    "qtos": "quantos", "qtas": "quantas", "qntos": "quantos", "qntas": "quantas", "td": "tudo", "tds": "todos",
    "hj": "hoje", "amnh": "amanha", "msm": "mesmo", "mt": "muito", "mto": "muito", "mts": "muitos", "mta": "muita",
    "naum": "nao", "nn": "nao", "pfv": "por favor", "pfvr": "por favor", "dps": "depois", "dpois": "depois",
    "agr": "agora", "aq": "aqui", "aki": "aqui", "cel": "celular", "celu": "celular", "zap": "whatsapp",
    "zapzap": "whatsapp", "wpp": "whatsapp", "whats": "whatsapp", "wts": "whatsapp", "whatsap": "whatsapp",
    "watsapp": "whatsapp", "watsap": "whatsapp", "net": "internet", "msg": "mensagem", "msgs": "mensagens",
    "tel": "telefone", "fone": "telefone", "num": "numero", "info": "informacao", "infos": "informacoes",
    "kd": "cade", "ngm": "ninguem", "nd": "nada", "tou": "estou", "tah": "esta", "tao": "estao", "vdd": "verdade",
    "qq": "qualquer", "qlq": "qualquer", "qlqr": "qualquer", "qqr": "qualquer", "add": "adicionar",
    "config": "configuracao", "configs": "configuracoes", "qro": "quero", "kero": "quero", "axo": "acho",
    "tava": "estava", "tavam": "estavam", "tamo": "estamos", "fds": "fim de semana", "sab": "sabado",
    "dom": "domingo", "hr": "hora", "hrs": "horas", "min": "minutos", "obs": "observacao", "nf": "nota fiscal",
    "nfe": "nota fiscal", "wiifi": "wifi", "wify": "wifi", "wfi": "wifi", "insta": "instagram",
    "face": "facebook", "mail": "email", "imeil": "email", "ctz": "certeza", "flw": "falou", "brigado": "obrigado",
    "ent": "entao", "entt": "entao", "nois": "nos", "noix": "nos", "mermo": "mesmo", "memo": "mesmo",
    "pr": "para", "c": "com", "cmg": "comigo", "ctg": "contigo", "sla": "sei la", "mds": "", "pqp": "", "aff": "",
    "afe": "", "eita": "", "uai": "", "oxe": "", "vixe": "", "poxa": "", "puts": "", "dnv": "de novo",
    "denovo": "de novo", "nunk": "nunca", "nda": "nada", "qm": "quem", "app": "aplicativo", "apk": "aplicativo",
    "tbt": "", "plmds": "", "ue": "", "hein": "", "ein": "", "vt": "vale transporte", "vr": "vale refeicao",
    "va": "vale alimentacao", "ctps": "carteira de trabalho", "fgts": "fgts",
    "inss": "inss", "dr": "doutor", "dra": "doutora", "sus": "sus", "ubs": "posto de saude", "upa": "pronto socorro",
    "cond": "condominio", "apto": "apartamento", "ap": "apartamento", "aptos": "apartamentos", "prof": "professor",
    "profa": "professora", "facul": "faculdade", "fac": "faculdade", "escola": "escola", "boletim": "notas",
    "ce": "voce", "oce": "voce", "pila": "reais", "pilas": "reais", "conto": "reais", "contos": "reais",
    "busao": "onibus", "buzao": "onibus", "trampo": "trabalho", "trampar": "trabalhar", "pc": "computador",
    "note": "notebook", "amn": "amanha", "tmb": "tambem", "vlr": "valor", "pgto": "pagamento", "pagto": "pagamento",
    "mensa": "mensalidade", "matri": "matricula", "rematri": "rematricula", "facu": "faculdade", "sor": "professor",
    "sora": "professora", "oxente": "", "bah": "", "tche": "", "visse": "", "egua": "", "affs": "", "caraca": "",
    "putz": "", "sdds": "saudade", "obg": "obrigado", "blz": "beleza",
}

SOCIAL: dict[str, tuple[str, ...]] = {
    "greeting": ("oi", "oie", "ola", "opa", "hey", "hi", "hello", "alo", "salve", "e ai", "eai", "eae", "ae", "ei", "iae",
                 "iai", "fala", "fala ai", "fala tu", "coe", "cole", "qual e", "quale", "saudacoes", "bom dia", "bdia",
                 "boa tarde", "boa noite", "boa madrugada", "boa tardinha", "boa noitinha", "boa", "bem vindo", "bem vinda",
                 "hola", "buenos dias", "buenas tardes", "buenas noches", "buenas", "good morning"),
    "status": ("tudo bem", "tudo bom", "tudo certo", "tudo joia", "tudo tranquilo", "tudo otimo", "tudo em paz", "tudo blz",
               "tudo beleza", "tudo bao", "tudo em cima", "tudo nos conformes", "tudo suave", "tudo de boa", "tudo na paz",
               "td bem", "td bom", "td certo", "td blz", "td joia", "tdb", "na paz", "bao"),
    "courtesy": ("como vai", "como vai voce", "como vai vc", "como vc vai", "como voce vai", "como ce vai", "como vc ta",
                 "como voce ta", "como ce ta", "como vc esta", "como voce esta", "como esta", "como estao", "como estamos",
                 "como estas", "como vao as coisas", "como anda", "como andam as coisas", "como foi seu dia",
                 "como foi o seu dia", "voce esta bem", "voce ta bem", "vc esta bem", "vc ta bem", "ce ta bem",
                 "ta tudo bem", "esta tudo bem", "ta tudo certo", "tudo bem com voce", "tudo bem com vc", "tudo bem contigo",
                 "tudo certo contigo", "tudo bem ai", "tudo certo ai", "e voce", "e vc", "e ce", "e tu", "e com voce",
                 "e com vc", "e contigo", "e ai como vai", "prazer", "muito prazer", "espero que esteja bem",
                 "espero que estejam bem", "how are you", "que tal"),
    "vibe": ("beleza", "blz", "firmeza", "fmz", "suave", "de boa", "tranquilo", "joia", "bao demais", "ta bem"),
    "wellbeing": ("bem", "to bem", "tou bem", "estou bem", "vou bem", "to otimo", "to otima", "estou otimo", "estou otima",
                  "to de boa", "to suave", "to tranquilo", "to tranquila", "tudo sim", "tudo certo sim", "sim tudo bem",
                  "tudo bem sim", "tudo otimo por aqui", "tudo bem por aqui", "tudo certo por aqui", "por aqui tudo bem",
                  "aqui tudo bem", "aqui tudo certo", "melhor agora", "bem obrigado", "bem obrigada", "otimo e voce",
                  "tudo sim e voce"),
    "thanks": ("obrigado", "obrigada", "obrigadao", "obg", "obgd", "obgda", "brigado", "brigada", "brigadao", "valeu",
               "vlw", "grato", "grata", "agradeco", "agradecido", "agradecida", "thanks", "thank you", "thx", "tmj",
               "pela ajuda", "pela atencao", "pela informacao", "pelas informacoes", "ajudou", "ajudou muito",
               "me ajudou", "ajudou bastante", "ajudou demais", "agradeco a ajuda", "gracias", "muito agradecido"),
    "praise": ("gostei", "adorei", "amei", "muito bom", "muito boa", "otima resposta", "boa resposta", "excelente resposta",
               "voce e otimo", "voce e otima", "voce e demais", "voce e top", "vc e top", "vc e demais", "arrasou",
               "mandou bem", "sensacional", "incrivel", "show demais", "top demais", "muito util", "salvou"),
    "complaint": ("nao entendi", "nao ajudou", "nao era isso", "nao foi isso", "nao e isso", "nao e nada disso",
                  "voce nao entendeu", "vc nao entendeu", "nao respondeu", "nao respondeu minha pergunta",
                  "resposta errada", "ta errado", "esta errado", "errado", "nada a ver", "que resposta e essa",
                  "voce e burro", "vc e burro", "inutil", "pessimo", "pessima", "horrivel", "nao serviu"),
    "bye": ("tchau", "tchauzinho", "xau", "ate mais", "ate logo", "ate amanha", "ate breve", "ate a proxima", "ate depois",
            "ate", "te mais", "falou", "flw", "fui", "inte", "bye", "adeus", "abraco", "abracos", "abs", "um abraco", "bjs",
            "beijos", "boa semana", "bom fim de semana", "bom final de semana", "bom descanso", "bom trabalho",
            "fica com deus", "fique com deus", "fico por aqui", "por hoje e so", "era so isso", "so isso", "e so"),
    "ack": ("ok", "okay", "certo", "perfeito", "otimo", "show", "legal", "entendi", "top", "ta bom", "ta", "combinado",
            "ah ta", "ah bom", "massa", "entendido", "ta certo", "show de bola", "maravilha", "excelente", "fechado",
            "certinho", "uhum", "aham", "bacana", "agora sim", "agora entendi", "ah entendi", "saquei", "pode crer",
            "demorou", "fechou", "ta ok", "beleza entao", "deixa comigo"),
    "neutral": ("nexo", "pessoal", "gente", "galera", "povo", "amigo", "amiga", "amigos", "amigao", "amigona", "mano", "mana",
                "moco", "moca", "senhor", "senhora", "sr", "sra", "o senhor", "a senhora", "o sr", "a sra", "senhorita",
                "a senhorita", "doutor", "doutora", "querido", "querida", "meu querido", "minha querida",
                "meu rei", "minha rainha", "meu bem", "flor", "assistente", "atendente", "chefe", "chefia", "patrao",
                "parceiro", "parceira", "parca", "bro", "brother", "vei", "cara", "fera", "mermao", "rapaz", "guri",
                "guria", "pia", "bicho", "tche", "bah", "uai", "oxe", "oxente", "vixe", "eita", "visse", "egua", "nossa",
                "poxa", "ai", "aqui", "entao", "hum", "hm", "ah", "eh", "e", "muito", "mesmo", "demais", "viu", "ne",
                "hein", "ein", "so", "eu", "se", "perguntei", "pergunto", "perguntando", "to perguntando",
                "estou perguntando", "queria saber", "so queria saber", "por favor", "pfv", "pf", "pls", "a todos",
                "a todas", "voce", "vc", "voces", "vcs", "ce", "novamente", "de novo", "mais uma vez", "bom", "boa"),
}
SOCIAL_ORDER = ("complaint", "bye", "thanks", "praise", "courtesy", "wellbeing", "status", "greeting", "ack")
SOCIAL_LIMIT = 24
REPEATED = re.compile(r"([a-z])\1+")

PHRASES = (
    (re.compile(r"\bwi\s*fi\b"), "wifi"),
    (re.compile(r"\bcomo (que )?(funciona|funcionam)\b"), "como"),
    (re.compile(r"\bna hora (da|do|de|que|em que)\b"), ""),
    (re.compile(r"\b(cai|caiu|cair|entra|compensa)\s+na\s+(hora|conta)\b"), "confirmado"),
    (re.compile(r"\bsem (net|internet|sinal|conexao)\b|\bfora do ar\b"), "queda"),
    (re.compile(r"\b(uso|consumo|limite|franquia) de (dados|internet|uso)( de (dados|internet))?\b"), "franquia"),
    (re.compile(r"\bcobra(ram|ndo|do|da)?\s+(errado|a mais|duas vezes)\b|\bcobranca (errada|indevida|duplicada)\b"),
     "cobranca indevida"),
    (re.compile(r"\b(2a|2|segunda|seg)\s+(a\s+)?via\b"), "segunda via"),
    (re.compile(r"\b(quanto|qto|qnto)\s+(e|eh|sai|fica|ta|custa|cobra|cobram|pago|pagaria|vale|seria|da)\b"),
     "quanto custa"),
    (re.compile(r"\bde gra[cs]a\b|\bsem pagar nada\b|\bsem custo\b"), "gratuito"),
    (re.compile(r"\bdeu (ruim|pau|problema|erro|defeito)\b"), "problema"),
    (re.compile(r"\bparou de funcionar\b|\bnao (ta |esta )?funciona(ndo)?\b|\bnao liga\b"), "defeito"),
    (re.compile(r"\bfim de semana\b"), "sabado domingo"),
    (re.compile(r"\b(padrao|configurac(ao|oes)|config|modo) de fabrica\b"), "configuracoes de fabrica"),
    (re.compile(r"\bdinheiro de volta\b"), "reembolso"),
    (re.compile(r"\bnome sujo\b|\bnegativad[oa]\b|\bnegativar\b"), "spc"),
    (re.compile(r"\bque horas\b"), "horario"),
    (re.compile(r"\bem casa\b"), "presente"),
    (re.compile(r"\bonde fica\b|\bonde e\b|\bqual (e )?o endereco\b"), "endereco"),
    (re.compile(r"\bcomo (eu )?fa[cz]o (pra|para)\b"), "como"),
    (re.compile(r"\bnao paguei\b|\bsem pagar\b|\bem atraso\b"), "atraso"),
    (re.compile(r"\bpor mes\b"), "mensalidade"),
)

CONCEPTS: tuple[tuple[str, ...], ...] = (
    ("preco", "valor", "custa", "custam", "custo", "custar", "mensalidade", "mensal", "tarifa", "cobra", "cobram",
     "cobrado", "cobrada", "reais", "dinheiro", "grana", "pagar", "caro", "barato", "orcamento", "gastar", "gasto",
     "gasta", "gastos"),
    ("gratuito", "gratuita", "gratis", "gratuidade", "isento", "isenta", "isencao", "cortesia"),
    ("cobrado", "cobrada", "cobra", "cobram", "gratuito", "gratuita", "gratis"),
    ("horario", "horarios", "hora", "horas", "abre", "abrem", "aberto", "aberta", "fecha", "fecham", "fechado",
     "funcionam", "funcionamento", "atende", "atendem", "atendimento", "expediente", "plantao", "noite", "manha", "tarde",
     "madrugada"),
    ("defeito", "defeitos", "problema", "problemas", "falha", "falhar", "falhou", "erro", "quebrou", "quebrado",
     "quebrada", "estragou", "estragado", "pifou", "pifado", "travou", "travado", "travando", "bugou", "bugado", "zoado",
     "zuado", "queimou", "queimado", "queimada", "danificado", "danifica", "danos", "dano", "parou"),
    ("cancelar", "cancelamento", "cancela", "cancelo", "desistir", "desistencia", "encerrar", "encerramento",
     "rescindir", "rescisao", "sair"),
    ("pausa", "pausar", "trancar", "trancamento", "congelar", "interromper", "suspender"),
    ("renovar", "renovacao", "rematricula", "rematricular", "renova"),
    ("proximo", "proxima", "seguinte"),
    ("separado", "separada", "parte", "avulso", "avulsa", "extra", "extras", "vendido", "vendidos", "vendida"),
    ("falta", "faltas", "faltar", "faltei", "faltou", "ausencia", "ausente", "presenca", "frequencia", "comparecimento"),
    ("doente", "doenca", "saude", "medico", "medica", "atestado", "hospital", "internado", "consulta", "gripe"),
    ("passar", "aprovado", "aprovada", "aprovacao", "aprovar", "media", "reprovar", "reprovado", "reprovei", "nota",
     "notas", "recuperacao"),
    ("religar", "religamento", "reativar", "reativacao", "reconectar", "liberado", "liberada", "liberar", "liberacao",
     "desbloqueio", "desbloquear", "restabelecer", "voltar", "volta", "voltou"),
    ("esquenta", "esquentando", "quente", "aquecendo", "aquece", "superaquecendo", "temperatura", "calor"),
    ("aguenta", "suporta", "tolera", "resiste", "maximo", "limite"),
    ("reclamar", "reclamo", "reclamacao", "reclamacoes", "ouvidoria", "queixa", "denuncia", "insatisfeito"),
    ("convenio", "convenios", "plano", "saude", "assistencia", "seguro"),
    ("partes", "periodos", "etapas", "fracionar", "fracionadas", "divididas", "dividir", "dividido", "divisao"),
    ("receber", "recebo", "recebe", "recebimento", "creditado", "depositado", "pago", "paga"),
    ("entrada", "entrar", "entro", "entra", "inicio", "comeco", "comecar", "comeca", "chegada"),
    ("saida", "sair", "saio", "termino", "fim", "terminar", "termina", "acaba", "acabar"),
    ("esposa", "esposo", "marido", "mulher", "conjuge", "companheiro", "companheira", "dependente", "dependentes",
     "filho", "filhos", "filha", "filhas", "familia", "familiar", "familiares", "parente", "parentes"),
    ("dentista", "dentistas", "odontologico", "odontologica", "odontologia", "dente", "dentes", "dentario"),
    ("holerite", "contracheque", "demonstrativo", "recibo"),
    ("salario", "salarios", "remuneracao", "pagamento", "vencimentos", "ordenado", "proventos"),
    ("ferias", "folga", "folgas", "descanso", "recesso", "licenca"),
    ("demissao", "demitir", "demitido", "desligamento", "desligado", "rescisao", "contas", "aviso", "sair", "saida",
     "acerto", "rescisorias"),
    ("trabalhar", "trabalho", "jornada", "expediente", "turno", "escala", "servico"),
    ("ponto", "marcacao", "registro", "bater", "batida", "frequencia"),
    ("casa", "remoto", "remota", "home", "office", "teletrabalho", "distancia"),
    ("almoco", "intervalo", "pausa", "refeicao", "lanche", "janta"),
    ("vale", "auxilio", "beneficio", "beneficios", "ajuda", "bolsa"),
    ("transporte", "onibus", "conducao", "passagem", "metro", "trem", "vt"),
    ("alimentacao", "refeicao", "comida", "mercado", "va", "vr"),
    ("chefe", "gestor", "gestora", "gerente", "supervisor", "supervisora", "coordenador", "coordenadora", "lider"),
    ("aluno", "alunos", "estudante", "estudantes", "discente"),
    ("professor", "professora", "professores", "docente", "instrutor", "instrutora"),
    ("aula", "aulas", "classe", "turma", "turmas", "curso", "cursos"),
    ("prova", "provas", "exame", "exames", "avaliacao", "avaliacoes", "teste", "testes"),
    ("livro", "livros", "apostila", "apostilas", "material", "materiais"),
    ("certificado", "diploma", "declaracao", "historico", "comprovante"),
    ("secretaria", "recepcao", "atendimento", "balcao"),
    ("medico", "medica", "doutor", "doutora", "clinica", "consultorio", "especialista"),
    ("consulta", "consultas", "agendamento", "agendar", "marcar", "horario", "atendimento"),
    ("exame", "exames", "laboratorio", "resultado", "resultados"),
    ("remedio", "remedios", "medicamento", "medicamentos", "receita", "farmacia"),
    ("emergencia", "urgencia", "pronto socorro", "socorro", "plantao"),
    ("banco", "conta corrente", "agencia", "caixa", "deposito", "transferencia", "ted", "doc"),
    ("emprestimo", "financiamento", "credito", "parcelamento", "consignado"),
    ("juros", "taxa", "taxas", "rendimento", "correcao"),
    ("compra", "pedido", "pedidos", "encomenda", "encomendas"),
    ("troca", "trocar", "devolver", "devolucao", "arrependimento", "defeito"),
    ("rastrear", "rastreio", "rastreamento", "acompanhar", "status", "codigo"),
    ("condominio", "predio", "edificio", "sindico", "sindica", "portaria", "porteiro"),
    ("barulho", "ruido", "som", "silencio", "festa", "festas"),
    ("animal", "animais", "cachorro", "cachorros", "gato", "gatos", "pet", "pets", "bicho", "bichos"),
    ("garagem", "vaga", "vagas", "estacionamento", "carro", "carros", "moto", "motos"),
    ("lixo", "reciclagem", "coleta", "residuos"),
    ("reuniao", "assembleia", "encontro", "convocacao"),
    ("documento", "documentos", "papel", "papeis", "papelada", "certidao"),
    ("prazo", "data", "datas", "dia", "dias", "quando", "vencimento", "limite"),
    ("idade", "anos", "maior", "menor", "crianca", "criancas", "adolescente", "adolescentes", "idoso", "idosos"),
    ("senha", "senhas", "codigo", "pin", "token"),
    ("usuario", "login", "cadastro", "conta", "perfil"),
    ("aplicativo", "app", "site", "portal", "sistema", "plataforma", "online"),
    ("telefone", "celular", "whatsapp", "ramal", "numero", "contato"),
    ("email", "correio eletronico", "mensagem"),
    ("multa", "penalidade", "punicao", "advertencia", "suspensao"),
    ("regra", "regras", "norma", "normas", "regulamento", "politica", "proibido", "permitido", "pode"),
    ("devolver", "devolucao", "devolvido", "devolvida", "reembolso", "reembolsar", "estorno", "estornar",
     "ressarcimento", "restituicao", "devolvidas"),
    ("contato", "telefone", "ligar", "ligacao", "whatsapp", "email", "chat", "atendente", "central", "sac", "numero",
     "canal", "canais", "falar"),
    ("senha", "password", "chave", "codigo", "acesso", "login", "entrar"),
    ("endereco", "local", "localizacao", "unidade", "loja", "lojas", "filial", "sede", "agencia", "rua", "avenida"),
    ("pagamento", "pagamentos", "pagar", "pago", "paga", "boleto", "pix", "cartao", "credito", "debito", "fatura",
     "faturas", "conta", "contas", "mensalidade", "parcela", "parcelas", "parcelar", "parcelamento", "financeiro",
     "financeira", "financeiros", "financeiras"),
    ("atraso", "atrasado", "atrasada", "atrasar", "atrasei", "atrasou", "vencido", "vencida", "vencimento", "venceu",
     "devendo", "inadimplente", "inadimplencia", "quitacao"),
    ("prazo", "prazos", "tempo", "demora", "demorar", "demorou", "dura", "duracao", "durar", "validade", "leva", "levar",
     "dias", "meses", "horas", "anos", "semanas", "periodo"),
    ("instalacao", "instalar", "instalado", "instala", "montagem", "montar", "ativacao", "ativar"),
    ("mudanca", "mudar", "mudo", "mudei", "transferencia", "transferir", "trocar", "troca", "alterar", "alteracao"),
    ("internet", "conexao", "rede", "sinal", "wifi", "navegacao", "online", "servico", "velocidade"),
    ("queda", "quedas", "caiu", "cair", "caindo", "interrupcao", "instabilidade", "indisponivel", "indisponibilidade"),
    ("culpa", "causada", "causado", "causadas", "causados", "responsabilidade", "responsavel"),
    ("errado", "errada", "indevido", "indevida", "indevidas", "indevidos", "incorreto", "incorreta", "engano",
     "contestacao", "contestar"),
    ("junto", "incluso", "inclusa", "incluido", "incluida", "inclui", "incluir", "acompanha", "adicional", "brinde"),
    ("confirmado", "confirmacao", "compensado", "compensacao", "reconhecido", "reconhecida", "processado", "liberado",
     "liberada", "baixa"),
    ("compra", "comprei", "comprou", "comprar", "comprado", "comprada", "aquisicao", "nota", "fiscal", "recibo"),
    ("lenta", "lento", "lentidao", "devagar", "fraca", "fraco", "oscilando", "oscila", "caindo", "cai", "caiu",
     "instavel", "velocidade"),
    ("reset", "resetar", "reseta", "restaurar", "restauracao", "redefinir", "redefinicao", "formatar", "zerar", "fabrica",
     "reiniciar", "reinicia"),
    ("aparelho", "aparelhos", "dispositivo", "dispositivos", "celular", "celulares", "computador", "computadores",
     "notebook", "tv", "tvs", "equipamento", "equipamentos", "smartphone", "tablet"),
    ("limite", "limites", "maximo", "maxima", "quantidade", "capacidade", "ate", "ilimitado", "ilimitada", "franquia"),
    ("desconto", "descontos", "abatimento", "promocao", "reducao", "economia", "barato"),
    ("documento", "documentos", "documentacao", "rg", "cpf", "identidade", "identificacao", "comprovante", "foto"),
    ("tecnico", "tecnica", "visita", "visitas", "reparo", "conserto", "consertar", "arrumar", "assistencia",
     "manutencao", "chamado", "suporte"),
    ("velocidade", "mega", "megas", "giga", "gigas", "mbps", "rapido", "rapida", "veloz", "download", "upload"),
    ("garantia", "cobertura", "cobre", "cobrem", "coberto", "coberta", "assistencia"),
    ("multa", "multas", "taxa", "taxas", "juros", "penalidade", "encargo", "encargos", "cobranca", "cobrancas",
     "acrescimo"),
    ("cortar", "corte", "cortam", "suspender", "suspenso", "suspensa", "suspensao", "bloquear", "bloqueio", "bloqueado",
     "desligar", "desligado", "reduzida", "reduzido", "reduzir"),
    ("plano", "planos", "pacote", "pacotes", "assinatura", "contrato", "servico"),
    ("superior", "subir", "upgrade", "melhor", "maior"),
    ("inferior", "baixar", "downgrade", "menor", "barato", "abaixo", "minima", "minimo"),
    ("agua", "liquido", "liquidos", "molhou", "molhado", "molhada", "chuva", "umidade"),
    ("luz", "luzes", "led", "leds", "luzinha", "indicador", "piscando", "pisca", "acesa", "aceso"),
    ("visitante", "visitantes", "visitas", "convidado", "convidados", "hospede", "hospedes", "visita"),
    ("fonte", "carregador", "energia", "tomada", "voltagem", "tensao", "volts"),
    ("funciona", "compativel", "compatibilidade", "aceita", "suporta", "operadora", "operadoras"),
    ("spc", "serasa", "protecao", "credito", "restricao", "negativacao"),
    ("necessario", "necessaria", "precisa", "obrigatorio", "obrigatoria", "exige", "exigido", "responsavel", "presente"),
    ("sabado", "sabados", "domingo", "domingos", "feriado", "feriados"),
    ("matricula", "matricular", "inscricao", "inscrever", "cadastro", "cadastrar", "registro"),
    ("entrega", "entregar", "frete", "envio", "enviar", "correio", "correios", "chegar", "chega", "remessa"),
    ("peso", "pesa", "pesar", "gramas", "quilos", "kg"),
    ("tamanho", "dimensoes", "dimensao", "medidas", "altura", "largura"),
    ("vermelha", "vermelho"),
    ("presente", "comparecimento", "compareceu", "ausente", "ausencia"),
)

NUMBER_WORDS = {"dois": "2", "duas": "2", "tres": "3", "quatro": "4", "cinco": "5", "seis": "6", "sete": "7", "oito": "8",
                "nove": "9", "dez": "10", "onze": "11", "doze": "12", "quinze": "15", "vinte": "20", "trinta": "30",
                "quarenta": "40", "cinquenta": "50", "sessenta": "60", "cem": "100", "metade": "50%"}
TECHNICAL = ((re.compile(r"(?<![a-z0-9])c#"), " csharp "), (re.compile(r"(?<![a-z0-9])f#"), " fsharp "),
             (re.compile(r"(?<![a-z0-9])c\+\+"), " cpp "), (re.compile(r"(?<![a-z0-9])\.net\b"), " dotnet "))
INITIAL = re.compile(r"(?:^|\s)[A-ZÁÉÍÓÚÂÊÔÃÕÇ]\.$")
ABBREVIATION = re.compile(r"(?:^|\s)(?:sr|sra|srs|dr|dra|prof|profa|ex|etc|vs|p|pg|pág|pag|fig|obs|aprox|tel|av|art|cap)\.$",
                          re.I)
UNSEEN_WEIGHT = 0.85
CONTEXT_WEIGHT = 0.5
LIGHT_WEIGHT = 0.35
FRAME_WEIGHT = 0.5
ALTERNATIVE_CREDIT = 0.7
LIGHT = frozenset("""
casa dando dar deu toda todo todas todos vez vezes jeito maneira pessoa pessoas lugar gente cara caras certo certa
cai caiu cair cairam entro entra entrar saio sair pedir peco pedi pede pedem solicitar solicito solicita
novo nova novos novas grande pequeno pequena bem coisinha pouquinho direito direitinho normal normalmente
melhor melhores pior ideal principal principais montar monta monte montando construir constroi criar desenvolver
implementar
""".split())
FRAMES = frozenset({"cust", "valor", "prec", "temp", "praz", "demor", "quant"})
LIGHT_VERBS = ("fazer", "ter", "ser", "estar", "poder", "querer", "saber", "dar", "ir", "vir", "ficar", "colocar", "usar",
               "tirar", "pegar", "ver", "achar", "deixar", "botar", "mexer", "entender", "resolver", "mandar", "mostrar",
               "ensinar", "acontecer", "conseguir", "trazer", "dizer", "olhar", "gostar", "lembrar", "esquecer",
               "conhecer", "tentar", "chamar", "explicar", "perguntar", "responder")
EXPANSION_WEIGHT = 0.45
NUMBER_WEIGHT = 0.6

_stem_lock = threading.Lock()
_stemmer = snowballstemmer.stemmer("portuguese")
SUFFIXES = (("coes", "ções"), ("soes", "sões"), ("cao", "ção"), ("sao", "são"), ("oes", "ões"), ("aes", "ães"),
            ("ao", "ão"))
PLURALS = (("ais", "al"), ("eis", "el"), ("ois", "ol"), ("uis", "ul"))
STEMS = {"sabado": "sabad", "sabados": "sabad"}
FOREIGN_PLURAL = frozenset("bcdfgklmprtw")


def fold(text: str) -> str:
    text = unicodedata.normalize("NFKD", (text or "").lower().replace("º", "o").replace("ª", "a"))
    return "".join(c for c in text if not unicodedata.combining(c))


def deelongate(word: str) -> str:
    return ELONGATED.sub(lambda m: m.group(1) * (2 if m.group(1) in "rs" else 1), word)


@lru_cache(maxsize=200_000)
def stem(word: str) -> str:
    if not word or word[0].isdigit() or len(word) <= 3:
        return word
    if word in STEMS:
        return STEMS[word]
    if len(word) >= 5 and word[-1] == "s" and word[-2] in FOREIGN_PLURAL:
        word = word[:-1]
    if len(word) > 5:
        for plural, single in PLURALS:
            if word.endswith(plural):
                word = word[: -len(plural)] + single
                break
    accented = word
    for plain, marked in SUFFIXES:
        if word.endswith(plain) and len(word) > len(plain) + 2:
            accented = word[: -len(plain)] + marked
            break
    with _stem_lock:
        result = fold(_stemmer.stemWord(accented)) or word
    for suffix in ("anc", "enc"):
        if result.endswith(suffix) and len(result) - len(suffix) >= 3:
            return result[: -len(suffix)]
    return result


def technical(text: str) -> str:
    for pattern, replacement in TECHNICAL:
        text = pattern.sub(replacement, text)
    return text


def raw_tokens(text: str) -> list[str]:
    return TOKEN.findall(technical(fold(text).replace("r$", " reais ")))


def squeeze(word: str) -> str:
    return REPEATED.sub(r"\1", word)


@lru_cache(maxsize=1)
def _social_lexicon() -> dict[tuple[str, ...], str]:
    lexicon: dict[tuple[str, ...], str] = {}
    for kind, items in SOCIAL.items():
        for item in items:
            lexicon.setdefault(tuple(squeeze(w) for w in item.split()), kind)
    return lexicon


def _social_names(names: Iterable[str]) -> dict[tuple[str, ...], str]:
    out: dict[tuple[str, ...], str] = {}
    for name in names:
        key = tuple(squeeze(w) for w in raw_tokens(name or ""))
        if key:
            out[key] = "neutral"
    return out


def _social_kind(keys: list[str], extra: dict[tuple[str, ...], str]) -> str | None:
    key = tuple(keys)
    return extra.get(key) or _social_lexicon().get(key)


def _social_span(extra: dict[tuple[str, ...], str]) -> int:
    return max(len(k) for k in (*_social_lexicon(), *extra))


def social_words(text: str) -> list[str]:
    return [w for w in raw_tokens(text) if not LAUGH.fullmatch(w) and w not in ("k", "rs")]


def social_edges(words: list[str], names: Iterable[str] = ()) -> tuple[int, set[str], int, set[str]]:
    extra = _social_names(names)
    span = _social_span(extra)
    keys = [squeeze(w) for w in words]
    start, head = 0, set()
    while start < len(keys):
        for n in range(min(span, len(keys) - start), 0, -1):
            kind = _social_kind(keys[start:start + n], extra)
            if kind:
                head.add(kind)
                start += n
                break
        else:
            break
    end, tail = len(keys), set()
    while end > start:
        for n in range(min(span, end - start), 0, -1):
            kind = _social_kind(keys[end - n:end], extra)
            if kind:
                tail.add(kind)
                end -= n
                break
        else:
            break
    return start, head, len(keys) - end, tail


def social_kind(kinds: set[str], asked: bool = False) -> str | None:
    found = set(kinds)
    if "vibe" in found:
        found.add("courtesy" if asked or "greeting" in found else "ack")
    if "status" in found and (asked or "greeting" in found):
        found.add("courtesy")
    return next((kind for kind in SOCIAL_ORDER if kind in found), None)


def social_kinds(text: str, names: Iterable[str] = ()) -> set[str]:
    words = social_words(text)
    if not words or len(words) > SOCIAL_LIMIT:
        return set()
    head, kinds, _, _ = social_edges(words, names)
    return kinds if head == len(words) else set()


def social(text: str, names: Iterable[str] = ()) -> str | None:
    kinds = social_kinds(text, names)
    return social_kind(kinds, "?" in (text or "")) if kinds else None


def only_laughs(text: str) -> bool:
    words = raw_tokens(text)
    return bool(words) and all(LAUGH.fullmatch(w) or w in ("k", "rs") for w in words)


def without_social(words: list[str], names: Iterable[str] = ()) -> list[str]:
    head, head_kinds, tail, tail_kinds = social_edges(words, names)
    start = head if social_kind(head_kinds - {"ack", "vibe"}) else 0
    end = len(words) - tail if tail and social_kind(tail_kinds - {"ack", "vibe"}) else len(words)
    return words[start:end]


def phrases(text: str) -> str:
    for pattern, replacement in PHRASES:
        text = pattern.sub(replacement, text)
    return text


def normalize_text(text: str) -> str:
    folded = technical(fold(text).replace("r$", " reais "))
    folded = re.sub(r"https?://\S+", " ", folded)
    words = []
    for word in TOKEN.findall(folded):
        if not word[0].isdigit():
            if LAUGH.fullmatch(word) or word == "k":
                continue
            word = deelongate(word)
        words.append(word)
    text = phrases(" ".join(without_social(words)))
    out = []
    for word in text.split():
        mapped = NUMBER_WORDS.get(word) or SLANG.get(word, word)
        if mapped:
            out.extend(mapped.split())
    return " ".join(out)


@lru_cache(maxsize=1)
def stop_stems() -> frozenset[str]:
    return frozenset(stem(v) for v in LIGHT_VERBS if len(stem(v)) >= 3)


@lru_cache(maxsize=1)
def concept_words() -> frozenset[str]:
    return frozenset(word for group in CONCEPTS for word in group)


def is_stop(word: str) -> bool:
    if word in STOPWORDS:
        return True
    return (not word[0].isdigit() and len(word) > 3 and word not in concept_words()
            and stem(word) in stop_stems())


def content_words(text: str) -> list[str]:
    return [w for w in raw_tokens(text) if (w[0].isdigit() or len(w) > 1) and w not in STOPWORDS]


def index_terms(text: str) -> list[str]:
    terms = []
    for word in phrases(" ".join(raw_tokens(text))).split():
        if word[0].isdigit():
            terms.append(word)
            continue
        if len(word) < 2 or word in STOPWORDS:
            continue
        terms.append(stem(word))
    return terms


@lru_cache(maxsize=1)
def vocabulary() -> frozenset[str]:
    words = set(STOPWORDS) | set(QUESTION)
    for group in CONCEPTS:
        words.update(group)
    for value in SLANG.values():
        words.update(value.split())
    return frozenset(words)


@lru_cache(maxsize=1)
def _concept_index() -> dict[str, frozenset[str]]:
    index: dict[str, set[str]] = {}
    for group in CONCEPTS:
        stems = {stem(w) for w in group if " " not in w}
        for s in stems:
            index.setdefault(s, set()).update(stems)
    return {k: frozenset(v - {k}) for k, v in index.items()}


def related(term: str) -> frozenset[str]:
    return _concept_index().get(term, frozenset())


@dataclass
class Group:
    term: str
    weight: float
    alternatives: frozenset[str] = frozenset()
    number: bool = False
    known: bool = True


@dataclass
class Interpretation:
    original: str
    clean: str
    groups: list[Group] = field(default_factory=list)
    corrections: dict[str, str] = field(default_factory=dict)
    asks_number: bool = False
    asks_how: bool = False
    yes_no: bool = False
    compare: bool = False
    calculation: bool = False
    multi: bool = False
    recommend: bool = False
    lists: bool = False
    define: bool = False
    purpose: bool = False

    @property
    def hard(self) -> bool:
        return self.compare or self.calculation or self.multi

    @property
    def changed(self) -> bool:
        return self.clean != " ".join(raw_tokens(self.original))

    def weighted_terms(self) -> dict[str, float]:
        out: dict[str, float] = {}
        for g in self.groups:
            out[g.term] = max(out.get(g.term, 0.0), g.weight)
            if not g.alternatives:
                continue
            for alt in g.alternatives:
                out[alt] = max(out.get(alt, 0.0), g.weight * EXPANSION_WEIGHT)
        return out

    def core(self) -> list[Group]:
        return [g for g in self.groups if not g.number]


Corrector = Callable[[str], str | None]


def _fix(words: list[str], known: Callable[[str], bool] | None, correct: Corrector | None,
         corrections: dict[str, str]) -> list[str]:
    fixed: list[str] = []
    for word in words:
        if (known is not None and correct is not None and not word[0].isdigit() and len(word) >= 4
                and word not in vocabulary() and not known(word)):
            better = correct(word)
            if better and better != word:
                corrections[word] = better
                fixed.extend(better.split())
                continue
        fixed.append(word)
    return fixed


def _groups(words: list[str], weight: float, known: Callable[[str], bool] | None, out: dict[str, Group]) -> None:
    for word in words:
        if is_stop(word):
            continue
        if word[0].isdigit():
            if word not in out:
                out[word] = Group(word, NUMBER_WEIGHT * weight, number=True)
            continue
        if len(word) < 2:
            continue
        term = stem(word)
        if term in out:
            continue
        factor = LIGHT_WEIGHT if word in LIGHT else 1.0
        out[term] = Group(term, weight * factor, related(term), known=known(word) if known is not None else True)


def interpret(question: str, known: Callable[[str], bool] | None = None, correct: Corrector | None = None,
              previous: str | None = None) -> Interpretation:
    corrections: dict[str, str] = {}
    text = normalize_text(question)
    fixed = _fix(text.split(), known, correct, corrections)
    groups: dict[str, Group] = {}
    _groups(fixed, 1.0, known, groups)
    before: list[str] = []
    flags = text
    if previous:
        earlier = normalize_text(previous)
        before = _fix(earlier.split(), known, correct, corrections)
        _groups(before, CONTEXT_WEIGHT, known, groups)
        flags = f"{earlier} {text}"
    content = [g for g in groups.values() if not g.number and g.term not in FRAMES]
    if content:
        for g in groups.values():
            if g.term in FRAMES:
                g.weight *= FRAME_WEIGHT
    clean = " ".join(before + fixed)
    return Interpretation(original=f"{previous} {question}".strip() if previous else question, clean=clean,
                          groups=list(groups.values()), corrections=corrections,
                          asks_number=bool(NUMBER_ASK.search(flags)), asks_how=bool(HOW_ASK.search(flags)),
                          yes_no=bool(YES_NO.search(text)), compare=bool(COMPARE.search(flags)),
                          calculation=bool(CALCULATION.search(text)),
                          multi=question.count("?") >= 2 or bool(MULTI.search(text)),
                          recommend=bool(RECOMMEND.search(flags)), lists=bool(LISTS.search(flags)),
                          define=bool(DEFINE.search(text)), purpose=bool(PURPOSE.search(flags)))


def _abbreviated(piece: str) -> bool:
    return bool(INITIAL.search(piece) or ABBREVIATION.search(piece))


def intents(text: str) -> set[str]:
    folded = re.sub(r"^\s*\d+(\.\d+)*[.)]?\s+", "", fold(text))
    found = set()
    for name, pattern in (("define", DEFINE), ("purpose", PURPOSE), ("asks_how", HOW_ASK), ("lists", LISTS),
                          ("recommend", RECOMMEND), ("compare", COMPARE)):
        if pattern.search(folded):
            found.add(name)
    return found


def qualify(interp: Interpretation, proper: Callable[[str], bool]) -> None:
    words = interp.clean.split()
    groups = {g.term: g for g in interp.groups}
    for word, following in zip(words, words[1:]):
        if is_stop(word) or is_stop(following):
            continue
        term = stem(word)
        group = groups.get(term)
        if group is None or group.number or proper(term) or not proper(stem(following)):
            continue
        if group.weight >= 1.0:
            group.weight *= LIGHT_WEIGHT


def sentences(text: str) -> list[str]:
    out: list[str] = []
    for line in re.split(r"\n+", text or ""):
        line = line.strip()
        if not line:
            continue
        pieces: list[str] = []
        for piece in re.split(r"(?<=[.!?;])\s+(?=[A-ZÁÉÍÓÚÂÊÔÃÕÇ0-9\"“(])", line):
            piece = piece.strip()
            if not piece:
                continue
            if pieces and _abbreviated(pieces[-1]):
                pieces[-1] = f"{pieces[-1]} {piece}"
            else:
                pieces.append(piece)
        out.extend(pieces)
    return out


def is_heading(line: str) -> bool:
    line = line.strip()
    if not line or len(line) > 90:
        return False
    if line.startswith("#"):
        return True
    if line.endswith("?") and len(line.split()) <= 14:
        return True
    if line[-1] in ".:;,!":
        return False
    words = line.split()
    if len(words) > 10:
        return False
    if re.match(r"^(\d+(\.\d+)*[.)]?|[IVX]+[.)])\s+\S", line):
        return True
    letters = [c for c in line if c.isalpha()]
    if letters and sum(c.isupper() for c in letters) / len(letters) > 0.8 and len(letters) >= 4:
        return True
    return len(words) <= 6 and line[0].isupper() and not re.search(r"\d{3,}", line)


def clean_heading(line: str) -> str:
    return line.strip().lstrip("#").strip().strip("*_").strip()


def sections(text: str) -> list[tuple[str | None, str]]:
    blocks: list[tuple[str | None, list[str]]] = [(None, [])]
    lines = (text or "").split("\n")
    following = [""] * len(lines)
    upcoming = ""
    for i in range(len(lines) - 1, -1, -1):
        following[i] = upcoming
        if lines[i].strip():
            upcoming = lines[i].strip()
    for i, raw in enumerate(lines):
        line = raw.strip()
        nxt = following[i]
        if line and is_heading(line) and nxt and not is_heading(nxt) and len(nxt) > len(line):
            blocks.append((clean_heading(line), [raw]))
        else:
            blocks[-1][1].append(raw)
    out = []
    for heading, body in blocks:
        content = "\n".join(body).strip()
        if content:
            out.append((heading, content))
    return out


def group_weight(g: Group, idf: Callable[[str], float]) -> float:
    if g.known:
        return idf(g.term) * g.weight
    if g.alternatives:
        return min(idf(alt) for alt in g.alternatives) * UNSEEN_WEIGHT * g.weight
    return idf(g.term) * UNSEEN_WEIGHT * g.weight


def coverage(groups: Iterable[Group], present: Callable[[str], bool], idf: Callable[[str], float]) -> float:
    total = 0.0
    got = 0.0
    bonus = 0.0
    for g in groups:
        if g.number:
            if present(g.term):
                bonus += idf(g.term) * 0.5 * min(g.weight / NUMBER_WEIGHT, 1.0)
            continue
        weight = group_weight(g, idf)
        total += weight
        if present(g.term):
            got += weight
        elif any(present(alt) for alt in g.alternatives):
            got += weight * ALTERNATIVE_CREDIT
    if not total:
        return 0.0
    return min(1.0, (got + bonus) / total)
