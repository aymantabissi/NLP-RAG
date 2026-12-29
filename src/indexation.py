"""
Étape 3b — Indexation TF-IDF des passages.

Entrée  : data/passages.json
Sortie  : index/vectoriseur.pkl  (le TfidfVectorizer appris)
          index/matrice.pkl      (les vecteurs TF-IDF de tous les passages)

Lancer depuis la racine du projet (une seule fois, ou après un changement des PDF) :
    python src/indexation.py
"""

import json
from pathlib import Path

import joblib
from sklearn.feature_extraction.text import TfidfVectorizer

from pretraitement import pretraiter_texte

FICHIER_PASSAGES = Path("data/passages.json")
DOSSIER_INDEX = Path("index")


def main():
    with open(FICHIER_PASSAGES, encoding="utf-8") as f:
        passages = json.load(f)

    # Le titre de la slide résume son sujet : on le répète pour lui donner plus de poids
    POIDS_TITRE = 3
    textes = [pretraiter_texte((p["titre"] + " ") * POIDS_TITRE + p["texte"])
              for p in passages]

    # Le prétraitement est déjà fait : TfidfVectorizer découpe seulement sur les espaces
    vectoriseur = TfidfVectorizer(
        ngram_range=(1, 2),       # mots seuls + paires de mots (Partie 3)
        min_df=1,                 # garder les mots rares (petit corpus)
        sublinear_tf=True,        # 1 + log(tf) : limite l'effet des répétitions
        token_pattern=r"\S+",
        lowercase=False,
    )
    matrice = vectoriseur.fit_transform(textes)   # fit UNIQUEMENT sur les passages

    DOSSIER_INDEX.mkdir(exist_ok=True)
    joblib.dump(vectoriseur, DOSSIER_INDEX / "vectoriseur.pkl")
    joblib.dump(matrice, DOSSIER_INDEX / "matrice.pkl")

    print(f"{matrice.shape[0]} passages indexés")
    print(f"{matrice.shape[1]} caractéristiques (mots + bigrammes)")
    print(f"Index sauvegardé dans {DOSSIER_INDEX}/")

    # Contrôle : les 5 termes les plus importants d'un passage
    vocabulaire = vectoriseur.get_feature_names_out()
    exemple = 44 if len(passages) > 44 else 0
    ligne = matrice[exemple].toarray()[0]
    meilleurs = ligne.argsort()[::-1][:5]
    print(f"\nExemple — passage {exemple} : « {passages[exemple]['titre']} »")
    for i in meilleurs:
        print(f"  {vocabulaire[i]:<20} {ligne[i]:.3f}")


if __name__ == "__main__":
    main()