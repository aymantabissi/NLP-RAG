"""
Étape 3a — Prétraitement du texte.

Ce fichier ne se lance pas seul : il fournit la fonction pretraiter(),
utilisée de la même façon pour les passages (indexation.py)
et pour les questions de l'utilisateur (recherche.py).

Test rapide :
    python src/pretraitement.py
"""

import re
import unicodedata

# Stemming optionnel (Partie 1, slide 37). Nécessite : pip install nltk
UTILISER_STEMMING = False

# Stopwords français. On garde volontairement "ne", "pas", "non", "sans" :
# le cours montre que supprimer la négation peut inverser le sens (Partie 1, slide 12).
STOPWORDS = {
    "le", "la", "les", "l", "un", "une", "des", "de", "du", "d",
    "et", "ou", "a", "au", "aux", "en", "dans", "par", "pour", "sur", "avec",
    "ce", "cet", "cette", "ces", "c", "se", "sa", "son", "ses", "s",
    "il", "elle", "ils", "elles", "on", "je", "j", "tu", "nous", "vous",
    "qui", "que", "qu", "quoi", "est", "sont", "etre", "avoir", "ai", "as",
    "y", "me", "m", "te", "t", "leur", "leurs", "mon", "ma", "mes",
    "plus", "tres", "aussi", "comme", "donc", "mais", "si",
}

# Mots de question : ils décrivent la forme de la question, pas son sujet.
# Sans cette liste, « définition » (rare dans le cours, donc IDF élevé)
# pèse plus lourd que « tfidf » et la recherche se trompe de slide.
MOTS_QUESTION = {
    "definition", "definir", "defini", "definit", "quoi", "comment",
    "quel", "quelle", "quels", "quelles", "pourquoi", "explique",
    "expliquer", "expliquez", "explication", "signifie", "veut", "dire",
    "cest", "svp", "moi", "peux", "peut", "donne", "donner",
}
STOPWORDS |= MOTS_QUESTION

# Écritures différentes d'un même terme du cours -> une seule forme
SYNONYMES = {
    r"\btf[\s\-]?idf\b": "tfidf",
    r"\bbag[\s\-]of[\s\-]words\b": "bow",
    r"\bword[\s\-]?2[\s\-]?vec\b": "word2vec",
    # Le PDF de la Partie 4 coupe certains mots : « CB OW », « C BOW », « S kip-gram »
    r"\bc\s?b\s?o\s?w\b": "cbow",
    r"\bs\s?kip[\s\-]?gram\b": "skipgram",
    r"\bentites? nommees?\b": "ner",
}

if UTILISER_STEMMING:
    from nltk.stem.snowball import FrenchStemmer
    _stemmer = FrenchStemmer()


def enlever_accents(texte):
    """« général » -> « general » : l'utilisateur tape souvent sans accents.
    Supprime aussi les caractères invisibles laissés par certains PDF
    (ex. « TF\\uee55IDF » -> « TFIDF »)."""
    texte = unicodedata.normalize("NFD", texte)
    return "".join(c for c in texte if unicodedata.category(c) not in ("Mn", "Co"))


def pretraiter(texte):
    """Texte brut -> liste de tokens normalisés."""
    texte = texte.lower()                    # 1. minuscules
    texte = enlever_accents(texte)           # 2. accents
    texte = texte.replace("’", "'")          # 3. apostrophe typographique
    for motif, forme in SYNONYMES.items():   # 4. termes du cours unifiés
        texte = re.sub(motif, forme, texte)
    tokens = re.findall(r"[a-z0-9]+", texte)  # 5. tokenisation
    tokens = [t for t in tokens if t not in STOPWORDS]  # 6. stopwords
    if UTILISER_STEMMING:                    # 7. stemming (optionnel)
        tokens = [_stemmer.stem(t) for t in tokens]
    return tokens


def pretraiter_texte(texte):
    """Même chose, mais renvoie une chaîne (format attendu par TfidfVectorizer)."""
    return " ".join(pretraiter(texte))


if __name__ == "__main__":
    exemples = [
        "C'est quoi le TF-IDF ?",
        "Ce film n’est pas intéressant.",
        "Quelle est la différence entre CBOW et Skip-gram ?",
        "Comment fonctionne la reconnaissance des entités nommées ?",
    ]
    for phrase in exemples:
        print(f"{phrase}\n  -> {pretraiter(phrase)}\n")