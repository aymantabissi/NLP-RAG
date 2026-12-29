import json
import re
from pathlib import Path
from pypdf import PdfReader

DOSSIER_PDF = Path("data/pdf")
FICHIER_SORTIE = Path("data/pages.json")
MIN_CARACTERS = 30


def nettoyer(texte):
    texte = texte.replace("\u00a0", " ")
    texte = re.sub(r"Hajiba IFRAH.*?\d+/\d+", " ", texte)
    texte = re.sub(r"[ \t]+", " ", texte)
    texte = re.sub(r"\n\s*\n+", "\n", texte)
    return texte.strip()


def extraire_pdf(chemin):
    lecture = PdfReader(chemin)
    pages = []
    for numero, page in enumerate(lecture.pages, start=1):
        texte = nettoyer(page.extract_text() or "")
        pages.append({"source": chemin.stem, "page": numero, "texte": texte})
    return pages


def main():                                   # 1. zid had str
    toutes_les_pages = []                     # 2. o had str
    for chemin in sorted(DOSSIER_PDF.glob("*.pdf")):
        pages = extraire_pdf(chemin)
        vides = [p["page"] for p in pages if len(p["texte"]) < MIN_CARACTERS]
        print(f"{chemin.name} : {len(pages)} pages, {len(vides)} sans texte")   # 3.
        if vides:
            print(f"  -> pages sans texte (images) : {vides}")
        toutes_les_pages.extend(pages)

    utils = [p for p in toutes_les_pages if len(p["texte"]) >= MIN_CARACTERS]

    FICHIER_SORTIE.parent.mkdir(parents=True, exist_ok=True)
    with open(FICHIER_SORTIE, "w", encoding="utf-8") as f:
        json.dump(utils, f, ensure_ascii=False, indent=2)

    print(f"\n{len(utils)} pages sauvegardées dans {FICHIER_SORTIE}")


if __name__ == "__main__":
    main()