"""The bundled sample rirekisho (履歴書) template.

Built with python-docx at request time rather than shipped as a binary
.docx, so it stays reviewable in a diff and always uses exactly the tag
set render_rirekisho_docx fills (see RIREKISHO_TAGS in Export.vue). The
subdoc tags ({{p ...}}) sit in their own body paragraphs, since docxtpl
replaces the whole paragraph that holds them.
"""

from io import BytesIO

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

SAMPLE_TEMPLATE_NAME = "サンプル（同梱）"

FONT = "游明朝"

PERSONAL_ROWS = [
    ("ふりがな", "{{ name_kana }}"),
    ("氏名", "{{ name }}"),
    ("生年月日", "{{ birthdate }}（満 {{ age }} 歳）"),
    ("ふりがな", "{{ address_kana }}"),
    ("現住所", "〒{{ postal_code }}　{{ address }}"),
    ("電話", "{{ phone }}"),
    ("メール", "{{ email }}"),
]


def _use_japanese_font(doc: Document) -> None:
    style = doc.styles["Normal"]
    style.font.name = FONT
    style.font.size = Pt(10.5)
    style.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)


def _heading(doc: Document, text: str) -> None:
    run = doc.add_paragraph().add_run(text)
    run.bold = True
    run.font.size = Pt(12)


def build_sample_rirekisho_template() -> bytes:
    doc = Document()
    _use_japanese_font(doc)

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title_run = title.add_run("履歴書")
    title_run.bold = True
    title_run.font.size = Pt(18)
    dated = doc.add_paragraph("年　　月　　日現在")
    dated.alignment = WD_ALIGN_PARAGRAPH.RIGHT

    photo = doc.add_paragraph("{{ photo }}")
    photo.alignment = WD_ALIGN_PARAGRAPH.RIGHT

    table = doc.add_table(rows=0, cols=2)
    table.style = "Table Grid"
    for label, value in PERSONAL_ROWS:
        cells = table.add_row().cells
        cells[0].text = label
        cells[1].text = value
        cells[0].width, cells[1].width = Cm(3), Cm(13)

    _heading(doc, "学歴・職歴")
    doc.add_paragraph("{{p history }}")
    _heading(doc, "免許・資格")
    doc.add_paragraph("{{p certifications }}")
    _heading(doc, "自己PR")
    doc.add_paragraph("{{p self_pr }}")

    # Not stored by the app on purpose (they vary per application or are
    # sensitive) — left for the user to fill in by hand.
    _heading(doc, "志望動機・本人希望記入欄")
    for _ in range(4):
        doc.add_paragraph("")

    buf = BytesIO()
    doc.save(buf)
    return buf.getvalue()
