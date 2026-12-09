from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest

from nexo.config import Settings
from nexo.rag import language
from nexo.rag.engine import NOT_FOUND, RagEngine
from nexo.rag.lexical import LexicalIndex, phonetic
from tests.conftest import FIXTURES

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("raw, clean", [
    ("qto é o plano plus??", "quanto custa o plano plus"),
    ("minha net ta mt lenta oq eu faço", "minha internet ta muito lenta o que eu faco"),
    ("Oiii, quero mudar a senha do wi-fi kkkk", "quero mudar a senha do wifi"),
    ("a instalação é de graça?", "a instalacao e gratuito"),
    ("e pelo zap da?", "e pelo whatsapp da"),
    ("cade a 2a via do boleto", "cade a segunda via do boleto"),
    ("muitoooo caaaro", "muito caro"),
    ("quanto descontam pro vt", "quanto descontam pro vale transporte"),
    ("posso dividir em duas partes", "posso dividir em 2 partes"),
    ("o roteador custa R$ 300?", "o roteador custa reais 300"),
])
def test_informal_writing_is_normalized(raw, clean):
    assert language.normalize_text(raw) == clean


def test_stems_join_word_families_with_or_without_accents():
    assert language.stem("instalacao") == language.stem("instalar") == language.stem(language.fold("instalação"))
    assert language.stem("mudanca") == language.stem("mudar")
    assert language.stem("cobranca") == language.stem("cobrado")
    assert language.stem("garantias") == language.stem("garantia")
    assert language.stem("canais") == language.stem("canal")
    assert language.stem("disponiveis") == language.stem("disponivel")
    assert language.stem("sabado") == language.stem("sabados") != language.stem("saber")


def test_light_verbs_and_frames_do_not_dominate():
    found = language.interpret("quanto custa a mensalidade, me fala ai")
    weights = {g.term: g.weight for g in found.groups}
    assert weights[language.stem("mensalidade")] == 1.0
    assert weights[language.stem("custa")] == language.FRAME_WEIGHT
    assert language.is_stop("mando") and language.is_stop("esqueci") and not language.is_stop("garantia")
    assert not language.is_stop("sabado") and not language.is_stop("chamado")
    request = {g.term: g.weight for g in language.interpret("como pedir reembolso").groups}
    assert request[language.stem("pedir")] < request[language.stem("reembolso")]


def test_follow_up_context_counts_less_than_the_new_question():
    found = language.interpret("e o ultra?", previous="quanto custa o plano turbo")
    weights = {g.term: g.weight for g in found.groups}
    assert weights["ultra"] == 1.0 and weights["turb"] == language.CONTEXT_WEIGHT
    assert found.asks_number


def test_sections_follow_document_headings():
    text = "1. Instalação\nConecte o cabo de energia.\n\nEsqueci a senha. O que faço?\nEntre no painel com a senha da etiqueta."
    parts = language.sections(text)
    assert [h for h, _ in parts] == ["1. Instalação", "Esqueci a senha. O que faço?"]
    assert language.is_heading("## O que a garantia cobre")
    assert not language.is_heading("A garantia cobre defeitos de fabricação no circuito.")


def test_typos_are_fixed_only_toward_the_documents():
    index = LexicalIndex()
    index.add("c1", "d1", "A garantia do roteador cobre defeitos de fabricação e a instalação é gratuita.")
    assert index.correct("garantai") == "garantia"
    assert index.correct("instalasao") == "instalacao"
    assert index.correct("lasanha") is None
    assert phonetic("conserto") == phonetic("concerto")
    found = language.interpret("a garantai cobre?", index.known, index.correct)
    assert found.corrections == {"garantai": "garantia"}
    assert language.interpret("me passa uma receita", index.known, index.correct).corrections == {}


def test_coverage_separates_related_and_unrelated_questions():
    index = LexicalIndex()
    index.add("c1", "d1", "O suporte atende aos sábados, das 9h às 14h.", "Horário de atendimento", "Horário de atendimento")
    index.add("c2", "d1", "A garantia é de 12 meses.", "Garantia", "Garantia")
    related = language.interpret("vcs atendem sabado?", index.known, index.correct)
    unrelated = language.interpret("quem ganhou o jogo do flamengo?", index.known, index.correct)
    assert index.coverage("c1", related) > 0.8
    assert index.coverage("c1", unrelated) == 0.0
    assert [chunk for chunk, _ in index.search(related.weighted_terms(), None, 5)][0] == "c1"
    assert index.topics({"d1"}) == ["Horário de atendimento", "Garantia"]
    index.remove_source("d1")
    assert len(index) == 0 and index.search(related.weighted_terms(), None, 5) == []


def engine(tmp_path) -> RagEngine:
    e = RagEngine(Settings(data_dir=tmp_path, embed_provider="hash", llm_provider="extrativo", reranker="none",
                           min_similarity=0.1))
    e.ingest("d1", "Manual", "manual.pdf", FIXTURES / "manual-exemplo.pdf")
    return e


@pytest.mark.parametrize("question, expected", [
    ("como reseto o roteador", "15 segundos"),
    ("meu roteador ta bugado, quero voltar ele pro padrao de fabrica", "RESET"),
    ("a atualizaçao travou e a luz ficou vermelha", "modo de recuperação"),
    ("qual canal do 5ghz eu uso pra nao ter interferencia dos vizinhos", "acima de 100"),
    ("o roteador esquenta muito, qual temperatura ele aguenta", "40 °C"),
    ("qnto tempo leva pra atualizar o firmware", "4 minutos"),
])
def test_slang_and_typos_find_the_answer(tmp_path, question, expected):
    answer = engine(tmp_path).ask(question, [], None)
    assert answer.answered and expected in answer.text and answer.sources


def test_slang_and_regional_words_in_questions():
    assert language.interpret("qto é a mensa? uns 50 conto?").clean == "quanto custa a mensalidade uns 50 reais"
    assert language.interpret("o pgto pelo busão é dps?").clean == "o pagamento pelo onibus e depois"
    assert language.interpret("bah tchê, qual o horário da facu?").clean == "qual o horario da faculdade"
    assert language.interpret("oxe, tudo bem? meu trampo paga o vlr?").clean == "meu trabalho paga o valor"


def test_greetings_never_reach_the_search():
    assert language.interpret("olá bom dia").groups == []
    assert language.interpret("Oi, boa tarde! Tudo bem?").groups == []
    terms = {g.term for g in language.interpret("olá, bom dia! qual a garantia?").groups}
    assert terms == {language.stem("garantia")}
    terms = {g.term for g in language.interpret("qual o prazo de garantia? obrigado, bom fim de semana").groups}
    assert language.stem("semana") not in terms and language.stem("garantia") in terms
    assert language.stem("dia") in {g.term for g in language.interpret("que dia vence o boleto?").groups}
    assert language.stem("legal") in {g.term for g in language.interpret("qual o prazo legal").groups}


def test_greetings_and_vague_messages_are_answered_without_searching(tmp_path):
    e = engine(tmp_path)
    hello = e.ask("olá bom dia", [], None)
    assert hello.answered and hello.text.startswith("Bom dia! Sou o Nexo.") and hello.sources == []
    assert hello.model == "conversa"
    vague = e.ask("hmm, e então?", [], None)
    assert vague.answered and vague.text.startswith("Não entendi qual é a dúvida.") and vague.sources == []
    mixed = e.ask("olá, bom dia! como reseto o roteador?", [], None)
    assert mixed.answered and "15 segundos" in mixed.text and mixed.sources


def test_hard_questions_get_the_right_answer_format():
    from nexo.rag.engine import answer_format
    calc = language.interpret("quanto pago no total com a mensalidade e o material?")
    assert calc.calculation and calc.hard and "valor + valor = total" in answer_format(calc)
    multi = language.interpret("qual o preço do plano e qual o prazo de instalação?")
    assert multi.multi and multi.hard and "cada parte" in answer_format(multi)
    assert language.interpret("Qual o preço? E o prazo?").multi
    assert not language.interpret("e quanto custa o plano plus?").hard
    assert "Comece com Sim ou Não" in answer_format(language.interpret("posso pagar com pix?"))
    assert "passos numerados" in answer_format(language.interpret("como reseto o roteador?"))
    assert answer_format(language.interpret("garantia do roteador")) == ""


def test_numbers_are_checked_against_the_documents():
    from nexo.rag.engine import clean_citations, unsupported_numbers
    docs = ("A matrícula custa R$ 420,00 e o material, R$ 290,00 por semestre. Desconto de 5% no débito automático. "
            "Garantia de doze meses. Atendimento das 8h às 18h, telefone (21) 3333-4444.")
    assert unsupported_numbers("O total fica R$ 710,00: 420 + 290 = 710 [1].", docs) == []
    assert unsupported_numbers("A garantia é de 12 meses, e o atendimento vai até as 18h [2].", docs) == []
    assert unsupported_numbers("1. Abra o app\n2. Pague a 2ª via com 5% de desconto [1]", docs) == []
    assert unsupported_numbers("Ligue para (21) 3333-4444 [1].", docs) == []
    assert unsupported_numbers("A matrícula custa R$ 520,00 [1].", docs) == ["520,00"]
    assert unsupported_numbers("Desconto de 7% [1].", docs) == ["7"]
    assert unsupported_numbers("O total fica 420 + 290 = 810 [1].", docs) == ["810"]
    assert clean_citations("Custa R$ 420,00 [1][7]. Material à parte [9].", 2) == "Custa R$ 420,00 [1]. Material à parte."


def test_answers_are_cached_until_the_documents_change(tmp_path):
    e = engine(tmp_path)
    first = e.ask("como reseto o roteador", [], None)
    again = e.ask("Como reseto o roteador?", [], None)
    assert again.text == first.text and len(e._cache) == 1
    e.ingest("d2", "Outro", "outro.pdf", FIXTURES / "manual-exemplo.pdf")
    assert len(e._cache) == 0


def test_unanswerable_questions_point_to_known_topics(tmp_path):
    answer = engine(tmp_path).ask("quem descobriu o brasil", [], None)
    assert not answer.answered and answer.text.startswith(NOT_FOUND)
    assert "Posso ajudar com assuntos como:" in answer.text and "Atualização de firmware" in answer.text


def test_chatbot_battery_in_fast_mode():
    env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
    out = subprocess.run([sys.executable, str(ROOT / "scripts" / "testar_chatbots.py"), "--rapido"], capture_output=True,
                         text=True, env=env, cwd=ROOT, timeout=600)
    line = next(x for x in out.stdout.splitlines() if x.startswith("Total:"))
    right, total = (int(n) for n in line.split()[1].split("/"))
    assert total >= 130 and right / total >= 0.9, out.stdout[-3000:]
