from services.utils import query_db, find_tables_with_any_columns, format_response, table_columns


def handle_productivite(entities):
    """
    Handler pour les questions sur l'amélioration de la productivité.
    """
    if entities.get("cultures"):
        culture = entities["cultures"][0]
        
        # Recherche dans les tables contenant des conseils de productivité
        tables = find_tables_with_any_columns(["conseils_productivite", "conseils", "conseils_agricoles_generaux"])
        results = []
        
        for table in tables:
            if "culture" in table_columns(table):
                rows = query_db(f"SELECT * FROM {table} WHERE LOWER(culture) LIKE ?", (f"%{culture.lower()}%",))
                results.extend(rows or [])

        if results:
            return {
                "intent": "productivite",
                "culture": culture,
                "response": format_response("productivite", results)
            }

    return {
        "intent": "productivite",
        "response": (
            "📈 **Amélioration de la productivité**\n\n"
            "Pour vous donner des conseils spécifiques, veuillez préciser la culture.\n\n"
            "**Exemples de questions :**\n"
            "• « Comment améliorer le rendement du maïs ? »\n"
            "• « Conseils pour augmenter la productivité du riz »\n"
            "• « Productivité du mil »"
        )
    }
