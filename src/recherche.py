"""
Étape 4 — Recherche des passages les plus proches d'une question.

Entrée  : index/vectoriseur.pkl, index/matrice.pkl, data/passages.json
Sortie  : les k passages les plus similaires (similarité cosinus)

Lancer depuis la racine du projet pour poser des questions dans le terminal :
    python src/recherche.py
"""

import json
from pathlib import Path

import joblib
from sklearn.metrics.pairwise import cosine_similarity

from pretraitement import pretraiter_texte

FICHIER_PASSAGES = Path("data/passages.json")
DOSSIER_INDEX = Path("index")
SEUIL_MIN = 0.05   # en dessous, on considère qu'aucun passage ne répond


# Chargement une seule fois, au démarrage
vectoriseur = joblib.load(DOSSIER_INDEX / "vectoriseur.pkl")
matrice = joblib.load(DOSSIER_INDEX / "matrice.pkl")
with open(FICHIER_PASSAGES, encoding="utf-8") as f:
    passages = json.load(f)


def chercher(question, k=3):
    """Retourne les k passages les plus proches, avec leur score cosinus."""
    q = vectoriseur.transform([pretraiter_texte(question)])  # transform, jamais fit
    scores = cosine_similarity(q, matrice)[0]                # un score par passage
    meilleurs = scores.argsort()[::-1][:k]                   # indices triés du + grand au + petit

    resultats = []
    for i in meilleurs:
        if scores[i] < SEUIL_MIN:
            continue
        resultat = dict(passages[i])
        resultat["score"] = float(scores[i])
        resultats.append(resultat)
    return resultats


def afficher(resultats):
    if not resultats:
        print("  Aucun passage pertinent trouvé dans le cours.\n")
        return
    for rang, r in enumerate(resultats, start=1):
        print(f"  {rang}. [{r['score']:.3f}] {r['source']} — page {r['page']}")
        print(f"     {r['titre']}")
        print(f"     {r['texte'][:150]}...\n")


def main():
    print("Recherche dans le cours NLP (tapez 'q' pour quitter)\n")
    while True:
        question = input("Question : ").strip()
        if question.lower() in ("q", "quit", "exit"):
            break
        if question:
            afficher(chercher(question))


if __name__ == "__main__":
    main()