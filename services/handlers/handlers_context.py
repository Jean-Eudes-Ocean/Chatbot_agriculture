import ast
from services.utils import get_last_context

def restore_missing_entities(entities, user_id):
    """
    Si certaines entités n'ont pas été détectées,
    on récupère les valeurs précédentes du contexte.
    """
    last_entities = get_last_context(user_id)

    for key in ("cultures", "regions", "dates", "sols"):
        # Restaurer si l'entité est manquante ET qu'elle existe dans le contexte
        if (not entities.get(key) or len(entities.get(key, [])) == 0) and (key in last_entities):
            val = last_entities.get(key)

            try:
                parsed = ast.literal_eval(val)
                entities[key] = parsed if isinstance(parsed, list) else [val]
            except Exception:
                entities[key] = [val]

    return entities
