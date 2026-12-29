"""
Étape 2 — Découpage des pages en passages.

Entrée  : data/pages.json     (créé par extraction.py)
Sortie  : data/passages.json  (un passage = un morceau de texte à rechercher)

Lancer depuis la racine du projet :
    python src/decoupage.py
"""

import json
from pathlib import Path

FICHIER_ENTREE = Path("data/pages.json")
FICHIER_SORTIE = Path("data/passages.json")
MAX_MOTS = 120      # au-delà, on coupe la page en plusieurs passages
CHEVAUCHEMENT = 20  # mots répétés entre deux morceaux pour garder le contexte
MIN_MOTS = 10       # en dessous, le passage n'apporte pas assez d'information


def extraire_titre(texte):
    """La première ligne d'une slide est presque toujours son titre."""
    return texte.split("\n")[0].strip()


def couper_en_morceaux(mots):
    """Coupe une liste de mots en morceaux de MAX_MOTS avec chevauchement."""
    if len(mots) <= MAX_MOTS:
        return [mots]
    morceaux = []
    pas = MAX_MOTS - CHEVAUCHEMENT
    for debut in range(0, len(mots), pas):
        morceaux.append(mots[debut:debut + MAX_MOTS])
        if debut + MAX_MOTS >= len(mots):
            break
    return morceaux


def main():
    with open(FICHIER_ENTREE, encoding="utf-8") as f:
        pages = json.load(f)

    passages = []
    for page in pages:
        titre = extraire_titre(page["texte"])
        mots = page["texte"].split()

        for numero, morceau in enumerate(couper_en_morceaux(mots), start=1):
            if len(morceau) < MIN_MOTS:
                continue
            passages.append({
                "id": len(passages),
                "source": page["source"],
                "page": page["page"],
                "morceau": numero,
                "titre": titre,
                "texte": " ".join(morceau),
            })

    with open(FICHIER_SORTIE, "w", encoding="utf-8") as f:
        json.dump(passages, f, ensure_ascii=False, indent=2)

    tailles = [len(p["texte"].split()) for p in passages]
    print(f"{len(pages)} pages -> {len(passages)} passages")
    print(f"Taille des passages : min {min(tailles)}, max {max(tailles)}, "
          f"moyenne {sum(tailles) // len(tailles)} mots")
    print(f"Sauvegardé dans {FICHIER_SORTIE}")


if __name__ == "__main__":
    main()