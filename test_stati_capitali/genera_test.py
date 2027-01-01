#!/usr/bin/env python3
"""Genera 10 versioni di un test di abbinamento Stati-Capitali (Asia) in PDF e DOCX."""

import random
import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib.colors import HexColor, white
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table,
                                TableStyle, HRFlowable)
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

# Dati estratti dall'immagine fornita
PAIRS = [
    ("Afghanistan", "Kabul"),
    ("Arabia Saudita", "Riyadh"),
    ("Armenia", "Erevan"),
    ("Azerbaigian", "Baku"),
    ("Bahrein", "Manama"),
    ("Bangladesh", "Dacca"),
    ("Bhutan", "Thimphu"),
    ("Brunei", "Bandar Seri Begawan"),
    ("Cambogia", "Phnom Penh"),
    ("Cina", "Pechino"),
    ("Corea del Nord", "Pyongyang"),
    ("Corea del Sud", "Seul"),
    ("Emirati Arabi Uniti", "Abu Dhabi"),
    ("Filippine", "Manila"),
    ("Georgia", "Tbilisi"),
    ("Giappone", "Tokyo"),
    ("Giordania", "Amman"),
    ("India", "New Delhi"),
    ("Indonesia", "Giacarta"),
    ("Iran", "Teheran"),
    ("Iraq", "Baghdad"),
    ("Israele", "Gerusalemme"),
    ("Kazakistan", "Nursultan"),
]

N_VERSIONS = 10
OUTPUT_DIR = "/workspace/test_stati_capitali"
LETTERS = [chr(ord("A") + i) for i in range(len(PAIRS))]

# Palette colori
VERDE = HexColor("#1E7A5A")
VERDE_CHIARO = HexColor("#E8F5F0")
GIALLO = HexColor("#F5C842")
GRIGIO = HexColor("#F5F5F5")
BLU_SCURO = HexColor("#1A3A5C")


def shuffled_version(seed):
    """Restituisce (stati_mischiati, capitali_mischiate) con seed deterministico."""
    rng = random.Random(seed)
    states = [s for s, _ in PAIRS]
    capitals = [c for _, c in PAIRS]
    rng.shuffle(states)
    rng.shuffle(capitals)
    # Evita che uno stato cada accidentalmente accanto alla sua capitale
    for i, (s, c) in enumerate(zip(states, capitals)):
        if dict(PAIRS)[s] == c:
            j = (i + 1) % len(capitals)
            capitals[i], capitals[j] = capitals[j], capitals[i]
    return states, capitals


# ---------- PDF ----------

def build_pdf(version_idx, states, capitals, path):
    doc = SimpleDocTemplate(
        path, pagesize=A4,
        leftMargin=1.8 * cm, rightMargin=1.8 * cm,
        topMargin=1.5 * cm, bottomMargin=1.5 * cm,
        title=f"Test Stati e Capitali - Versione {version_idx}",
    )
    story = []

    title_style = ParagraphStyle(
        "title", fontName="Helvetica-Bold", fontSize=20,
        textColor=white, alignment=TA_CENTER, leading=26,
    )
    sub_style = ParagraphStyle(
        "sub", fontName="Helvetica", fontSize=11,
        textColor=white, alignment=TA_CENTER, leading=15,
    )
    cell_style = ParagraphStyle(
        "cell", fontName="Helvetica", fontSize=11.5, leading=16,
    )
    cell_bold = ParagraphStyle(
        "cellb", fontName="Helvetica-Bold", fontSize=11.5, leading=16,
    )
    header_style = ParagraphStyle(
        "hdr", fontName="Helvetica-Bold", fontSize=12.5,
        textColor=white, alignment=TA_CENTER, leading=16,
    )
    score_style = ParagraphStyle(
        "score", fontName="Helvetica-Bold", fontSize=13,
        textColor=BLU_SCURO, alignment=TA_CENTER, leading=18,
    )

    # Banner intestazione
    banner = Table(
        [[Paragraph(f"🌍 STATI E CAPITALI D'ASIA 🌍", title_style)],
         [Paragraph(f"Test di abbinamento — Versione {version_idx}", sub_style)],
         [Paragraph("Collega ogni Stato alla sua Capitale scrivendo la lettera corretta.", sub_style)]],
        colWidths=[17.4 * cm],
    )
    banner.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), VERDE),
        ("TOPPADDING", (0, 0), (-1, 0), 14),
        ("BOTTOMPADDING", (0, -1), (-1, -1), 14),
        ("TOPPADDING", (0, 1), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -2), 4),
    ]))
    story.append(banner)
    story.append(Spacer(1, 0.35 * cm))

    # Nome e data
    info = Table(
        [[Paragraph("<b>Nome e cognome:</b> ____________________________________", cell_style),
          Paragraph("<b>Data:</b> ______________", cell_style)]],
        colWidths=[12 * cm, 5.4 * cm],
    )
    info.setStyle(TableStyle([
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(info)
    story.append(Spacer(1, 0.25 * cm))

    # Tabella di abbinamento
    n = len(PAIRS)
    data = [
        [Paragraph("N°", header_style),
         Paragraph("STATO", header_style),
         Paragraph("Lettera", header_style),
         Paragraph("CAPITALE", header_style)]
    ]
    for i in range(n):
        row_bg = VERDE_CHIARO if i % 2 == 0 else white
        data.append([
            Paragraph(f"<b>{i + 1}</b>", cell_bold),
            Paragraph(states[i], cell_style),
            Paragraph("______", cell_style),
            Paragraph(f"<b>{LETTERS[i]}</b>") + " " if False else Paragraph(f"<b>{LETTERS[i]}</b>  {capitals[i]}", cell_style),
        ])

    table = Table(data, colWidths=[1.1 * cm, 6.8 * cm, 1.8 * cm, 7.7 * cm], repeatRows=1)
    style_cmds = [
        ("BACKGROUND", (0, 0), (-1, 0), VERDE),
        ("GRID", (0, 0), (-1, -1), 0.6, VERDE),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ALIGN", (0, 0), (0, -1), "CENTER"),
        ("ALIGN", (2, 0), (2, -1), "CENTER"),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
    ]
    for i in range(n):
        if i % 2 == 0:
            style_cmds.append(("BACKGROUND", (0, i + 1), (-1, i + 1), VERDE_CHIARO))
    table.setStyle(TableStyle(style_cmds))
    story.append(table)
    story.append(Spacer(1, 0.4 * cm))

    # Box risultato
    score_box = Table(
        [[Paragraph("📊 RISULTATO", ParagraphStyle(
            "sc_h", fontName="Helvetica-Bold", fontSize=12,
            textColor=white, alignment=TA_CENTER))],
         [Paragraph("Risposte esatte: ________ / 23", score_style)],
         [Paragraph("Voto: ________&nbsp;&nbsp;&nbsp;&nbsp;Note: ____________________________________________",
                    ParagraphStyle("note", fontName="Helvetica", fontSize=11,
                                   textColor=BLU_SCURO, alignment=TA_CENTER))]],
        colWidths=[17.4 * cm],
    )
    score_box.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, 0), BLU_SCURO),
        ("BACKGROUND", (0, 1), (0, -1), HexColor("#FFF8E1")),
        ("BOX", (0, 0), (-1, -1), 1.2, BLU_SCURO),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
    ]))
    story.append(score_box)

    doc.build(story)


# ---------- DOCX ----------

def set_cell_background(cell, color_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:fill"), color_hex)
    tcPr.append(shd)


def build_docx(version_idx, states, capitals, path):
    doc = Document()
    for section in doc.sections:
        section.left_margin = Cm(1.8)
        section.right_margin = Cm(1.8)
        section.top_margin = Cm(1.5)
        section.bottom_margin = Cm(1.5)

    # Titolo
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("🌍 STATI E CAPITALI D'ASIA 🌍")
    run.font.size = Pt(20)
    run.font.bold = True
    run.font.color.rgb = RGBColor(0x1E, 0x7A, 0x5A)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(f"Test di abbinamento — Versione {version_idx}")
    run.font.size = Pt(13)
    run.font.bold = True
    run.font.color.rgb = RGBColor(0x1A, 0x3A, 0x5C)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("Collega ogni Stato alla sua Capitale scrivendo la lettera corretta nella colonna centrale.")
    run.font.size = Pt(11)
    run.italic = True

    doc.add_paragraph()

    p = doc.add_paragraph()
    run = p.add_run("Nome e cognome: ____________________________________      Data: ______________")
    run.font.size = Pt(11)
    run.font.bold = True

    doc.add_paragraph()

    # Tabella
    n = len(PAIRS)
    table = doc.add_table(rows=n + 1, cols=4)
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    widths = [Cm(1.1), Cm(6.8), Cm(1.8), Cm(7.7)]

    headers = ["N°", "STATO", "Lettera", "CAPITALE"]
    for j, h in enumerate(headers):
        cell = table.rows[0].cells[j]
        cell.width = widths[j]
        set_cell_background(cell, "1E7A5A")
        para = cell.paragraphs[0]
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = para.add_run(h)
        run.font.bold = True
        run.font.size = Pt(12)
        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    for i in range(n):
        row = table.rows[i + 1]
        values = [str(i + 1), states[i], "", f"{LETTERS[i]})  {capitals[i]}"]
        for j, v in enumerate(values):
            cell = row.cells[j]
            cell.width = widths[j]
            if i % 2 == 0:
                set_cell_background(cell, "E8F5F0")
            para = cell.paragraphs[0]
            if j in (0, 2):
                para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = para.add_run(v)
            run.font.size = Pt(11.5)
            if j in (0, 3):
                run.font.bold = j == 0

    doc.add_paragraph()

    # Box risultato
    score_table = doc.add_table(rows=3, cols=1)
    score_table.style = "Table Grid"
    score_table.alignment = WD_TABLE_ALIGNMENT.CENTER

    c = score_table.rows[0].cells[0]
    set_cell_background(c, "1A3A5C")
    para = c.paragraphs[0]
    para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = para.add_run("📊 RISULTATO")
    run.font.bold = True
    run.font.size = Pt(12)
    run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    c = score_table.rows[1].cells[0]
    set_cell_background(c, "FFF8E1")
    para = c.paragraphs[0]
    para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = para.add_run("Risposte esatte: ________ / 23")
    run.font.bold = True
    run.font.size = Pt(14)
    run.font.color.rgb = RGBColor(0x1A, 0x3A, 0x5C)

    c = score_table.rows[2].cells[0]
    set_cell_background(c, "FFF8E1")
    para = c.paragraphs[0]
    para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = para.add_run("Voto: ________      Note: ____________________________________________")
    run.font.size = Pt(11)
    run.font.color.rgb = RGBColor(0x1A, 0x3A, 0x5C)

    doc.save(path)


# ---------- Soluzioni ----------

def build_solutions(path_pdf, all_versions):
    doc = SimpleDocTemplate(
        path_pdf, pagesize=A4,
        leftMargin=1.8 * cm, rightMargin=1.8 * cm,
        topMargin=1.5 * cm, bottomMargin=1.5 * cm,
        title="Soluzioni - Test Stati e Capitali",
    )
    story = []
    title_style = ParagraphStyle(
        "t", fontName="Helvetica-Bold", fontSize=18,
        textColor=white, alignment=TA_CENTER, leading=24,
    )
    h_style = ParagraphStyle(
        "h", fontName="Helvetica-Bold", fontSize=13,
        textColor=BLU_SCURO, leading=18, spaceBefore=10,
    )
    cell_style = ParagraphStyle("c", fontName="Helvetica", fontSize=10.5, leading=14)
    header_style = ParagraphStyle(
        "hh", fontName="Helvetica-Bold", fontSize=11,
        textColor=white, alignment=TA_CENTER,
    )

    banner = Table([[Paragraph("🔑 SOLUZIONI — Test Stati e Capitali d'Asia", title_style)]],
                   colWidths=[17.4 * cm])
    banner.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), BLU_SCURO),
        ("TOPPADDING", (0, 0), (-1, -1), 12),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 12),
    ]))
    story.append(banner)

    for idx, (states, capitals) in enumerate(all_versions, start=1):
        story.append(Paragraph(f"Versione {idx}", h_style))
        # mappa capitale -> lettera in quella versione
        cap_to_letter = {c: LETTERS[i] for i, c in enumerate(capitals)}
        data = [[Paragraph("N°", header_style), Paragraph("Stato", header_style),
                 Paragraph("Capitale corretta", header_style), Paragraph("Lettera", header_style)]]
        for i, s in enumerate(states):
            correct_cap = dict(PAIRS)[s]
            data.append([
                Paragraph(str(i + 1), cell_style),
                Paragraph(s, cell_style),
                Paragraph(correct_cap, cell_style),
                Paragraph(f"<b>{cap_to_letter[correct_cap]}</b>", cell_style),
            ])
        t = Table(data, colWidths=[1.1 * cm, 6.0 * cm, 6.5 * cm, 1.8 * cm], repeatRows=1)
        cmds = [
            ("BACKGROUND", (0, 0), (-1, 0), VERDE),
            ("GRID", (0, 0), (-1, -1), 0.5, VERDE),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("ALIGN", (0, 0), (0, -1), "CENTER"),
            ("ALIGN", (3, 0), (3, -1), "CENTER"),
            ("TOPPADDING", (0, 0), (-1, -1), 3),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ]
        for i in range(len(states)):
            if i % 2 == 0:
                cmds.append(("BACKGROUND", (0, i + 1), (-1, i + 1), VERDE_CHIARO))
        t.setStyle(TableStyle(cmds))
        story.append(t)

    doc.build(story)


# ---------- Main ----------

def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    pdf_dir = os.path.join(OUTPUT_DIR, "PDF")
    docx_dir = os.path.join(OUTPUT_DIR, "DOCX")
    os.makedirs(pdf_dir, exist_ok=True)
    os.makedirs(docx_dir, exist_ok=True)

    all_versions = []
    for v in range(1, N_VERSIONS + 1):
        states, capitals = shuffled_version(seed=1000 + v * 77)
        all_versions.append((states, capitals))
        pdf_path = os.path.join(pdf_dir, f"Test_Stati_Capitali_Versione_{v:02d}.pdf")
        docx_path = os.path.join(docx_dir, f"Test_Stati_Capitali_Versione_{v:02d}.docx")
        build_pdf(v, states, capitals, pdf_path)
        build_docx(v, states, capitals, docx_path)
        print(f"✓ Versione {v:02d} generata (PDF + DOCX)")

    sol_path = os.path.join(OUTPUT_DIR, "Soluzioni_Tutte_Le_Versioni.pdf")
    build_solutions(sol_path, all_versions)
    print(f"✓ Soluzioni generate: {sol_path}")
    print(f"\nFatto! File in: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
