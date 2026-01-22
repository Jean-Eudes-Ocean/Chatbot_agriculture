from services.utils import query_db, find_tables_with_columns, get_field, format_response


def handle_periode(entities):
    """
    Handler pour les questions sur les périodes de plantation.
    """
    if entities.get("cultures"):
        culture = entities["cultures"][0]
        
        # Recherche table contenant culture + periode_plantation
        tables = find_tables_with_columns(["culture", "periode_plantation"]) or find_tables_with_columns(["culture", "periode"])
        row = None
        
        if tables:
            table = tables[0]
            row = query_db(
                f"SELECT * FROM {table} WHERE LOWER(culture) LIKE ?", 
                (f"%{culture.lower()}%",), 
                one=True
            )
        
        if row:
            return {
                "intent": "periode_plantation",
                "culture": get_field(row, "culture"),
                "response": format_response("periode_plantation", row)
            }

    # Fallback si aucune culture détectée
    return {
        "intent": "periode_plantation",
        "response": (
            "🌿 **Période de plantation**\n\n"
            "Pour connaître la période de plantation, veuillez préciser la culture.\n\n"
            "**Exemples de questions :**\n"
            "• « Quand planter le maïs ? »\n"
            "• « Période de plantation du riz »\n"
            "• « Quand semer le mil ? »"
        )
    }
