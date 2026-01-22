# handlers_recolte.py
# -*- coding: utf-8 -*-

from services.utils import query_db, find_tables_with_columns, get_field, format_response


def handle_recolte(entities):
    """
    Handler pour répondre aux questions sur les périodes de récolte.
    Recherche dans la table cultures la colonne periode_recolte.
    """
    if entities.get("cultures"):
        culture = entities["cultures"][0]
        
        # Recherche table contenant culture + periode_recolte
        tables = find_tables_with_columns(["culture", "periode_recolte"]) or find_tables_with_columns(["culture", "periode"])
        row = None
        
        if tables:
            # Essayer la première table correspondante
            table = tables[0]
            culture_lower = culture.lower()
            
            # Recherche flexible : d'abord correspondance exacte
            row = query_db(
                f"SELECT * FROM {table} WHERE LOWER(culture) = ?", 
                (culture_lower,), 
                one=True
            )
            
            # Si pas trouvé, essayer avec LIKE (pour gérer les variations)
            if not row:
                row = query_db(
                    f"SELECT * FROM {table} WHERE LOWER(culture) LIKE ?", 
                    (f"%{culture_lower}%",), 
                    one=True
                )
            
            # Si toujours pas trouvé et que la culture se termine par 's', essayer sans le 's' (pluriel -> singulier)
            if not row and culture_lower.endswith('s'):
                culture_singular = culture_lower[:-1]
                row = query_db(
                    f"SELECT * FROM {table} WHERE LOWER(culture) = ? OR LOWER(culture) LIKE ?", 
                    (culture_singular, f"%{culture_singular}%"), 
                    one=True
                )
        
        if row:
            culture_name = get_field(row, "culture")
            periode_recolte = get_field(row, "periode_recolte") or "Non spécifiée"
            rendement = get_field(row, "rendement_moyen_kg_ha") or "Non spécifié"
            conseils = get_field(row, "conseils") or "Aucun conseil spécifique"
            
            return {
                "intent": "recolte",
                "culture": culture_name,
                "periode_recolte": periode_recolte,
                "rendement": rendement,
                "response": format_response("recolte", row)
            }
    
    # Fallback si aucune culture détectée ou aucune donnée trouvée
    return {
        "intent": "recolte",
        "response": (
            "🌾 **Période de récolte**\n\n"
            "Pour connaître la période de récolte, veuillez préciser la culture.\n\n"
            "**Exemples de questions :**\n"
            "• « Quand récolter le maïs ? »\n"
            "• « Période de récolte du riz »\n"
            "• « Quand cueillir les tomates ? »"
        )
    }

