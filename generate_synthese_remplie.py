from pathlib import Path

import pymupdf


ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "Tableau synthese.pdf"
OUTPUT = Path(__file__).resolve().parent / "grille_synthese_remplie.pdf"

COMPETENCE_COLUMNS = [
    (255.2, 306.0),
    (306.0, 356.5),
    (356.5, 407.1),
    (407.1, 457.8),
    (457.8, 508.4),
    (508.4, 559.5),
]

TRAINING = [
    ("TP Proxmox : création d'une VM et réseau virtuel", "BTS", (0, 3, 4)),
    ("TP Debian : installation et configuration de base", "BTS", (0, 4)),
    ("TP pfSense : interfaces et filtrage réseau", "BTS", (0, 1, 4)),
    ("Schéma d'architecture et plan d'adressage IP", "BTS", (0, 3)),
    ("VLAN et routage avec Packet Tracer", "BTS", (0, 1, 4)),
    ("Supervision des équipements avec Zabbix", "BTS", (0, 4, 5)),
    ("Visualisation des indicateurs avec Grafana", "BTS", (0, 3, 4)),
    ("Test de courriels en environnement pédagogique avec Mailpit", "BTS", (3, 4)),
    ("GLPI : gestion de parc et suivi de tickets", "BTS", (0, 1, 4)),
    ("Active Directory : comptes, unités d'organisation et GPO", "BTS", (0, 4)),
]

FIRST_YEAR = [
    ("Académie, Maroc : durcissement d'un serveur Linux (stage)", "2025", (0, 4)),
    ("Étude de cas : préparer une migration Debian (non réalisée)", "BTS", ()),
    ("Étude de cas : inventaire serveur (non réalisé)", "BTS", ()),
    ("Stage d'un mois : Java dans un contexte cybersécurité", "1 mois", (3, 5)),
    ("Service civique : inventaire des ordinateurs disponibles", "2025-26", (0,)),
    ("Service civique : installation d'un outil de supervision des PC", "2025-26", (0, 4)),
    ("Service civique : sensibilisation après un courriel de phishing", "2025-26", (1, 5)),
]

SECOND_YEAR = [
    ("Entreprise : durcissement et configuration de postes Windows", "2026-28", (0, 4)),
    ("Entreprise : support réseau et suivi des incidents avec GLPI", "2026-28", (0, 1)),
    ("Entreprise : sauvegarde et procédure de restauration", "2026-28", (0, 3, 4)),
]


def add_rows(page, rows, y_start, row_height):
    for index, (label, period, competencies) in enumerate(rows):
        y0 = y_start + index * row_height
        y1 = y0 + row_height
        text_box = pymupdf.Rect(38.5, y0 + 1.6, 223.5, y1 - 1.5)
        page.insert_textbox(
            text_box,
            label,
            fontname="helv",
            fontsize=5.8,
            lineheight=1.0,
            color=(0.12, 0.12, 0.12),
        )
        page.insert_textbox(
            pymupdf.Rect(226.5, y0 + 1, 254.5, y1 - 1),
            period,
            fontname="helv",
            fontsize=4.8,
            align=pymupdf.TEXT_ALIGN_CENTER,
            color=(0.12, 0.12, 0.12),
        )
        for column_index in competencies:
            left, right = COMPETENCE_COLUMNS[column_index]
            page.insert_textbox(
                pymupdf.Rect(left, y0 + 1, right, y1 - 1),
                "X",
                fontname="hebo",
                fontsize=7,
                align=pymupdf.TEXT_ALIGN_CENTER,
                color=(0.36, 0.13, 0.25),
            )


def main():
    if not SOURCE.is_file():
        raise FileNotFoundError(f"Modèle de synthèse introuvable : {SOURCE}")

    document = pymupdf.open(SOURCE)
    if len(document) != 1:
        raise RuntimeError(f"Le modèle doit comporter une page, trouvé : {len(document)}")
    page = document[0]

    page.insert_text((116, 68), "Rita Rabia", fontname="helv", fontsize=8, color=(0.12, 0.12, 0.12))
    page.insert_text((130, 88), "INSTA CFA de Paris", fontname="helv", fontsize=8, color=(0.12, 0.12, 0.12))
    page.insert_text((151, 107), "https://portfolio-rita-rabia.netlify.app", fontname="helv", fontsize=7, color=(0.12, 0.12, 0.12))
    page.insert_text((468.5, 89), "X", fontname="hebo", fontsize=7, color=(0.12, 0.12, 0.12))

    add_rows(page, TRAINING, 328.37, 19.68)
    add_rows(page, FIRST_YEAR, 533.95, 19.68)
    add_rows(page, SECOND_YEAR, 680.50, 19.68)

    page.insert_text(
        (36, 832),
        "Quatre dernières lignes réservées aux compétences à compléter. Dates exactes et numéro candidat à renseigner.",
        fontname="helv",
        fontsize=6,
        color=(0.35, 0.30, 0.35),
    )

    document.save(OUTPUT, garbage=4, deflate=True)
    print(f"{OUTPUT}: {len(document)} page, 20 réalisations renseignées, 4 lignes finales laissées libres")


if __name__ == "__main__":
    main()
