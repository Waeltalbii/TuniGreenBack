#!/usr/bin/env python3
"""Génère le chapitre Word (A4) avec les diagrammes UML déjà intégrés."""
from pathlib import Path

from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

OUT = Path(__file__).resolve().parent
NAVY = RGBColor(0x1A, 0x36, 0x5D)
BODY = RGBColor(0x1A, 0x20, 0x2C)
MUTED = RGBColor(0x4A, 0x55, 0x68)


def set_run_font(run, name="Times New Roman", size=12, bold=False, italic=False, color=BODY):
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    run.font.color.rgb = color


def add_paragraph(doc, text, *, size=12, bold=False, italic=False, align="justify", space_after=8, space_before=0, color=BODY, first_line=True):
    p = doc.add_paragraph()
    p.alignment = {
        "justify": WD_ALIGN_PARAGRAPH.JUSTIFY,
        "center": WD_ALIGN_PARAGRAPH.CENTER,
        "left": WD_ALIGN_PARAGRAPH.LEFT,
        "right": WD_ALIGN_PARAGRAPH.RIGHT,
    }[align]
    pf = p.paragraph_format
    pf.space_after = Pt(space_after)
    pf.space_before = Pt(space_before)
    pf.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    if first_line and align == "justify":
        pf.first_line_indent = Cm(0.75)
    run = p.add_run(text)
    set_run_font(run, size=size, bold=bold, italic=italic, color=color)
    return p


def add_heading_styled(doc, text, level=1):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(16 if level == 1 else 12)
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.line_spacing = 1.15
    size = 16 if level == 1 else 13
    run = p.add_run(text)
    set_run_font(run, size=size, bold=True, color=NAVY)
    return p


def shade_cell(cell, hex_color):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), hex_color)
    shd.set(qn("w:val"), "clear")
    tcPr.append(shd)


def set_cell_border(cell):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcBorders = OxmlElement("w:tcBorders")
    for edge in ("top", "left", "bottom", "right"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), "4")
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), "CBD5E0")
        tcBorders.append(el)
    tcPr.append(tcBorders)


def add_table(doc, headers, rows):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = True
    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = ""
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        run = p.add_run(h)
        set_run_font(run, size=11, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF))
        shade_cell(cell, "1A365D")
        set_cell_border(cell)
    for r_i, row in enumerate(rows):
        fill = "F7FAFC" if r_i % 2 == 0 else "FFFFFF"
        for c_i, val in enumerate(row):
            cell = table.rows[r_i + 1].cells[c_i]
            cell.text = ""
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.space_before = Pt(2)
            run = p.add_run(val)
            set_run_font(run, size=11)
            shade_cell(cell, fill)
            set_cell_border(cell)
    doc.add_paragraph()
    return table


def configure_portrait(section):
    section.orientation = WD_ORIENT.PORTRAIT
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.left_margin = Cm(2.0)
    section.right_margin = Cm(2.0)
    section.top_margin = Cm(1.8)
    section.bottom_margin = Cm(1.8)


def configure_landscape(section):
    section.orientation = WD_ORIENT.LANDSCAPE
    section.page_width = Cm(29.7)
    section.page_height = Cm(21.0)
    section.left_margin = Cm(1.4)
    section.right_margin = Cm(1.4)
    section.top_margin = Cm(1.2)
    section.bottom_margin = Cm(1.2)


def add_figure_page(doc, image_path, caption, width_cm):
    """New landscape section, one figure filling the page, then caption."""
    new_section = doc.add_section(WD_ORIENT.LANDSCAPE)
    configure_landscape(new_section)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.first_line_indent = Cm(0)
    run = p.add_run()
    run.add_picture(str(image_path), width=Cm(width_cm))
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.space_before = Pt(4)
    cap.paragraph_format.space_after = Pt(0)
    cap.paragraph_format.first_line_indent = Cm(0)
    run = cap.add_run(caption)
    set_run_font(run, size=11, italic=True, color=NAVY)


def main():
    doc = Document()
    configure_portrait(doc.sections[0])

    # Header / footer
    header = doc.sections[0].header
    hp = header.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = hp.add_run("PFE — Système de gestion du télétravail (Manage Remote)  |  Diagrammes UML corrigés")
    set_run_font(run, size=9, italic=True, color=MUTED)

    footer = doc.sections[0].footer
    fp = footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = fp.add_run("Chapitre analyse fonctionnelle  —  figures intégrées, prêtes pour le rapport")
    set_run_font(run, size=9, color=MUTED)

    add_heading_styled(doc, "Analyse fonctionnelle du système Manage Remote", 1)
    add_paragraph(
        doc,
        "Ce document regroupe les diagrammes UML corrigés du projet de fin d’études, "
        "alignés sur le comportement réel du module Odoo Manage Remote. Les figures "
        "sont déjà insérées en haute résolution : il suffit d’ouvrir ce fichier dans "
        "Microsoft Word. Les pages en orientation paysage sont réservées aux diagrammes "
        "afin d’éviter les flèches illisibles et les intersections.",
        first_line=True,
    )

    add_heading_styled(doc, "1. Diagramme de raffinement des besoins fonctionnels", 1)
    add_paragraph(
        doc,
        "Le raffinement part du besoin global RF0 « Gérer le télétravail » et le décompose "
        "en quatre branches indépendantes. Chaque colonne est reliée uniquement à la "
        "verticale : aucun croisement de flèches. Cette structure corrige les diagrammes "
        "trop denses où les liaisons se superposaient.",
    )
    add_paragraph(
        doc,
        "RF1 — Authentification : s’authentifier (e-mail / mot de passe) et réinitialiser "
        "le mot de passe. RF2 — Demandes de télétravail : création depuis le calendrier, "
        "consultation, approbation, refus, notification e-mail. RF3 — Suivi d’activité : "
        "check-in / check-out, capture des applications et des sites visités avec durées, "
        "liste des présences, rapport d’activités, détails des pauses, reporting. "
        "RF4 — Détection de fraude : détection des scripts (souris / clavier), alerte "
        "locale à l’employé (popup) et alerte à l’administration via le canal Discuss "
        "« Script Alerts ».",
    )

    add_figure_page(
        doc,
        OUT / "diagramme-raffinement.png",
        "Figure 1 — Diagramme de raffinement des besoins fonctionnels (RF0 à RF4).",
        26.6,
    )

    # Back to portrait for commentary after landscape figure
    s = doc.add_section(WD_ORIENT.PORTRAIT)
    configure_portrait(s)

    add_heading_styled(doc, "2. Diagramme de cas d’utilisation global", 1)
    add_paragraph(
        doc,
        "Le cas d’utilisation global reprend les mêmes fonctions, vues du point de vue "
        "des acteurs. La mise en page place l’Employé et l’Agent Desktop à gauche, "
        "l’Administrateur et le Serveur Email à droite. Les associations empruntent des "
        "bus verticaux dédiés ; les relations « include » et « extend » restent dans le "
        "couloir central. Cette organisation élimine les intersections de flèches qui "
        "rendaient le diagramme précédent illisible.",
    )

    add_heading_styled(doc, "2.1 Acteurs", 2)
    add_table(
        doc,
        ["Acteur", "Type", "Rôle observé dans la démo"],
        [
            [
                "Employé",
                "Principal",
                "S’authentifie, pose une demande de télétravail sur le calendrier, reçoit l’alerte locale en cas de script.",
            ],
            [
                "Administrateur",
                "Principal",
                "Consulte les présences et le rapport d’activités, approuve ou refuse une demande, lit le canal Script Alerts.",
            ],
            [
                "Agent Desktop",
                "Système",
                "Capture les applications et sites, détecte les entrées scriptées (ex. cursor_motion) et signale l’incident.",
            ],
            [
                "Serveur Email",
                "Système",
                "Envoie la notification « Remote Work Request: Approved / Rejected » à l’employé.",
            ],
        ],
    )

    add_heading_styled(doc, "2.2 Relations « include » et « extend »", 2)
    add_paragraph(
        doc,
        "« include » : détecter un script inclut l’alerte locale à l’employé et le "
        "signalement dans Discuss ; approuver / refuser une demande inclut l’envoi de "
        "la notification e-mail. « extend » : consulter le rapport d’activités et "
        "consulter les détails des pauses étendent la consultation des présences "
        "(boutons Consulte Activities et View Break Details sur chaque ligne d’attendance).",
        first_line=True,
    )

    add_figure_page(
        doc,
        OUT / "diagramme-cas-utilisation-global.png",
        "Figure 2 — Diagramme de cas d’utilisation global (sans intersection de flèches).",
        26.6,
    )

    s = doc.add_section(WD_ORIENT.PORTRAIT)
    configure_portrait(s)

    add_heading_styled(doc, "3. Correspondance avec la démo fonctionnelle", 1)
    add_table(
        doc,
        ["Écran / flux de la démo", "Élément du diagramme"],
        [
            ["Login Odoo (e-mail / mot de passe)", "RF1.1 / cas S’authentifier"],
            ["Manage Remote → Requests (calendrier)", "RF2.1, RF2.2 / Demander un jour de télétravail"],
            ["Formulaire New Event (dates début / fin)", "RF2.1 — création de la demande"],
            ["Statuts Pending → Approved / Rejected", "RF2.3, RF2.4 / Approuver / Refuser"],
            ["E-mail Remote Work Request: Approved", "RF2.5 / Envoyer une notification e-mail"],
            ["Attendances (check-in, check-out, heures)", "RF3.1, RF3.4 / Consulter les présences"],
            ["Activity Report (apps, sites, durées)", "RF3.2, RF3.3, RF3.5"],
            ["View Break Details", "RF3.6 / Consulter les détails des pauses"],
            ["Reporting", "RF3.7 / Consulter les rapports"],
            ["Popup « automated agent/script »", "RF4.1, RF4.2 / Recevoir une alerte locale"],
            ["Discuss → canal Script Alerts", "RF4.3 / Consulter les alertes de scripts"],
        ],
    )

    add_paragraph(
        doc,
        "Pour coller ces figures dans le rapport principal : sélectionner la figure "
        "en paysage, Copier, puis Coller dans le chapitre correspondant. Conserver "
        "l’orientation paysage de la page si le diagramme devient trop petit en portrait.",
        first_line=True,
        italic=False,
    )
    add_paragraph(
        doc,
        "Source des figures : docs/pfe-remote-work/ (PNG vectorisé à partir des SVG). "
        "Les fichiers SVG restent disponibles si une retouche dans Word ou un outil UML est nécessaire.",
        first_line=True,
        color=MUTED,
        size=11,
    )

    out_path = OUT / "Chapitre-diagrammes-UML-Manage-Remote.docx"
    doc.save(out_path)
    print("Écrit :", out_path, "—", out_path.stat().st_size, "octets")


if __name__ == "__main__":
    main()
