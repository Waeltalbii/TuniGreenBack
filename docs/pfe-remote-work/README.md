# Diagrammes UML — PFE Gestion du Télétravail (Manage Remote)

**Fichier Word à ouvrir directement :**
[`Chapitre-diagrammes-UML-Manage-Remote.docx`](Chapitre-diagrammes-UML-Manage-Remote.docx)
— les deux diagrammes corrigés y sont déjà insérés (pages paysage).

Deux figures également disponibles à coller dans le rapport Word (fond blanc, style académique).

| Fichier | Figure du rapport |
| --- | --- |
| `diagramme-raffinement.png` (et `.svg`) | Diagramme de raffinement des besoins fonctionnels |
| `diagramme-cas-utilisation-global.png` (et `.svg`) | Diagramme de cas d’utilisation global |

Les PNG sont en haute résolution. Dans Word : *Insertion → Images*, puis ajuster la largeur à celle de la page (paysage recommandé).

Pour régénérer après une modification :

```bash
python3 docs/pfe-remote-work/generate_diagrams.py
python3 -c "import cairosvg; from pathlib import Path; b=Path('docs/pfe-remote-work');
cairosvg.svg2png(url=str(b/'diagramme-cas-utilisation-global.svg'), write_to=str(b/'diagramme-cas-utilisation-global.png'), output_width=3150, output_height=1980);
cairosvg.svg2png(url=str(b/'diagramme-raffinement.svg'), write_to=str(b/'diagramme-raffinement.png'), output_width=3150, output_height=1920)"
```

## Corrections par rapport à un diagramme « tout croisé »

- Acteurs à gauche (Employé, Agent Desktop) et à droite (Administrateur, Serveur Email) : les traits d’association restent chacun sur **un bus vertical dédié**, donc ils ne se coupent pas.
- Les «include» / «extend» passent dans le **couloir central**, jamais en diagonale.
- Le raffinement est un arbre en **4 colonnes indépendantes** (RF1 à RF4) sous RF0.

## Alignement sur la démo

Module Odoo **Manage Remote** : authentification, demandes sur calendrier (Pending / Approved / Rejected), Attendances + Activity Report (applications et sites + durées), pauses, détection de scripts (`cursor_motion`) avec popup local et canal Discuss **Script Alerts**, e-mail d’approbation.
