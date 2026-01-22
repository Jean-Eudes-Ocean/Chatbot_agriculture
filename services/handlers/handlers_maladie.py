from services.utils import query_db,find_tables_with_any_columns, format_response, table_columns


def handle_maladie(entities):
    """
    Handler pour les questions sur les maladies des cultures.
    """
    if entities.get("cultures"):
        culture = entities["cultures"][0]
        maladies = []
        
        # Recherche dans les tables contenant des informations sur les maladies
        candidate_cols = ["maladie_ou_parasite", "maladie", "parasite", "symptomes", "traitement"]
        tables = find_tables_with_any_columns(candidate_cols)
        
        for table in tables:
            # S'assurer que la table a une colonne 'culture'
            if "culture" not in table_columns(table):
                continue
            rows = query_db(f"SELECT * FROM {table} WHERE LOWER(culture) LIKE ?", (f"%{culture.lower()}%",))
            maladies.extend(rows or [])
        
        if maladies:
            return {
                "intent": "maladie",
                "culture": culture,
                "response": format_response("maladie", maladies)
            }
    
    return {
        "intent": "maladie",
        "response": (
            "🧬 **Informations sur les maladies**\n\n"
            "Pour vous aider, veuillez préciser la culture concernée.\n\n"
            "**Exemples de questions :**\n"
            "• « Quelles maladies affectent le riz ? »\n"
            "• « Comment lutter contre les maladies du maïs ? »\n"
            "• « Maladies du mil »"
        )
    }