"""
Étape 1 — Extraction du texte des PDF.

Entrée  : data/pdf/*.pdf
Sortie  : data/pages.json

Lancer depuis la racine du projet :
    python src/extraction.py
"""

import json
import re
import subprocess
import tempfile
from pathlib import Path

from pypdf import PdfReader

DOSSIER_PDF = Path("data/pdf")
FICHIER_SORTIE = Path("data/pages.json")
SCRIPT_OCR = Path(__file__).parent / "ocr_windows.ps1"
MIN_CARACTERES = 30
AGRANDISSEMENT = 2   # agrandir l'image aide l'OCR à lire les petits textes


def nettoyer(texte):
    texte = texte.replace("\u00a0", " ")
    texte = re.sub(r"Hajiba IFRAH.*?\d+/\d+", " ", texte)
    texte = re.sub(r"[ \t]+", " ", texte)
    texte = re.sub(r"\n\s*\n+", "\n", texte)
    return texte.strip()


def sans_espaces(texte):
    return re.sub(r"\s+", "", texte)


def reparer_mots(page, texte):
    """Corrige les mots coupés (« s ens » -> « sens »).

    Le mode « layout » de pypdf place bien les espaces, mais mélange les colonnes.
    On garde donc l'ordre du mode normal et on reprend les espaces du mode layout."""
    correct = {}
    for ligne in page.extract_text(extraction_mode="layout").split("\n"):
        ligne = ligne.strip()
        for segment in [ligne, *re.split(r"\s{2,}", ligne)]:
            correct[sans_espaces(segment)] = re.sub(r"\s+", " ", segment)
    lignes = texte.split("\n")
    return "\n".join(correct.get(sans_espaces(l), l) for l in lignes)


def preparer_image(image):
    """Efface le logo (en haut à droite) et le pied de page, puis agrandit."""
    image = image.convert("RGB")
    largeur, hauteur = image.size
    image.paste("white", (int(largeur * 0.81), 0, largeur, int(hauteur * 0.11)))
    image.paste("white", (0, int(hauteur * 0.95), largeur, hauteur))
    return image.resize((largeur * AGRANDISSEMENT, hauteur * AGRANDISSEMENT))


def lire_images(lecture, numeros):
    """OCR des pages sans texte. Renvoie {numéro de page: texte}."""
    with tempfile.TemporaryDirectory() as dossier:
        dossier = Path(dossier)
        for numero in numeros:
            images = [i.image for i in lecture.pages[numero - 1].images]
            if not images:
                continue
            # La diapositive est la plus grande image ; les autres sont des logos
            image = max(images, key=lambda i: i.width * i.height)
            preparer_image(image).save(dossier / f"{numero}.png")

        subprocess.run(
            ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass",
             "-File", str(SCRIPT_OCR), str(dossier)],
            check=True,
        )
        return {int(f.stem): f.read_text(encoding="utf-8")
                for f in dossier.glob("*.txt")}


def extraire_pdf(chemin):
    lecture = PdfReader(chemin)
    textes = {}
    for numero, page in enumerate(lecture.pages, start=1):
        texte = page.extract_text() or ""
        if "Partie_4" in chemin.stem:
            texte = reparer_mots(page, texte)
        textes[numero] = nettoyer(texte)

    vides = [n for n, t in textes.items() if len(t) < MIN_CARACTERES]
    if vides:
        print(f"  {chemin.name} : OCR de {len(vides)} pages...")
        for numero, texte in lire_images(lecture, vides).items():
            textes[numero] = nettoyer(texte)

    return [{"source": chemin.stem, "page": n, "texte": t} for n, t in textes.items()]


def main():
    toutes_les_pages = []
    for chemin in sorted(DOSSIER_PDF.glob("*.pdf")):
        pages = extraire_pdf(chemin)
        vides = [p["page"] for p in pages if len(p["texte"]) < MIN_CARACTERES]
        print(f"{chemin.name} : {len(pages)} pages, {len(vides)} sans texte")
        if vides:
            print(f"  -> pages sans texte : {vides}")
        toutes_les_pages.extend(pages)

    utiles = [p for p in toutes_les_pages if len(p["texte"]) >= MIN_CARACTERES]

    FICHIER_SORTIE.parent.mkdir(parents=True, exist_ok=True)
    with open(FICHIER_SORTIE, "w", encoding="utf-8") as f:
        json.dump(utiles, f, ensure_ascii=False, indent=2)

    print(f"\n{len(utiles)} pages sauvegardées dans {FICHIER_SORTIE}")


if __name__ == "__main__":
    main()