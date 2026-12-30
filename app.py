"""
Interface de chat (Streamlit).

Lancer depuis la racine du projet :
    python -m streamlit run app.py
"""

import sys
import time
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).parent / "src"))
from recherche import chercher  # noqa: E402  (charge l'index une seule fois)
from reponse import INCONNU, generer  # noqa: E402

st.set_page_config(page_title="Chatbot Cours NLP", page_icon="💬")
st.title("💬 Chatbot du cours NLP")
st.caption("Posez une question sur le cours : TF-IDF, Word2Vec, stemming, précision…")

# Paramètre réglable dans la barre latérale
with st.sidebar:
    st.header("Paramètres")
    k = st.slider("Nombre de passages utilisés", 1, 5, 3)
    if st.button("Effacer la conversation"):
        st.session_state.messages = []


def formater_reponse(resultats):
    """Réponse extractive (secours) : le meilleur passage + les sources."""
    if not resultats:
        return ("Je n'ai trouvé aucun passage du cours qui répond à cette question. "
                "Essayez avec d'autres mots-clés (ex. « tfidf », « cbow », « f1 »).")

    meilleur = resultats[0]
    texte = meilleur["texte"].replace(meilleur["titre"], "", 1).strip()
    reponse = (
        f"**{meilleur['titre']}**\n\n"
        f"{texte}\n\n"
        f"📄 *Source : {meilleur['source']}, page {meilleur['page']} "
        f"(score {meilleur['score']:.2f})*"
    )
    if len(resultats) > 1:
        autres = "\n".join(
            f"- {r['titre']} — {r['source']}, page {r['page']} ({r['score']:.2f})"
            for r in resultats[1:]
        )
        reponse += f"\n\n**Voir aussi :**\n{autres}"
    return reponse


def repondre(question, k):
    """RAG : recherche des passages, puis réponse rédigée par le LLM."""
    resultats = chercher(question, k=k)
    if not resultats:
        return formater_reponse(resultats)
    try:
        texte = generer(question, resultats)
    except Exception as erreur:   # clé absente, pas d'internet, limite atteinte...
        print(f"Erreur LLM : {erreur}")
        return ("⚠️ *Le LLM n'est pas disponible. Voici le passage le plus proche :*\n\n"
                + formater_reponse(resultats))
    if INCONNU in texte:
        return texte
    sources = "\n".join(
        f"- [{i}] {r['titre']} — {r['source']}, page {r['page']}"
        for i, r in enumerate(resultats, start=1)
    )
    return f"{texte}\n\n**📄 Passages consultés :**\n{sources}"


def ecrire_progressivement(texte, delai=0.03):
    """Générateur : renvoie le texte mot par mot (effet « streaming »)."""
    for mot in texte.split(" "):
        yield mot + " "
        time.sleep(delai)


# Historique de la conversation (gardé entre deux messages)
if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["contenu"])

question = st.chat_input("Votre question…")
if question:
    st.session_state.messages.append({"role": "user", "contenu": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner("Je cherche dans le cours…"):
            reponse = repondre(question, k)
        st.write_stream(ecrire_progressivement(reponse))   # affichage mot par mot
    st.session_state.messages.append({"role": "assistant", "contenu": reponse})