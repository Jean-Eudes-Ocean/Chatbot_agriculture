from services.utils import query_db



def save_context(user_id, key, value):
    # Supprimer ancienne valeur
    query_db("DELETE FROM contexte WHERE user_id=? AND cle=?", (user_id, key))

    # Ajouter nouvelle valeur
    query_db("INSERT INTO contexte (user_id, cle, valeur) VALUES (?,?,?)", (user_id, key, value))

def save_conversation(user_id, question, intent, entities, session_id=None, response=None):
    """
    Sauvegarde une conversation dans l'historique.
    Si session_id n'est pas fourni, utilise user_id comme session_id.
    Sauvegarde aussi le contexte pour les prochaines questions.
    """
    import json
    import traceback
    # Si session_id n'est pas fourni, utiliser user_id
    if session_id is None:
        session_id = user_id
    
    try:
        # Enregistrer avec la réponse si fournie
        query_db(
            "INSERT INTO historique (user_id, session_id, question, intent, entities, response) VALUES (?,?,?,?,?,?)",
            (user_id, session_id, question, intent, json.dumps(entities) if isinstance(entities, dict) else str(entities), response)
        )
    except Exception as e:
        error_msg = str(e).lower()
        # Si la colonne response n'existe pas encore, utiliser l'ancienne méthode
        if "no such column: response" in error_msg:
            try:
                query_db(
                    "INSERT INTO historique (user_id, session_id, question, intent, entities) VALUES (?,?,?,?,?)",
                    (user_id, session_id, question, intent, json.dumps(entities) if isinstance(entities, dict) else str(entities))
                )
            except Exception as e2:
                traceback.print_exc()
        else:
            traceback.print_exc()
            raise
    
    # Sauvegarder le contexte pour les prochaines questions
    # Sauvegarder les entités importantes (cultures, régions, sols, intent)
    if isinstance(entities, dict):
        # Sauvegarder la culture si présente
        if entities.get("cultures"):
            save_context(user_id, "cultures", json.dumps(entities["cultures"]))
        
        # Sauvegarder la région si présente
        if entities.get("regions"):
            save_context(user_id, "regions", json.dumps(entities["regions"]))
        
        # Sauvegarder le sol si présent
        if entities.get("sols"):
            save_context(user_id, "sols", json.dumps(entities["sols"]))
        
        # Sauvegarder l'intent pour référence future
        if intent and intent != "unknown":
            save_context(user_id, "last_intent", intent)


def get_conversation_history(user_id, limit=50):
    """Récupère l'historique des conversations pour un utilisateur."""
    from services.utils import query_db
    return query_db(
        "SELECT question, intent, timestamp FROM historique WHERE user_id=? ORDER BY timestamp DESC LIMIT ?",
        (user_id, limit)
    )


def clear_context(user_id):
    """
    Supprime tout le contexte et l'historique d'un utilisateur pour démarrer une nouvelle discussion.
    """
    # Supprimer le contexte
    query_db("DELETE FROM contexte WHERE user_id=?", (user_id,))
    
    # Optionnel : supprimer aussi l'historique (décommentez si vous voulez supprimer l'historique aussi)
    # query_db("DELETE FROM historique WHERE user_id=?", (user_id,))
    
    return True