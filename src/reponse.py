"""
Génération de la réponse avec un LLM (API Groq).

Entrée  : la question + les passages trouvés par recherche.py
Sortie  : une réponse rédigée, basée uniquement sur le cours

La clé API est lue dans le fichier .env (jamais dans le code) :
    GROQ_API_KEY=...

Test rapide depuis la racine du projet :
    python src/reponse.py
"""

import os
from pathlib import Path

from dotenv import load_dotenv
from groq import Groq

load_dotenv(Path(__file__).parent.parent / ".env")

MODELE = "openai/gpt-oss-120b"
INCONNU = "Je n'ai pas trouvé la réponse dans le cours."

CONSIGNES = f"""Tu es l'assistant d'un cours de NLP. Tu réponds à un étudiant.

Règles :
- Utilise uniquement les passages du cours ci-dessous, pas tes connaissances.
- Si les passages ne permettent pas de répondre, écris exactement : {INCONNU}
- Réponds en français, en 2 à 5 phrases simples, en commençant par la réponse directe.
- Après chaque information, cite le passage utilisé sous la forme [1] ou [2].
- Si le message est une simple salutation, salue et propose de poser une question sur le cours.
- Les passages viennent de diapositives : ignore les mots coupés ou mal placés."""


def construire_prompt(question, passages):
    """Assemble les consignes, les passages numérotés et la question."""
    contexte = "\n\n".join(
        f"[{i}] {p['source']}, page {p['page']}\n{p['texte']}"
        for i, p in enumerate(passages, start=1)
    )
    return f"{CONSIGNES}\n\nPassages du cours :\n{contexte}\n\nQuestion : {question}"


def generer(question, passages):
    """Renvoie la réponse du LLM. Lève une exception si l'API ne répond pas."""
    cle = os.getenv("GROQ_API_KEY")
    if not cle:
        raise RuntimeError("GROQ_API_KEY est absente du fichier .env")

    client = Groq(api_key=cle, timeout=30)
    resultat = client.chat.completions.create(
        model=MODELE,
        messages=[{"role": "user", "content": construire_prompt(question, passages)}],
        temperature=0.2,             # peu de hasard : on veut rester fidèle au cours
        max_completion_tokens=1024,
        reasoning_effort="low",      # question simple : raisonnement court
        include_reasoning=False,
    )
    texte = (resultat.choices[0].message.content or "").strip()
    if not texte:
        raise RuntimeError("Le LLM a renvoyé une réponse vide")
    return texte


if __name__ == "__main__":
    from recherche import chercher

    for question in ["C'est quoi TF-IDF ?", "C'est quoi le NER ?",
                     "Quelle est la capitale du Maroc ?"]:
        passages = chercher(question)
        print(f"Question : {question}")
        print(generer(question, passages) if passages else INCONNU)
        print()