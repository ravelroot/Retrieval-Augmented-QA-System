from __future__ import annotations

import re
import unicodedata
from collections.abc import Callable
from dataclasses import dataclass, field

from nexo.rag import language
from nexo.rag.hash_embedding import tokens

CITATION = re.compile(r"\[\d{1,2}\]")
WORDS = re.compile(r"\w+")

HELP = re.compile(r"ajuda|help|menu|inicio|socorro|o que posso perguntar|o que eu posso perguntar|"
                  r"(o que|oq|oque) (voce|vc) (faz|sabe|pode fazer|sabe fazer|responde|consegue fazer)|"
                  r"como (voce|vc) funciona|quem e (voce|vc)|quem (voce|vc) e|(voce|vc) e (um )?robo|e (um )?robo|"
                  r"sobre o que (voce|vc) (sabe|responde|fala)|(me )?ajuda (ai|aqui|por favor|pfv)|preciso de ajuda")
HELP_CHARS = 80
TIME_GREETINGS = (("bom dia", "Bom dia!"), ("bdia", "Bom dia!"), ("boa tarde", "Boa tarde!"), ("boa tardinha", "Boa tarde!"),
                  ("boa noite", "Boa noite!"), ("boa noitinha", "Boa noite!"), ("boa madrugada", "Boa madrugada!"),
                  ("buenos dias", "Bom dia!"), ("buenas tardes", "Boa tarde!"), ("buenas noches", "Boa noite!"))
INFORMAL = frozenset({"eai", "eae", "e ai", "ae", "iae", "iai", "salve", "fala", "coe", "cole", "qual e", "quale", "mano",
                      "mana", "vei", "bro", "brother", "parca", "blz", "beleza", "suave", "firmeza", "fmz", "de boa", "tmj",
                      "flw", "vlw", "massa", "show", "top", "cara", "fera", "mermao", "bao", "tdb", "tche", "bah", "uai",
                      "oxe", "oxente", "chefia", "meu rei", "pode crer", "saquei", "demorou", "fechou"})
ASKED_BACK = ("e com voce", "e voce", "e contigo", "como voce esta", "e com vc", "tudo bem?")
INSIST = frozenset({"perguntei", "pergunto", "perguntando"})
VARIANTS = {
    "courtesy": (("Tudo ótimo por aqui, obrigado por perguntar!", "E com você?"),
                 ("Estou bem, obrigado!", "E você, como está?"),
                 ("Por aqui tudo certo!", "E com você, tudo bem?")),
    "courtesy_informal": (("Tudo tranquilo por aqui!", "E contigo?"),
                          ("Suave por aqui!", "E aí, como você tá?"),
                          ("Tudo certo, valeu por perguntar!", "E você?")),
    "wellbeing": ("Que bom! No que posso ajudar?", "Que ótimo! Me conta: qual é a sua dúvida?",
                  "Fico feliz! Em que posso ajudar hoje?"),
    "thanks": ("Por nada! Se tiver outra dúvida, é só perguntar.", "Imagina! Precisando, é só chamar.",
               "Disponha! Qualquer coisa, estou por aqui."),
    "praise": ("Que bom que ajudou! Se precisar de mais alguma coisa, é só chamar.", "Obrigado! Fico feliz em ajudar.",
               "Valeu! Qualquer outra dúvida, estou por aqui."),
    "ack": ("Combinado! Se tiver outra dúvida, é só perguntar.", "Certo! Qualquer coisa, é só chamar.",
            "Beleza! Se precisar de mais alguma coisa, estou aqui."),
    "bye": ("Até mais! Quando precisar, é só chamar.", "Tchau! Foi bom ajudar.", "Até logo! Estou por aqui quando precisar."),
    "laugh": ("😄 Posso ajudar com mais alguma coisa?", "Haha! Se tiver outra dúvida, é só mandar.",
              "😄 Estou por aqui se precisar."),
    "complaint": ("Desculpe! Me conta com outras palavras o que você precisa que eu procuro de novo.",
                  "Poxa, desculpe. Pode explicar de outro jeito? Assim eu procuro melhor nos documentos.",
                  "Peço desculpas! Me diz o que ficou faltando que eu tento de novo."),
    "again": ("No que posso ajudar agora?", "Pode mandar a sua dúvida.", "Estou por aqui. Qual é a dúvida?"),
    "vague": ("Não entendi qual é a dúvida.", "Pode me dar mais detalhes sobre o que você quer saber?",
              "Não peguei bem o que você precisa."),
}

FOLLOW_UP_START = {"e", "mas", "então", "entao", "também", "tambem", "além", "alem", "and", "also", "but"}
REFERENCES = {
    "isso", "isto", "esse", "essa", "esses", "essas", "este", "esta", "estes", "estas", "aquele", "aquela",
    "aqueles", "aquelas", "aquilo", "dele", "dela", "deles", "delas", "nele", "nela", "neles", "nelas", "disso",
    "disto", "nisso", "nisto", "daquilo", "desse", "dessa", "desses", "dessas", "deste", "desta", "destes",
    "destas", "nesse", "nessa", "neste", "nesta", "ele", "ela", "eles", "elas", "mesmo", "mesma", "anterior",
    "acima", "it", "that", "this", "those", "these", "them",
}
REFUSAL_START = ("nao encontrei", "nao ha informac", "os trechos nao", "os documentos nao", "nao consta")

SWAP = re.compile(r"^(?:mas e|e|mas)\s+(?:(?P<sobre>sobre|quanto a|quanto ao|quanto aos|quanto as|se for)\s+)?"
                  r"(?:(?P<ligacao>no|na|nos|nas|em|pro|pra|para|com|do|da|dos|das|de|usando)\s+)?"
                  r"(?:(?P<artigo>o|a|os|as)\s+)?(?P<alvo>[\w#+.\-]+(?: [\w#+.\-]+){0,2}?)"
                  r"(?:\s*,.*|\s+(?:como|qual|quais|quando|onde|quanto|quanta|o que|por que|pra que|para que)\b.*)?$")
TAIL = re.compile(r"\s+(?:em|no|na|nos|nas|pro|pra|para|com|do|da|dos|das|de|usando)\s+(?:(?:linguagem|o|a|os|as)\s+)?"
                  r"(?P<alvo>[\w#+.\-]+)$")
SWAP_WORDS = 6
USER_CHARS = 250
ANSWER_CHARS = 450
QUERY_CHARS = 300


@dataclass
class BotProfile:
    name: str
    instructions: str | None = None
    greeting: str | None = None
    fallback: str | None = None
    topic: str | None = None
    suggestions: tuple[str, ...] = field(default_factory=tuple)


def fold(text: str) -> str:
    text = unicodedata.normalize("NFKD", text.lower())
    text = "".join(c for c in text if not unicodedata.combining(c))
    return " ".join(re.sub(r"[^\w\s]", " ", text).split())


def small_talk(text: str, name: str | None = None) -> str | None:
    if language.only_laughs(text):
        return "laugh"
    names = ("nexo", name or "")
    kind = language.social(text, names)
    if kind:
        return kind
    words = language.social_words(text)
    if not words:
        return None
    head, _, tail, _ = language.social_edges(words, names)
    end = len(words) - tail
    for part in (words, words[head:], words[:end], words[head:end]):
        rest = " ".join(part)
        if rest and len(rest) <= HELP_CHARS and HELP.fullmatch(rest):
            return "help"
    return None


def _keys(text: str) -> list[str]:
    return [language.squeeze(w) for w in language.social_words(text)]


def _informal(text: str) -> bool:
    keys = _keys(text)
    pairs = {" ".join(keys[i:i + 2]) for i in range(len(keys) - 1)}
    return bool(INFORMAL & (set(keys) | pairs))


def _opener(text: str) -> str:
    keys = _keys(text)
    joined = " ".join(keys)
    for phrase, reply in TIME_GREETINGS:
        if f" {phrase} " in f" {joined} ":
            return reply
    if _informal(text):
        return "E aí!"
    if "opa" in keys:
        return "Opa!"
    if "ola" in keys or "hello" in keys or "hola" in keys:
        return "Olá!"
    return "Oi!"


def _pick(key: str, turn: int, last: str):
    options = VARIANTS[key]
    choice = options[turn % len(options)]
    text = choice if isinstance(choice, str) else " ".join(choice)
    if last and last.startswith(text[:24]):
        choice = options[(turn + 1) % len(options)]
    return choice


def _asked_back(text: str) -> bool:
    folded = fold(text)
    return text.rstrip().endswith("?") and any(phrase in f"{folded}?" for phrase in ASKED_BACK)


def is_salutation(text: str) -> bool:
    return small_talk(text) in ("greeting", "courtesy", "status")


def _quote(items: tuple[str, ...]) -> str:
    return " ou ".join(f"“{s.strip()}”" for s in items[:2] if s.strip())


def reply(kind: str, bot: BotProfile | None, text: str = "", history: list[tuple[str, str]] | None = None) -> str:
    said = [answer for role, answer in (history or []) if role == "assistant"]
    turn = len(said)
    last = said[-1] if said else ""
    kinds = language.social_kinds(text, ("nexo", bot.name if bot else "")) if text else set()
    opener = _opener(text)
    about = (f"os documentos da base “{bot.topic}”" if bot.topic else "os documentos que eu conheço") if bot else \
        "os documentos"
    examples = _quote(bot.suggestions) if bot else ""
    tip = f" Você pode perguntar, por exemplo: {examples}." if examples else \
        " Pergunte de forma direta, citando o assunto, por exemplo: “Como faço para…?” ou “Qual o prazo de…?”."
    intro = f"Sou {bot.name} e respondo dúvidas sobre {about}." if bot else \
        "Sou o Nexo e respondo dúvidas com base nos documentos."
    if kind == "status":
        kind = "wellbeing" if _asked_back(last) else "courtesy" if not said else "ack"
    if kind == "wellbeing" and not _asked_back(last) and not said:
        kind = "greeting"
    if kind == "courtesy":
        parts = [opener] if ("greeting" in kinds or not said) else []
        if INSIST & set(_keys(text)):
            parts.append("Ah, desculpe!")
        if "wellbeing" in kinds:
            parts.append("Que bom! Por aqui também, tudo ótimo.")
            if not said:
                parts.append(intro)
            parts.append(_pick("again", turn, last))
            return " ".join(parts)
        state, back = _pick("courtesy_informal" if _informal(text) else "courtesy", turn, last)
        parts.append(state)
        if not said:
            parts.append(intro)
        parts.append(back)
        return " ".join(parts)
    if kind == "greeting":
        if not said:
            if bot and bot.greeting:
                return bot.greeting
            if bot:
                return f"{opener} Sou {bot.name}. Pergunte o que precisar sobre {about}."
            return f"{opener} Sou o Nexo. Pergunte o que precisar sobre os documentos."
        return f"{opener} {_pick('again', turn, last)}"
    if kind == "bye" and "thanks" in kinds:
        return f"Por nada! {_pick('bye', turn, last)}"
    if kind in ("wellbeing", "thanks", "praise", "ack", "bye", "laugh"):
        return _pick(kind, turn, last)
    if kind == "complaint":
        return _pick("complaint", turn, last) + (f" Você pode perguntar, por exemplo: {examples}." if examples else "")
    if kind == "vague":
        return _pick("vague", turn, last) + tip
    if bot is None:
        return f"Eu respondo dúvidas com base nos documentos enviados ao Nexo e mostro o trecho e a página de onde tirei " \
               f"cada informação.{tip}"
    return f"Eu respondo dúvidas com base em {about}, sempre a partir do que está escrito neles.{tip}"


def needs_context(question: str, history: list[tuple[str, str]]) -> bool:
    if not any(role == "user" for role, _ in history):
        return False
    words = WORDS.findall(question.lower())
    if not words:
        return False
    return len(tokens(question)) <= 2 or words[0] in FOLLOW_UP_START or bool(REFERENCES & set(words))


def recent(history: list[tuple[str, str]], turns: int) -> list[tuple[str, str]]:
    if turns <= 0:
        return []
    out = []
    for role, text in history[-2 * turns:]:
        text = " ".join(CITATION.sub("", text).split())
        limit = USER_CHARS if role == "user" else ANSWER_CHARS
        out.append((role, text if len(text) <= limit else text[:limit].rsplit(" ", 1)[0] + "…"))
    return out


def carry(question: str, previous: str | None, replaceable: Callable[[str], bool]) -> str | None:
    if not previous:
        return None
    text = " ".join(language.fold(question).strip().rstrip("?!. ").split())
    if not text or len(text.split()) > SWAP_WORDS or language.COMPARE.search(text):
        return None
    match = SWAP.match(text)
    if not match or not (match.group("sobre") or match.group("ligacao") or match.group("artigo")):
        return None
    target = match.group("alvo").strip(" .-")
    if not target or any(language.is_stop(w) for w in target.split()[:1]) or not replaceable(target.split()[-1]):
        return None
    base = " ".join(previous.strip().rstrip("?!. ").split())
    tail = TAIL.search(base)
    if tail and replaceable(language.fold(tail.group("alvo"))):
        return f"{base[:tail.start()]} {match.group('ligacao') or 'em'} {target}"
    words = base.split()
    for k in range(len(words) - 1, -1, -1):
        word = language.fold(words[k]).strip("?!.,;:")
        if replaceable(word):
            return " ".join(words[:k] + [target] + words[k + 1:])
    return None


def search_query(question: str, context: list[tuple[str, str]]) -> str:
    previous = next((text for role, text in reversed(context) if role == "user"), "")
    return f"{previous[:QUERY_CHARS]} {question}".strip() if previous else question


def conversation(context: list[tuple[str, str]]) -> str:
    if not context:
        return ""
    lines = "\n".join(f"{'Usuário' if role == 'user' else 'Assistente'}: {text}" for role, text in context)
    return f"\nConversa anterior, só para entender a pergunta:\n{lines}\n"


def is_refusal(text: str, phrase: str) -> bool:
    folded = fold(text)
    if not folded:
        return True
    key = fold(phrase)
    if key and key in folded:
        return len(folded.replace(key, " ").strip()) < 40
    return folded.startswith(REFUSAL_START) and len(folded) < 160 and not CITATION.search(text)
