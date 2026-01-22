# chatbot.py
# -*- coding: utf-8 -*-

from services.context import save_conversation
from services.utils import format_response, query_db
from services.nlp_engine import get_nlp, get_matcher
from services.nlp_utils import detect_intent, extract_entities

# --- Handlers importés ---
from services.handlers.handlers_arrosage import handle_arrosage
from services.handlers.handlers_meteo import handle_meteo
from services.handlers.handlers_saison_seche import handle_saison_seche
from services.handlers.handlers_engrais import handle_engrais
from services.handlers.handlers_periode import handle_periode
from services.handlers.handlers_recolte import handle_recolte
from services.handlers.handlers_maladie import handle_maladie
from services.handlers.handlers_productivite import handle_productivite
from services.handlers.handlers_sols import handle_sols
from services.handlers.handlers_context import restore_missing_entities
from services.handlers.handlers_salutation import (
    handle_salutation,
    handle_remerciement,
    handle_aurevoir,
)

# ================================
#          CLEANERS
# ================================

import re


# ================================
#   TABLE DE ROUTAGE DES INTENTS
# ================================

INTENT_HANDLERS = {
    "INTENT_PERIODE": handle_periode,
    "INTENT_RECOLTE": handle_recolte,
    "INTENT_MALADIE": handle_maladie,
    "INTENT_SOL": handle_sols,
    "INTENT_SOL_PAR_CULTURE": handle_sols,
    "INTENT_SALUTATION": lambda e: handle_salutation(),
    "INTENT_REMERCIEMENT": lambda e: handle_remerciement(),
    "INTENT_AUREVOIR": lambda e: handle_aurevoir(),
    "INTENT_ENGRAIS": handle_engrais,
    "INTENT_PRODUCTIVITE": handle_productivite,
    "INTENT_SAISON_SECHE": handle_saison_seche,
    "INTENT_ARROSAGE": handle_arrosage,
    "INTENT_METEO": handle_meteo,
}



# Initialisation NLP (spaCy)
nlp = get_nlp()
matcher = get_matcher()

# ================================
#     FONCTION PRINCIPALE
# ================================

def process_question(question, user_id="anonymous", session_id=None):
    """Pipeline complet : intent → extraction → restauration → handler → réponse."""

    question = question.strip()
    
    # Si session_id n'est pas fourni, utiliser user_id
    if session_id is None:
        session_id = user_id

    # Détection automatique de l'intent
    intent, doc = detect_intent(question)
    entities = extract_entities(doc)

    # Si aucun intent détecté, essayer de récupérer l'intent du contexte précédent
    if intent == "INTENT_UNKNOWN":
        from services.utils import get_last_context
        last_context = get_last_context(user_id)
        if last_context.get("last_intent"):
            intent = last_context["last_intent"]
            # Réutiliser le même intent que la question précédente

    # Restauration des entités manquantes via le contexte
    entities = restore_missing_entities(entities, user_id)

    # Note: L'enregistrement dans la base de données se fait dans app.py après avoir obtenu la réponse
    # pour pouvoir enregistrer à la fois la question et la réponse

    # Récupération de la fonction associée
    handler = INTENT_HANDLERS.get(intent)

    if handler:
        # Ajouter le texte original pour certains handlers qui en ont besoin (ex: météo pour détecter prévisions)
        entities["_question_text"] = question.lower()
        result = handler(entities)

        # Formattage de la réponse naturelle en utilisant la nouvelle fonction format_response
        natural_response = format_response(intent, result)

        return {
            "intent": intent,
            "response": natural_response,           # réponse formatée pour l'interface utilisateur
            "raw_response": result,                 # données brutes du handler
            "entities": entities
        }

    # Cas où l'intent est inconnu
    return {
        "intent": "unknown",
        "entities": entities,
        "response": "🤔 Je n'ai pas bien compris. Pouvez-vous reformuler ?"
    }
