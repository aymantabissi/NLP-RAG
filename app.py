"""
Interface de chat (Streamlit).

Lancer depuis la racine du projet :
    python -m streamlit run app.py
"""

import sys
import time
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

sys.path.insert(0, str(Path(__file__).parent / "src"))
from recherche import chercher  # noqa: E402  (charge l'index une seule fois)
from reponse import INCONNU, generer  # noqa: E402

# Questions prêtes : un clic suffit pour obtenir la réponse
QUESTIONS_PRETES = [
    "Quelles sont les étapes du pipeline NLP ?",
    "C'est quoi un n-gramme ?",
    "C'est quoi le Bag of Words ?",
    "Quelles sont les étapes de TF-IDF ?",
    "C'est quoi Word2Vec ?",
    "Quelle est la différence entre CBOW et Skip-gram ?",
    "C'est quoi le NER ?",
    "C'est quoi le format BIO ?",
    "C'est quoi la précision et le rappel ?",
    "C'est quoi la matrice de confusion ?",
]

st.set_page_config(page_title="Chatbot Cours NLP", page_icon="💬")
st.title("💬 Chatbot du cours NLP")
st.caption("Posez une question sur le cours : TF-IDF, Word2Vec, stemming, précision…")

# Barre latérale : paramètre réglable et questions prêtes
question_cliquee = None
with st.sidebar:
    st.header("Paramètres")
    k = st.slider("Nombre de passages utilisés", 1, 5, 3)
    if st.button("Effacer la conversation"):
        st.session_state.messages = []

    st.header("Questions prêtes")
    for i, question_prete in enumerate(QUESTIONS_PRETES):
        if st.button(question_prete, key=f"question_{i}", width="stretch"):
            question_cliquee = question_prete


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


def defiler_vers_reponse(numero):
    """Fait défiler la page jusqu'à la dernière question et suit la réponse.

    S'arrête à la fin de la réponse, ou dès que l'utilisateur défile lui-même.
    `numero` change à chaque question : le navigateur relance donc le script."""
    components.html(
        f"""<script>
        // question {numero}
        const doc = window.parent.document;
        const debut = Date.now();
        const arreter = () => clearInterval(minuteur);
        const minuteur = setInterval(() => {{
            const messages = doc.querySelectorAll('[data-testid="stChatMessage"]');
            const cible = messages[messages.length - 2];   // la question, puis la réponse
            if (cible) {{
                cible.style.scrollMarginTop = "70px";      // hauteur de l'en-tête
                cible.scrollIntoView({{behavior: "auto", block: "start"}});
            }}
            const app = doc.querySelector('[data-testid="stApp"]');
            const fini = app && app.dataset.testScriptState === "notRunning";
            const duree = Date.now() - debut;
            if ((fini && duree > 2000) || duree > 90000) arreter();
        }}, 400);
        for (const action of ["wheel", "touchmove", "mousedown", "keydown"])
            doc.addEventListener(action, arreter, {{once: true, passive: true}});
        </script>""",
        height=0,
    )


# Historique de la conversation (gardé entre deux messages)
if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["contenu"])

question = st.chat_input("Votre question…") or question_cliquee
if question:
    st.session_state.messages.append({"role": "user", "contenu": question})
    with st.chat_message("user"):
        st.markdown(question)

    defiler_vers_reponse(len(st.session_state.messages))
    with st.chat_message("assistant"):
        with st.spinner("Je cherche dans le cours…"):
            reponse = repondre(question, k)
        st.write_stream(ecrire_progressivement(reponse))   # affichage mot par mot
    st.session_state.messages.append({"role": "assistant", "contenu": reponse})