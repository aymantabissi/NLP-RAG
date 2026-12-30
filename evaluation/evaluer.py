"""
Évaluation de la recherche sur des questions dont la page attendue est connue.

Entrée  : evaluation/questions_test.json
Sortie  : scores affichés + evaluation/resultats.json

Lancer depuis la racine du projet :
    python evaluation/evaluer.py
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))
from recherche import chercher  # noqa: E402

DOSSIER = Path(__file__).parent
K = 3


def rang_premier_correct(resultats, attendu):
    """Position (1, 2, 3...) du premier passage attendu, ou None s'il est absent."""
    pages = {(a["source"], a["page"]) for a in attendu}
    for rang, r in enumerate(resultats, start=1):
        if (r["source"], r["page"]) in pages:
            return rang
    return None


def main():
    with open(DOSSIER / "questions_test.json", encoding="utf-8") as f:
        questions = json.load(f)

    rangs, refus, details = [], [], []
    for q in questions:
        resultats = chercher(q["question"], k=K)
        trouves = [f"{r['source']} p.{r['page']} ({r['score']:.2f})" for r in resultats]

        if q["attendu"]:
            rang = rang_premier_correct(resultats, q["attendu"])
            rangs.append(rang)
            etat = f"rang {rang}" if rang else "RATÉ"
        else:                                 # question hors sujet : on attend zéro passage
            refus.append(not resultats)
            etat = "refus OK" if not resultats else "PAS REFUSÉ"

        print(f"{etat:<11} {q['question']}")
        if etat in ("RATÉ", "PAS REFUSÉ"):
            print(f"            trouvé : {', '.join(trouves) or 'rien'}")
        details.append({"question": q["question"], "etat": etat, "trouves": trouves})

    n = len(rangs)
    scores = {
        "questions_cours": n,
        "hit@1": sum(r == 1 for r in rangs) / n,
        f"hit@{K}": sum(r is not None for r in rangs) / n,
        f"MRR@{K}": sum(1 / r for r in rangs if r) / n,
        "questions_hors_sujet": len(refus),
        "refus_corrects": sum(refus) / len(refus),
    }
    print("\n--- Scores ---")
    for nom, valeur in scores.items():
        print(f"{nom:<22} {valeur:.2f}" if isinstance(valeur, float) else f"{nom:<22} {valeur}")

    with open(DOSSIER / "resultats.json", "w", encoding="utf-8") as f:
        json.dump({"scores": scores, "details": details}, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()