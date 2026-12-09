import pytest

from nexo.rag.dialogue import (BotProfile, conversation, is_refusal, needs_context, recent, reply, search_query,
                               small_talk)
from nexo.rag.engine import NOT_FOUND

HISTORY = [("user", "Quanto custa o plano Plus?"), ("assistant", "O plano Plus custa R$ 19,90 por mês [1].")]


@pytest.mark.parametrize("text, kind", [
    ("Oi!", "greeting"), ("Olá, tudo bem?", "courtesy"), ("Bom dia, Nexo", "greeting"), ("oiii", "greeting"),
    ("Oi, Agente de teste!", "greeting"), ("Muito obrigado!", "thanks"), ("ok, obrigada", "thanks"),
    ("valeu, ajudou muito", "thanks"), ("Entendi", "ack"), ("ok", "ack"), ("Tchau!", "bye"), ("até mais", "bye"),
    ("O que você faz?", "help"), ("ajuda", "help"), ("Quem é você?", "help"), ("menu", "help"),
    ("oiii td bem?", "courtesy"), ("eae", "greeting"), ("boa noite, tudo blz?", "courtesy"), ("vlw mano", "thanks"),
    ("obgd", "thanks"), ("tmj", "thanks"), ("flw", "bye"), ("vc é robo?", "help"), ("oq vc faz", "help"),
    ("preciso de ajuda", "help"), ("okk", "ack"), ("show de bola", "ack"),
    ("olá bom dia", "greeting"), ("Olá, bom dia!", "greeting"), ("oi, boa tarde, tudo bem?", "courtesy"),
    ("Bom dia, pessoal! Tudo certo?", "courtesy"), ("bom diaaa 😊", "greeting"), ("Boa noite, Nexo, como vai?", "courtesy"),
    ("tudo bem?", "courtesy"), ("e aí, beleza?", "courtesy"), ("olá, bom dia a todos", "greeting"),
    ("Olá Agente de teste, boa tarde", "greeting"), ("obrigado, bom fim de semana", "bye"), ("valeu, até mais", "bye"),
    ("kkkk valeu", "thanks"), ("muito obrigada pela ajuda!", "thanks"), ("oi, preciso de ajuda", "help"),
    ("bom dia, o que você faz?", "help"), ("coé, beleza?", "courtesy"), ("salve mano", "greeting"),
    ("bah, bom dia tchê", "greeting"), ("oxe, tudo bem?", "courtesy"), ("uai, tudo bão?", "courtesy"),
    ("fala tu, firmeza?", "courtesy"), ("eae véi suave?", "courtesy"), ("tdb?", "courtesy"),
    ("eu perguntei se ta tudo bem", "courtesy"), ("tô bem, e vc?", "courtesy"), ("tudo certo sim", "wellbeing"),
    ("tá bem", "ack"), ("tudo bem", "status"), ("kkkkk", "laugh"), ("hahaha", "laugh"), ("não entendi", "complaint"),
    ("resposta errada", "complaint"), ("adorei, muito bom!", "praise"), ("valeu, até amanhã, bjs", "bye"),
    ("buenos dias", "greeting"), ("hello, how are you?", "courtesy"), ("meu rei, bom dia", "greeting"),
])
def test_small_talk_is_recognized(text, kind):
    assert small_talk(text, "Agente de teste") == kind


@pytest.mark.parametrize("text", [
    "Oi, qual o horário do suporte?", "Quanto custa o plano Plus?", "Como funciona a garantia?",
    "Obrigado, mas e a garantia estendida?", "Ok, e para resetar o roteador?", "", "   ",
    "oi td bem, qual o valor do plano?", "fala do plano turbo", "ajuda com a segunda via",
    "não entendi a cobrança do boleto", "tudo bem pagar com pix?", "bem, qual o prazo?", "e você sabe o horário?",
    "50 conto o plano?",
    "olá bom dia, qual a garantia?", "bom dia, quanto custa o plano plus?", "que dia vence o boleto?", "dias úteis",
    "boa parte do valor é devolvida?", "sim", "e o plano plus?",
])
def test_real_questions_are_not_small_talk(text):
    assert small_talk(text) is None


def test_replies_use_the_agent_profile():
    bot = BotProfile(name="Aurora", topic="Políticas da loja", suggestions=("Qual o prazo de troca?", "O frete é grátis?"))
    assert "Aurora" in reply("greeting", bot) and "Políticas da loja" in reply("greeting", bot)
    assert reply("greeting", BotProfile(name="Aurora", greeting="Olá! Como posso ajudar?")) == "Olá! Como posso ajudar?"
    assert "“Qual o prazo de troca?” ou “O frete é grátis?”" in reply("help", bot)
    assert reply("thanks", bot).startswith("Por nada!")
    assert reply("bye", None).startswith("Até mais!")
    assert "Nexo" in reply("greeting", None) and "página" in reply("help", None)
    assert reply("greeting", None, "olá, bom dia!").startswith("Bom dia!")
    assert reply("greeting", bot, "boa noite").startswith("Boa noite! Sou Aurora.")
    assert reply("greeting", None, "oi").startswith("Oi!") and reply("greeting", None, "olá").startswith("Olá!")
    assert reply("vague", None).startswith("Não entendi qual é a dúvida.")
    assert reply("vague", bot).startswith("Não entendi qual é a dúvida. Você pode perguntar")


@pytest.mark.parametrize("question, expected", [
    ("E o plano Empresarial?", True), ("Quanto custa?", True), ("Ele inclui visita técnica?", True),
    ("Mas e aos sábados?", True), ("Quanto tempo dura a garantia do roteador?", False),
    ("É possível usar o roteador com qualquer operadora?", False),
])
def test_follow_up_detection(question, expected):
    assert needs_context(question, HISTORY) is expected
    assert needs_context(question, []) is False


def test_recent_history_is_short_and_without_citations():
    long = [("user", "pergunta " * 80), ("assistant", "resposta [2] " * 80)] + HISTORY
    out = recent(long, 2)
    assert len(out) == 4
    assert all("[" not in text for _, text in out)
    assert len(out[0][1]) <= 251 and len(out[1][1]) <= 451
    assert recent(long, 0) == []


def test_search_query_and_conversation_block():
    assert search_query("E o Empresarial?", HISTORY) == "Quanto custa o plano Plus? E o Empresarial?"
    assert search_query("Quanto dura a garantia?", []) == "Quanto dura a garantia?"
    block = conversation(recent(HISTORY, 2))
    assert "Usuário: Quanto custa o plano Plus?" in block and "Assistente: O plano Plus custa" in block
    assert conversation([]) == ""


@pytest.mark.parametrize("text, refused", [
    (NOT_FOUND, True), (f'"{NOT_FOUND}"', True), (f"Desculpe, {NOT_FOUND.lower()}", True), ("", True),
    ("Não encontrei essa informação nos documentos.", True), ("Os trechos não informam esse valor.", True),
    (f"O plano Plus custa R$ 19,90 por mês [1]. {NOT_FOUND} sobre descontos anuais.", False),
    ("Os trechos não falam de descontos, mas o plano Plus custa R$ 19,90 [1].", False),
    ("Mantenha o botão RESET pressionado por 15 segundos [1].", False),
])
def test_refusal_detection_keeps_partial_answers(text, refused):
    assert is_refusal(text, NOT_FOUND) is refused



def chat(texts: list[str], bot: BotProfile | None = None) -> list[str]:
    history: list[tuple[str, str]] = []
    answers = []
    for text in texts:
        answer = reply(small_talk(text, bot.name if bot else None), bot, text, history)
        history += [("user", text), ("assistant", answer)]
        answers.append(answer)
    return answers


def test_small_talk_follows_the_conversation():
    first, second, third, fourth, fifth = chat(["opa bom dia", "tudo bem?", "eu perguntei se ta tudo bem", "tudo bem",
                                                "valeu"])
    assert first.startswith("Bom dia! Sou o Nexo.")
    assert second == "Estou bem, obrigado! E você, como está?"
    assert third == "Ah, desculpe! Por aqui tudo certo! E com você, tudo bem?"
    assert fourth == "Que bom! No que posso ajudar?"
    assert fifth == "Imagina! Precisando, é só chamar."
    assert len(set(chat(["oi", "oi", "oi"]))) == 3


def test_small_talk_matches_the_tone_and_the_moment():
    informal, = chat(["eae mano, suave?"])
    assert informal.startswith("E aí! Tudo tranquilo por aqui!") and informal.endswith("E contigo?") and "Nexo" in informal
    formal, = chat(["Boa tarde, como vai o senhor?"])
    assert formal.startswith("Boa tarde! Tudo ótimo por aqui, obrigado por perguntar!")
    _, back = chat(["oi, tudo bem?", "bem e vc?"])
    assert back.startswith("Que bom! Por aqui também, tudo ótimo.")
    _, thanks_bye = chat(["oi", "valeu, até mais"])
    assert thanks_bye.startswith("Por nada!")
    assert chat(["kkkkk"])[0].startswith("😄")
    assert chat(["não entendi"])[0].startswith("Desculpe!")
    assert chat(["adorei, muito bom!"])[0].startswith("Que bom que ajudou!")
    aurora = BotProfile(name="Aurora", topic="Políticas da loja")
    hello, again = chat(["bom dia", "boa tarde"], aurora)
    assert hello.startswith("Bom dia! Sou Aurora.") and again == "Boa tarde! Pode mandar a sua dúvida."
