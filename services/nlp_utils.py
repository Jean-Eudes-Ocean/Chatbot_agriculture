# chatbot.py
# -*- coding: utf-8 -*-
import sqlite3
import spacy
import time
import difflib
from spacy.matcher import Matcher
from services.constants import CULTURES_LIST, SOLS_KEYWORDS, SOLS_LIST, SYNONYMES_INTENT
from services.nlp_engine import get_matcher, get_nlp
from services.utils import query_db, get_field,table_columns

nlp = get_nlp()
matcher = get_matcher()



def re_tokenize_words(text):
    # simple tokenization: split on spaces and punctuation
    import re
    tokens = re.findall(r"[a-zàâçéèêëîïôûùüÿñæœ0-9]+", text.lower())
    return tokens

# -------------------------
# Intent detection
# -------------------------
def detect_intent(text):
    doc = nlp(text)
    matches = matcher(doc)
    if matches:
        # prendre le label du premier match (le matcher garde l'ordre d'ajout)
        label = nlp.vocab.strings[matches[0][0]]
        return label, doc
    # fallback synonyms -> ajouter mots-clés qui déclenchent nos nouveaux intents
    for token in doc:
        lemma = token.lemma_.lower()
        if lemma in SYNONYMES_INTENT:
            return SYNONYMES_INTENT[lemma], doc

    # heuristiques simples si rien d'autre : chercher mots-clés "arroser", "fréquence", "irrig"
    low = text.lower()
    if any(w in low for w in ["arroser", "arrosage", "irrigat", "irrigation", "fréquence d'arrosage", "fréquence arroser"]):
        return "INTENT_ARROSAGE", doc
    if any(w in low for w in ["récolter", "recolter", "récolte", "recolte", "cueillir", "moissonner", "quand récolter"]):
        return "INTENT_RECOLTE", doc
    if any(w in low for w in ["type de sol", "quel sol", "sablo", "argile", "ferrugineux", "limoneux", "sableux", "sablo-limoneux"]):
        # ambiguous : pourrait être sol adapté ou engrais par sol ; preferer engrais_sol si mot "engrais" présent
        if "engrais" in low or "npk" in low or "fertilis" in low:
            return "INTENT_ENGRAIS_SOL", doc
        return "INTENT_SOL", doc

    return "INTENT_UNKNOWN", doc


# -------------------------
# Response formatting
# -------------------------


def detect_culture(doc):
    """
    Détecte une culture ou un sol mentionné dans la question.
    Retourne {"culture": "..."} ou {"sol": "..."} ou {}.
    """

    tokens = [t.text.lower() for t in doc]

    # --- Détection culture ---
    for token in tokens:
        if token in CULTURES_LIST:
            return {"culture": token}

    # --- Détection sol (avec mots composés) ---
    joined = " ".join(tokens)

    # forme complète : "sol sablo-limoneux"
    for sol in SOLS_LIST:
        if sol in joined:
            return {"sol": sol}

    # forme simple : "sablo-limoneux"
    for sol in SOLS_KEYWORDS:
        if sol in joined:
            return {"sol": sol}

    return {}


# -------------------------
# Entités
# -------------------------
def extract_entities(doc):
    ent = {"cultures": [], "regions": [], "dates": [], "sols": []}
    text = doc.text.lower()

    # Entities from spaCy (LOC / GPE)
    for sp_ent in doc.ents:
        if sp_ent.label_ in ("LOC", "GPE"):
            candidate = sp_ent.text.strip()
            candidate_norm = candidate.replace("-", " ").lower()
            # try to match with any region present in DB
            rows = query_db("SELECT region FROM climat WHERE LOWER(region) LIKE ?", (f"%{candidate_norm}%",))
            if rows:
                ent["regions"].append(rows[0]["region"])
            else:
                ent["regions"].append(candidate)

    # Temporal tokens
    for token in doc:
        if token.lower_ in ["aujourd'hui", "aujourdhui", "demain"]:
            ent["dates"].append(token.lower_)
        elif "week" in token.lower_:
            ent["dates"].append("weekend")

    # Dynamic detection of cultures across all tables that have a 'culture' column
    tables = query_db("SELECT name FROM sqlite_master WHERE type='table'")
    cultures_set = set()
    cultures_map = {}  # Map: lemmatized form -> original culture name
    
    for t in tables:
        table = t["name"]
        cols = table_columns(table)
        if "culture" in cols:
            rows = query_db(f"SELECT DISTINCT culture FROM {table}")
            for r in rows:
                val = get_field(r, "culture")
                if val:
                    cult_lower = str(val).strip().lower()
                    cultures_set.add(cult_lower)
                    # Créer un mapping avec le lemme pour gérer les pluriels
                    # Utiliser spaCy pour lemmatiser le nom de la culture
                    cult_doc = nlp(cult_lower)
                    if cult_doc:
                        # Prendre le lemme du premier token (ou le mot entier si un seul token)
                        cult_lemma = cult_doc[0].lemma_.lower() if len(cult_doc) > 0 else cult_lower
                        cultures_map[cult_lemma] = cult_lower
                        # Aussi ajouter le mot original au mapping
                        cultures_map[cult_lower] = cult_lower

    # match whole words / phrases from text using regex word boundaries (handles multi-word cultures)
    import re
    for cult in cultures_set:
        pattern = r"\b" + re.escape(cult) + r"\b"
        if re.search(pattern, text):
            ent["cultures"].append(cult.capitalize())

    # match using lemmatization for plurals (e.g., "tomates" -> "tomate")
    # Utiliser les tokens du document spaCy pour une meilleure lemmatisation
    for token in doc:
        token_lemma = token.lemma_.lower()
        token_text = token.text.lower()
        
        # Vérifier si le lemme correspond à une culture
        if token_lemma in cultures_map:
            matched_culture = cultures_map[token_lemma].capitalize()
            if matched_culture not in ent["cultures"]:
                ent["cultures"].append(matched_culture)
        
        # Aussi vérifier le texte original (pour les cas où le lemme n'est pas dans le mapping)
        if token_text in cultures_map and token_text not in [c.lower() for c in ent["cultures"]]:
            matched_culture = cultures_map[token_text].capitalize()
            if matched_culture not in ent["cultures"]:
                ent["cultures"].append(matched_culture)
    
    # match whole words from text (backup - pour les cas où la lemmatisation ne fonctionne pas)
    words = re_tokenize_words(text)
    for cult in cultures_set:
        if cult in words and cult.capitalize() not in ent["cultures"]:
            ent["cultures"].append(cult.capitalize())

    # Regions dynamic detection (search all tables for 'region' columns)
    regions_set = set()
    for t in tables:
        table = t["name"]
        cols = table_columns(table)
        if "region" in cols:
            rows = query_db(f"SELECT DISTINCT region FROM {table}")
            for r in rows:
                val = get_field(r, "region")
                if val:
                    regions_set.add(str(val).lower())

    for reg in regions_set:
        reg_norm = reg.replace("-", " ").lower()
        if reg_norm in text or reg in words:
            ent["regions"].append(reg)

    # fuzzy match for regions if none found
    if not ent["regions"]:
        candidates = set()
        region_words = list(regions_set)
        for w in words:
            close = difflib.get_close_matches(w, region_words, n=1, cutoff=0.75)
            if close:
                candidates.add(close[0])
        for c in candidates:
            ent["regions"].append(c)

    # --- NOUVEAU : détection des types de sols à partir de la table sols ---
    soils_set = set()
    if any(t["name"] == "sols" for t in tables):
        rows = query_db("SELECT DISTINCT type_de_sol FROM sols")
        for r in rows:
            val = get_field(r, "type_de_sol")
            if val:
                soils_set.add(str(val).strip().lower())

    for soil in soils_set:
        pattern = r"\b" + re.escape(soil) + r"\b"
        if re.search(pattern, text):
            ent["sols"].append(soil)

    # fuzzy match for soils if none found but a soil-like word present
    if not ent["sols"] and soils_set:
        for w in words:
            close = difflib.get_close_matches(w, list(soils_set), n=1, cutoff=0.7)
            if close and close[0] not in ent["sols"]:
                ent["sols"].append(close[0])

    # cleanup unique + title-case regions, capitalize cultures
    ent["regions"] = list(dict.fromkeys([r.title() for r in ent["regions"] if r]))
    ent["cultures"] = list(dict.fromkeys([c.capitalize() for c in ent["cultures"] if c]))
    ent["dates"] = list(dict.fromkeys(ent["dates"]))
    ent["sols"] = list(dict.fromkeys([s for s in ent["sols"] if s]))
    return ent