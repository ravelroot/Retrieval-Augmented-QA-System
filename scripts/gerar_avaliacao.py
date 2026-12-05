from __future__ import annotations

import sys
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate

GUIA = [
    ("1. Instalação do serviço", [
        "Após a assinatura do contrato, a equipe técnica agenda a visita de instalação em até 5 dias úteis. A instalação é "
        "gratuita nos planos Essencial, Turbo e Ultra.",
        "No dia da visita, é necessário que um responsável maior de 18 anos esteja presente com um documento de identificação "
        "com foto. O técnico instala a fibra óptica, o modem ONU e o roteador Wi-Fi e testa a velocidade contratada em pelo "
        "menos um dispositivo.",
        "Caso precise remarcar a visita, solicite pelo aplicativo FibraMax ou pela central com até 24 horas de antecedência. "
        "O não comparecimento sem aviso gera uma taxa de visita improdutiva de R$ 50,00.",
    ]),
    ("2. Planos e velocidades", [
        "Plano Essencial: 300 Mega de download e 150 Mega de upload, por R$ 89,90 por mês.",
        "Plano Turbo: 600 Mega de download e 300 Mega de upload, por R$ 109,90 por mês, com o aplicativo de streaming Cine+ "
        "incluído.",
        "Plano Ultra: 1 Giga de download e 500 Mega de upload, por R$ 149,90 por mês, com roteador Wi-Fi 6 e um ponto "
        "adicional de Wi-Fi (mesh).",
        "Todos os planos têm franquia ilimitada e fidelidade de 12 meses. A troca para um plano superior pode ser feita a "
        "qualquer momento, sem custo, e passa a valer em até 24 horas. A troca para um plano inferior só é permitida após 6 "
        "meses de contrato.",
    ]),
    ("3. Pagamento e segunda via", [
        "A fatura vence no dia escolhido na contratação (dias 5, 10, 15 ou 20) e pode ser paga por boleto, Pix, débito "
        "automático ou cartão de crédito. Clientes com débito automático ganham 5% de desconto na mensalidade.",
        "A segunda via da fatura pode ser emitida no aplicativo FibraMax, no site fibramax.example/segunda-via ou pelo "
        "WhatsApp (21) 4000-1234, informando o CPF do titular.",
        "O pagamento feito por Pix é reconhecido em até 1 hora. Pagamentos por boleto são reconhecidos em até 3 dias úteis.",
    ]),
    ("4. Problemas comuns e suporte técnico", [
        "Internet lenta: desligue o modem ONU e o roteador da tomada por 30 segundos e ligue de novo. Prefira a rede de "
        "5 GHz quando estiver perto do roteador e use cabo de rede em computadores e TVs.",
        "Luz LOS vermelha piscando no modem: indica rompimento ou problema na fibra. Não mexa nos cabos e abra um chamado "
        "técnico. A visita para reparo é gratuita e acontece em até 48 horas.",
        "Sem acesso após o pagamento de uma fatura atrasada: o serviço é liberado automaticamente em até 2 horas após a "
        "confirmação do pagamento. Se não voltar, reinicie o modem.",
        "Trocar o nome ou a senha do Wi-Fi: acesse o aplicativo FibraMax, menu Meu Wi-Fi, e escolha Alterar rede. A "
        "mudança leva cerca de 1 minuto e desconecta todos os aparelhos.",
    ]),
    ("5. Mudança de endereço e cancelamento", [
        "A mudança de endereço é gratuita uma vez a cada 12 meses, desde que o novo endereço tenha cobertura FibraMax. "
        "Consulte a cobertura no aplicativo informando o CEP. A partir da segunda mudança no mesmo período, é cobrada uma "
        "taxa de R$ 120,00.",
        "O cancelamento pode ser pedido pelo aplicativo, pela central ou na loja, sem necessidade de justificativa. Se o "
        "contrato for cancelado antes de completar os 12 meses de fidelidade, é cobrada uma multa proporcional aos meses "
        "restantes, limitada a R$ 300,00.",
        "Os equipamentos (modem ONU e roteador) devem ser devolvidos em até 30 dias, em qualquer loja, ou será cobrado o "
        "valor de R$ 350,00.",
    ]),
]

COBRANCA = [
    ("h", "Política de cobrança e atraso"),
    ("h", "Atraso no pagamento"),
    ("p", "Faturas pagas após o vencimento têm multa de 2% e juros de 1% ao mês, cobrados na fatura seguinte."),
    ("p", "Com 15 dias de atraso, a velocidade é reduzida para 1 Mega. Com 30 dias de atraso, o serviço é suspenso até a "
          "quitação."),
    ("p", "Com 90 dias de atraso, o contrato é cancelado e o nome do titular pode ser incluído nos órgãos de proteção ao "
          "crédito."),
    ("h", "Renegociação"),
    ("p", "Faturas em atraso podem ser parceladas em até 6 vezes no cartão de crédito, pelo aplicativo ou na loja. A "
          "primeira parcela é paga no ato."),
    ("h", "Reembolso e descontos"),
    ("p", "Cobranças indevidas são devolvidas em dobro, como desconto na próxima fatura ou por Pix, em até 10 dias úteis "
          "após a análise da contestação."),
    ("p", "Quedas de serviço por mais de 24 horas seguidas, causadas pela FibraMax, geram desconto proporcional automático "
          "na fatura seguinte."),
]

ATENDIMENTO = """Canais de atendimento FibraMax

Central telefônica 0800 777 1234: todos os dias, 24 horas, para suporte técnico. Para assuntos financeiros, de segunda a \
sábado, das 8h às 20h.

WhatsApp (21) 4000-1234: atendimento por assistente virtual 24 horas e por atendente de segunda a sexta, das 8h às 18h.

Lojas físicas: Rua das Laranjeiras, 120, Laranjeiras, Rio de Janeiro, e Avenida Amaral Peixoto, 450, Centro, Niterói. \
Funcionam de segunda a sexta, das 9h às 18h, e aos sábados, das 9h às 13h. Não abrem aos domingos e feriados.

Ouvidoria: ouvidoria@fibramax.example, com resposta em até 5 dias úteis, para reclamações não resolvidas pelos outros canais.
"""

CONTENT_TYPES = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                 '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                 '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                 '<Default Extension="xml" ContentType="application/xml"/>'
                 '<Override PartName="/word/document.xml" '
                 'ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
                 '<Override PartName="/docProps/core.xml" '
                 'ContentType="application/vnd.openxmlformats-package.core-properties+xml"/></Types>')
RELS = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" '
        'Target="word/document.xml"/>'
        '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" '
        'Target="docProps/core.xml"/></Relationships>')
CORE = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
        'xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:title>Política de cobrança FibraMax</dc:title></cp:coreProperties>')
WORD = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"


def guia(out: Path) -> None:
    styles = getSampleStyleSheet()
    doc = SimpleDocTemplate(str(out), pagesize=A4, title="Guia do Cliente FibraMax")
    story = []
    for title, paragraphs in GUIA:
        story.append(Paragraph(title, styles["Heading1"]))
        story += [Paragraph(text, styles["BodyText"]) for text in paragraphs]
        story.append(PageBreak())
    doc.build(story)


def cobranca(out: Path) -> None:
    body = []
    for kind, text in COBRANCA:
        style = '<w:pPr><w:pStyle w:val="Heading1"/></w:pPr>' if kind == "h" else ""
        body.append(f'<w:p>{style}<w:r><w:t xml:space="preserve">{escape(text)}</w:t></w:r></w:p>')
    document = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:document xmlns:w="{WORD}"><w:body>'
                + "".join(body) + "</w:body></w:document>")
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", CONTENT_TYPES)
        z.writestr("_rels/.rels", RELS)
        z.writestr("docProps/core.xml", CORE)
        z.writestr("word/document.xml", document)


def main() -> None:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / "exemplos" / "avaliacao" / "fibramax")
    root.mkdir(parents=True, exist_ok=True)
    guia(root / "guia-do-cliente-fibramax.pdf")
    cobranca(root / "politica-de-cobranca.docx")
    (root / "canais-de-atendimento.txt").write_text(ATENDIMENTO, encoding="utf-8")
    print(f"Base de avaliação criada em {root}")


if __name__ == "__main__":
    main()
