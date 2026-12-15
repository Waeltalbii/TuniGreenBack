#!/usr/bin/env python3
"""Génère les diagrammes UML du PFE (cas d'utilisation global + raffinement).

Mise en page orthogonale : les associations empruntent des bus verticaux
dédiés (gauche / droite) afin de supprimer les intersections de flèches.
"""
from pathlib import Path

OUT = Path(__file__).resolve().parent

# ---------------------------------------------------------------------------
# Helpers SVG
# ---------------------------------------------------------------------------

def esc(text: str) -> str:
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def tspans(lines, x, y, size=13, fill="#1a202c", weight="normal", anchor="middle", dy0=None):
    if isinstance(lines, str):
        lines = [lines]
    n = len(lines)
    line_h = size + 3
    start = y - (n - 1) * line_h / 2 if dy0 is None else dy0
    parts = []
    for i, line in enumerate(lines):
        yy = start + i * line_h
        parts.append(
            f'<text x="{x}" y="{yy}" text-anchor="{anchor}" '
            f'font-family="DejaVu Sans, Liberation Sans, Arial, sans-serif" '
            f'font-size="{size}" font-weight="{weight}" fill="{fill}">{esc(line)}</text>'
        )
    return "\n".join(parts)


def stick_actor(x, y, name, stereotype=None):
    """Stick figure. (x, y) = centre du torse."""
    head_r = 15
    head_cy = y - 48
    body_top = y - 33
    body_bot = y + 18
    arm_y = y - 8
    parts = [
        f'<circle cx="{x}" cy="{head_cy}" r="{head_r}" fill="none" stroke="#1a202c" stroke-width="2.2"/>',
        f'<line x1="{x}" y1="{body_top}" x2="{x}" y2="{body_bot}" stroke="#1a202c" stroke-width="2.2"/>',
        f'<line x1="{x - 28}" y1="{arm_y}" x2="{x + 28}" y2="{arm_y}" stroke="#1a202c" stroke-width="2.2"/>',
        f'<line x1="{x}" y1="{body_bot}" x2="{x - 22}" y2="{y + 52}" stroke="#1a202c" stroke-width="2.2"/>',
        f'<line x1="{x}" y1="{body_bot}" x2="{x + 22}" y2="{y + 52}" stroke="#1a202c" stroke-width="2.2"/>',
    ]
    label_y = y + 78
    if stereotype:
        parts.append(tspans(stereotype, x, label_y, size=11, fill="#4a5568"))
        parts.append(tspans(name, x, label_y + 16, size=14, weight="bold"))
    else:
        parts.append(tspans(name, x, label_y, size=14, weight="bold"))
    return "\n".join(parts)


def usecase(cx, cy, rx, ry, lines, fill="#FFF8DC"):
    return "\n".join(
        [
            f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" '
            f'fill="{fill}" stroke="#2d3748" stroke-width="1.8"/>',
            tspans(lines, cx, cy + 4, size=12.5, weight="500"),
        ]
    )


def stereo_label(x, y, text, fill="#2b6cb0"):
    return tspans(f"«{text}»", x, y, size=10.5, fill=fill, weight="bold")


def arrow_head(x, y, direction, color, size=10):
    """Open-ish triangle filled, pointing in direction: left/right/up/down."""
    s = size
    if direction == "left":
        pts = f"{x},{y} {x + s},{y - s * 0.45} {x + s},{y + s * 0.45}"
    elif direction == "right":
        pts = f"{x},{y} {x - s},{y - s * 0.45} {x - s},{y + s * 0.45}"
    elif direction == "up":
        pts = f"{x},{y} {x - s * 0.45},{y + s} {x + s * 0.45},{y + s}"
    else:
        pts = f"{x},{y} {x - s * 0.45},{y - s} {x + s * 0.45},{y - s}"
    return f'<polygon points="{pts}" fill="{color}" stroke="{color}" stroke-width="0.5"/>'


def hline(x1, x2, y, color="#1a202c", width=1.7, dash=None):
    dash_attr = f' stroke-dasharray="{dash}"' if dash else ""
    return (
        f'<line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" '
        f'stroke="{color}" stroke-width="{width}" stroke-linecap="round"{dash_attr}/>'
    )


def vline(x, y1, y2, color="#1a202c", width=1.7, dash=None):
    dash_attr = f' stroke-dasharray="{dash}"' if dash else ""
    return (
        f'<line x1="{x}" y1="{y1}" x2="{x}" y2="{y2}" '
        f'stroke="{color}" stroke-width="{width}" stroke-linecap="round"{dash_attr}/>'
    )


def box(x, y, w, h, fill, stroke, sw=1.6, radius=8):
    return (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" ry="{radius}" '
        f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
    )


# ---------------------------------------------------------------------------
# 1. Diagramme de cas d'utilisation global
# ---------------------------------------------------------------------------

def build_usecase_svg() -> str:
    W, H = 2100, 1320
    # System boundary
    sx, sy, sw, sh = 390, 48, 1320, 1200

    # Use-case geometry
    RX, RY = 178, 38
    Lcx = 630  # left column
    Rcx = 1470  # right column
    Lbus = 408  # vertical bus just inside left border
    Rbus = 1692  # vertical bus just inside right border
    Linner = 830  # include/extend bus between left UCs and center
    Rinner = 1270  # include/extend bus between center and right UCs

    # Y positions — left (employé / agent)
    y_auth = 125
    y_demander = 275
    y_calendrier = 390
    y_alerte_loc = 505
    y_capturer = 860
    y_detecter = 975
    y_signaler = 1090

    # Y positions — right (admin / email)
    y_presences = 245
    y_rapport = 360
    y_pauses = 475
    y_reporting = 590
    y_approuver = 730
    y_alertes = 870
    y_email = 1055

    # Actors
    ax_emp, ay_emp = 145, 300
    ax_agent, ay_agent = 145, 990
    ax_adm, ay_adm = 1955, 390
    ax_mail, ay_mail = 1955, 1055

    INC = "#2b6cb0"
    EXT = "#c05621"
    ASSOC = "#1a202c"
    DASH = "7 5"

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        tspans(
            "Diagramme de cas d'utilisation global",
            1050,
            22,
            size=18,
            weight="bold",
            fill="#1a365d",
        ),
        # System
        f'<rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" fill="#ffffff" '
        f'stroke="#1a365d" stroke-width="2.4" rx="4"/>',
        tspans(
            "Système de Gestion du Télétravail  —  Manage Remote",
            1050,
            68,
            size=15,
            weight="bold",
            fill="#1a365d",
        ),
        # Subtle package bands (no extra arrows)
        f'<rect x="{sx + 16}" y="88" width="{sw - 32}" height="76" fill="#ebf4ff" '
        f'stroke="#90cdf4" stroke-width="1" stroke-dasharray="5 4" rx="6"/>',
        tspans("CU1  Authentification", 1050, 102, size=11, fill="#2b6cb0", weight="bold"),
        f'<rect x="{sx + 16}" y="178" width="470" height="370" fill="#e6fffa" '
        f'stroke="#81e6d9" stroke-width="1" stroke-dasharray="5 4" rx="6"/>',
        tspans("CU2  Demandes (côté employé)", 630, 196, size=11, fill="#234e52", weight="bold"),
        f'<rect x="{sx + 16}" y="790" width="470" height="140" fill="#fffaf0" '
        f'stroke="#fbd38d" stroke-width="1" stroke-dasharray="5 4" rx="6"/>',
        tspans("CU3  Capture d'activité", 630, 808, size=11, fill="#c05621", weight="bold"),
        f'<rect x="{sx + 16}" y="930" width="470" height="220" fill="#fff5f5" '
        f'stroke="#feb2b2" stroke-width="1" stroke-dasharray="5 4" rx="6"/>',
        tspans("CU4  Détection de scripts", 630, 958, size=11, fill="#9b2c2c", weight="bold"),
        f'<rect x="1208" y="178" width="480" height="470" fill="#fffaf0" '
        f'stroke="#fbd38d" stroke-width="1" stroke-dasharray="5 4" rx="6"/>',
        tspans("CU3  Suivi d'activité / présences", 1470, 196, size=11, fill="#c05621", weight="bold"),
        f'<rect x="1208" y="668" width="480" height="125" fill="#e6fffa" '
        f'stroke="#81e6d9" stroke-width="1" stroke-dasharray="5 4" rx="6"/>',
        tspans("CU2  Traitement des demandes", 1470, 686, size=11, fill="#234e52", weight="bold"),
        f'<rect x="1208" y="808" width="480" height="125" fill="#fff5f5" '
        f'stroke="#feb2b2" stroke-width="1" stroke-dasharray="5 4" rx="6"/>',
        tspans("CU4  Alertes administration", 1470, 826, size=11, fill="#9b2c2c", weight="bold"),
        f'<rect x="1208" y="990" width="480" height="150" fill="#faf5ff" '
        f'stroke="#d6bcfa" stroke-width="1" stroke-dasharray="5 4" rx="6"/>',
        tspans("Notification email", 1470, 1008, size=11, fill="#553c9a", weight="bold"),
    ]

    # Use cases
    parts += [
        usecase(1050, y_auth, RX, RY, "S'authentifier", "#EBF8FF"),
        usecase(Lcx, y_demander, RX, RY, ["Demander un jour", "de télétravail"]),
        usecase(Lcx, y_calendrier, RX, RY, ["Consulter le calendrier", "des demandes"]),
        usecase(Lcx, y_alerte_loc, RX, RY, ["Recevoir une alerte", "locale (popup)"]),
        usecase(Lcx, y_capturer, RX, RY, ["Capturer l'activité", "(applications / sites)"]),
        usecase(Lcx, y_detecter, RX, RY, ["Détecter un script", "automatisé"]),
        usecase(Lcx, y_signaler, RX, RY, ["Signaler l'alerte", "(canal Script Alerts)"]),
        usecase(Rcx, y_presences, RX, RY, "Consulter les présences"),
        usecase(Rcx, y_rapport, RX, RY, ["Consulter le rapport", "d'activités"]),
        usecase(Rcx, y_pauses, RX, RY, ["Consulter les détails", "des pauses"]),
        usecase(Rcx, y_reporting, RX, RY, "Consulter les rapports"),
        usecase(Rcx, y_approuver, RX, RY, ["Approuver / Refuser", "une demande"]),
        usecase(Rcx, y_alertes, RX, RY, ["Consulter les alertes", "de scripts"]),
        usecase(Rcx, y_email, RX, RY, ["Envoyer une", "notification email"]),
    ]

    # Actors
    parts += [
        stick_actor(ax_emp, ay_emp, "Employé"),
        stick_actor(ax_agent, ay_agent, "Agent Desktop", "«système»"),
        stick_actor(ax_adm, ay_adm, "Administrateur"),
        stick_actor(ax_mail, ay_mail, "Serveur Email", "«système»"),
    ]

    # ----- Associations (orthogonal, dedicated buses, no crossings) -----
    # Auth corridor y=125 : Employé from top, Admin from top — they never cross
    emp_head = ay_emp - 48
    adm_head = ay_adm - 48
    auth_left = 1050 - RX
    auth_right = 1050 + RX
    # Employé -> S'authentifier (up then right along y_auth)
    parts += [
        vline(ax_emp, emp_head - 15, y_auth, ASSOC),
        hline(ax_emp, auth_left, y_auth, ASSOC),
    ]
    # Admin -> S'authentifier (up then left along y_auth)
    parts += [
        vline(ax_adm, adm_head - 15, y_auth, ASSOC),
        hline(auth_right, ax_adm, y_auth, ASSOC),
    ]

    def assoc_left(actor_x, actor_y, uc_cx, uc_cy):
        """Actor on the left → UC on left column via Lbus. Never crosses right-side lines."""
        uc_left = uc_cx - RX
        segs = [hline(actor_x + 32, Lbus, actor_y, ASSOC)]
        if actor_y != uc_cy:
            segs.append(vline(Lbus, actor_y, uc_cy, ASSOC))
        segs.append(hline(Lbus, uc_left, uc_cy, ASSOC))
        return segs

    def assoc_right(actor_x, actor_y, uc_cx, uc_cy):
        """Actor on the right → UC on right column via Rbus."""
        uc_right = uc_cx + RX
        segs = [hline(Rbus, actor_x - 32, actor_y, ASSOC)]
        if actor_y != uc_cy:
            segs.append(vline(Rbus, actor_y, uc_cy, ASSOC))
        segs.append(hline(uc_right, Rbus, uc_cy, ASSOC))
        return segs

    # Employé (left bus) → ses 3 CU — bus partagé, pas d'intersection
    parts += assoc_left(ax_emp, ay_emp, Lcx, y_demander)
    parts += assoc_left(ax_emp, ay_emp, Lcx, y_calendrier)
    parts += assoc_left(ax_emp, ay_emp, Lcx, y_alerte_loc)

    # Agent Desktop → capture / détection / signalement
    parts += assoc_left(ax_agent, ay_agent, Lcx, y_capturer)
    parts += assoc_left(ax_agent, ay_agent, Lcx, y_detecter)
    parts += assoc_left(ax_agent, ay_agent, Lcx, y_signaler)

    # Administrateur → CU de droite
    for y in (y_presences, y_rapport, y_pauses, y_reporting, y_approuver, y_alertes):
        parts += assoc_right(ax_adm, ay_adm, Rcx, y)

    # Serveur Email → Envoyer notification (même hauteur : trait horizontal unique)
    parts += assoc_right(ax_mail, ay_mail, Rcx, y_email)

    # ----- «include» / «extend» on INNER buses (center corridor) -----
    # Left inner bus: Détecter include Recevoir alerte + Signaler
    det_right = Lcx + RX
    alt_right = Lcx + RX
    sig_right = Lcx + RX
    parts += [
        hline(det_right, Linner, y_detecter, INC, 1.6, DASH),
        vline(Linner, y_alerte_loc, y_signaler, INC, 1.6, DASH),
        hline(alt_right, Linner, y_alerte_loc, INC, 1.6, DASH),
        hline(sig_right, Linner, y_signaler, INC, 1.6, DASH),
        arrow_head(alt_right + 1, y_alerte_loc, "left", INC),
        arrow_head(sig_right + 1, y_signaler, "left", INC),
        stereo_label(Linner + 42, (y_detecter + y_alerte_loc) / 2, "include", INC),
        stereo_label(Linner + 42, (y_detecter + y_signaler) / 2 + 10, "include", INC),
    ]

    # Right inner bus top: Rapport / Pauses «extend» Présences
    pres_left = Rcx - RX
    rap_left = Rcx - RX
    pau_left = Rcx - RX
    parts += [
        hline(Rinner, rap_left, y_rapport, EXT, 1.6, DASH),
        hline(Rinner, pau_left, y_pauses, EXT, 1.6, DASH),
        vline(Rinner, y_presences, y_pauses, EXT, 1.6, DASH),
        hline(Rinner, pres_left, y_presences, EXT, 1.6, DASH),
        arrow_head(pres_left - 1, y_presences, "right", EXT),
        stereo_label(Rinner - 42, (y_presences + y_rapport) / 2, "extend", EXT),
        stereo_label(Rinner - 42, (y_rapport + y_pauses) / 2 + 8, "extend", EXT),
    ]

    # Right inner bus bottom: Approuver «include» Envoyer email
    app_left = Rcx - RX
    mail_left = Rcx - RX
    # Use a second inner x slightly left so it does not share the extend bus
    Rinner2 = 1235
    parts += [
        hline(Rinner2, app_left, y_approuver, INC, 1.6, DASH),
        vline(Rinner2, y_approuver, y_email, INC, 1.6, DASH),
        hline(Rinner2, mail_left, y_email, INC, 1.6, DASH),
        arrow_head(mail_left - 1, y_email, "right", INC),
        stereo_label(Rinner2 - 48, (y_approuver + y_email) / 2, "include", INC),
    ]

    # Legend (outside system, bottom)
    ly, lx = 1288, 390
    parts += [
        hline(lx, lx + 46, ly, ASSOC, 1.8),
        tspans("Association", lx + 92, ly + 4, size=12, anchor="start"),
        hline(lx + 210, lx + 256, ly, INC, 1.6, DASH),
        tspans("«include»", lx + 300, ly + 4, size=12, fill=INC, anchor="start"),
        hline(lx + 400, lx + 446, ly, EXT, 1.6, DASH),
        tspans("«extend»", lx + 490, ly + 4, size=12, fill=EXT, anchor="start"),
        tspans(
            "Mise en page : acteurs à gauche / à droite, bus verticaux dédiés — aucune intersection de flèches.",
            1050,
            1310,
            size=11,
            fill="#4a5568",
        ),
    ]

    parts.append("</svg>")
    return "\n".join(parts)


# ---------------------------------------------------------------------------
# 2. Diagramme de raffinement
# ---------------------------------------------------------------------------

def rf_column(x, y, w, header, header_fill, children):
    """Une colonne RF + ses sous-fonctions, connectées verticalement sans croisement."""
    hw = w
    hh = 58
    ch = 52
    gap = 14
    parts = []
    parts.append(box(x, y, hw, hh, header_fill, header_fill, sw=0, radius=8))
    parts.append(tspans(header, x + hw / 2, y + hh / 2 + 5, size=13.5, fill="#ffffff", weight="bold"))
    prev_bottom = y + hh
    child_boxes = []
    cy = y + hh + 28
    for i, (code, label) in enumerate(children):
        parts.append(vline(x + hw / 2, prev_bottom, cy, "#4a5568", 1.5))
        parts.append(box(x + 10, cy, hw - 20, ch, "#ffffff", header_fill, sw=1.8, radius=7))
        # left accent
        parts.append(
            f'<rect x="{x + 10}" y="{cy}" width="7" height="{ch}" fill="{header_fill}" '
            f'rx="7" ry="7"/>'
        )
        parts.append(
            f'<rect x="{x + 14}" y="{cy}" width="6" height="{ch}" fill="{header_fill}"/>'
        )
        parts.append(tspans(code, x + 36, cy + 21, size=11, fill=header_fill, weight="bold", anchor="start"))
        parts.append(tspans(label, x + 36, cy + 39, size=12, fill="#1a202c", anchor="start"))
        prev_bottom = cy + ch
        child_boxes.append((x + hw / 2, cy))
        cy += ch + gap
    return parts, y + hh / 2, prev_bottom


def build_raffinement_svg() -> str:
    W, H = 2100, 1280
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        tspans(
            "Diagramme de raffinement des besoins fonctionnels",
            1050,
            36,
            size=22,
            weight="bold",
            fill="#1a365d",
        ),
        tspans(
            "Système de Gestion du Télétravail (module Odoo Manage Remote)",
            1050,
            62,
            size=14,
            fill="#4a5568",
        ),
    ]

    # RF0
    rf0x, rf0y, rf0w, rf0h = 560, 88, 980, 70
    parts.append(box(rf0x, rf0y, rf0w, rf0h, "#1a365d", "#1a365d", sw=0, radius=10))
    parts.append(
        tspans(
            "RF0  —  Gérer le télétravail",
            1050,
            rf0y + 32,
            size=18,
            fill="#ffffff",
            weight="bold",
        )
    )
    parts.append(
        tspans(
            "Objectif : planifier, suivre et sécuriser le travail à distance",
            1050,
            rf0y + 54,
            size=12,
            fill="#bee3f8",
        )
    )

    # Trunk down to bus
    bus_y = 192
    parts.append(vline(1050, rf0y + rf0h, bus_y, "#1a365d", 2))
    # Horizontal bus to 4 columns
    col_w = 470
    gap = 30
    total = 4 * col_w + 3 * gap
    start_x = (W - total) / 2
    xs = [start_x + i * (col_w + gap) for i in range(4)]
    centers = [x + col_w / 2 for x in xs]
    parts.append(hline(centers[0], centers[-1], bus_y, "#1a365d", 2))

    headers = [
        ("RF1  Authentification", "#2b6cb0"),
        ("RF2  Demandes de télétravail", "#2c7a7b"),
        ("RF3  Suivi d'activité", "#c05621"),
        ("RF4  Détection de fraude", "#9b2c2c"),
    ]
    children = [
        [
            ("RF1.1", "S'authentifier (email / mot de passe)"),
            ("RF1.2", "Réinitialiser le mot de passe"),
        ],
        [
            ("RF2.1", "Créer une demande (calendrier)"),
            ("RF2.2", "Consulter le calendrier des demandes"),
            ("RF2.3", "Approuver une demande"),
            ("RF2.4", "Refuser une demande"),
            ("RF2.5", "Notifier l'employé par email"),
        ],
        [
            ("RF3.1", "Enregistrer check-in / check-out"),
            ("RF3.2", "Capturer les applications + durée"),
            ("RF3.3", "Capturer les sites web + durée"),
            ("RF3.4", "Consulter la liste des présences"),
            ("RF3.5", "Consulter le rapport d'activités"),
            ("RF3.6", "Consulter les détails des pauses"),
            ("RF3.7", "Consulter les rapports (Reporting)"),
        ],
        [
            ("RF4.1", "Détecter les scripts (souris / clavier)"),
            ("RF4.2", "Alerter l'employé (popup local)"),
            ("RF4.3", "Alerter l'admin (canal Script Alerts)"),
        ],
    ]

    col_top = 220
    bottoms = []
    for i in range(4):
        parts.append(vline(centers[i], bus_y, col_top, "#1a365d", 2))
        col_parts, _, bottom = rf_column(
            xs[i], col_top, col_w, headers[i][0], headers[i][1], children[i]
        )
        parts += col_parts
        bottoms.append(bottom)

    # Caption
    parts.append(
        tspans(
            "Chaque colonne est un raffinement indépendant : les liaisons sont uniquement verticales (aucun croisement).",
            1050,
            1225,
            size=13,
            fill="#4a5568",
        )
    )
    parts.append(
        tspans(
            "Aligné sur la démo : Attendances, Activity Report, Requests (calendrier), Approve/Reject, email, Script Alerts.",
            1050,
            1248,
            size=12.5,
            fill="#2b6cb0",
        )
    )
    parts.append("</svg>")
    return "\n".join(parts)


def write_html(svg: str, path: Path, title: str) -> None:
    html = f"""<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="utf-8"/>
  <title>{esc(title)}</title>
  <style>
    html, body {{ margin: 0; padding: 0; background: #fff; }}
    svg {{ display: block; }}
  </style>
</head>
<body>
{svg}
</body>
</html>
"""
    path.write_text(html, encoding="utf-8")


def main() -> None:
    uc = build_usecase_svg()
    rf = build_raffinement_svg()
    (OUT / "diagramme-cas-utilisation-global.svg").write_text(uc, encoding="utf-8")
    (OUT / "diagramme-raffinement.svg").write_text(rf, encoding="utf-8")
    write_html(uc, OUT / "diagramme-cas-utilisation-global.html", "Cas d'utilisation global")
    write_html(rf, OUT / "diagramme-raffinement.html", "Diagramme de raffinement")
    print("SVG/HTML écrits dans", OUT)


if __name__ == "__main__":
    main()
