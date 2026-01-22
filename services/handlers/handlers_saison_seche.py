from services.utils import query_db,find_tables_with_any_columns, format_response


def handle_saison_seche(entities):
    """
    Handler pour les conseils pendant la saison sèche.
    """
    tables = find_tables_with_any_columns(["saison_seche", "conseils"])
    conseils_rows = []
    
    for table in tables:
        rows = query_db(f"SELECT * FROM {table}")
        conseils_rows.extend(rows or [])

    if conseils_rows:
        return {
            "intent": "saison_seche",
            "response": format_response("saison_seche", conseils_rows)
        }

    return {
        "intent": "saison_seche",
        "response": (
            "☀️ **Conseils pour la saison sèche**\n\n"
            "📋 **Recommandations générales :**\n\n"
            "• **Paillage** : Protégez le sol avec du paillis pour réduire l'évaporation\n"
            "• **Irrigation contrôlée** : Arrosez de manière optimale et aux bonnes heures\n"
            "• **Variétés résistantes** : Choisissez des variétés adaptées à la sécheresse\n"
            "• **Gestion de l'eau** : Évitez le gaspillage et optimisez l'utilisation de l'eau\n"
            "• **Protection des cultures** : Utilisez des ombrières si nécessaire"
        )
    }

# colle ici le bloc INTENT_SAISON_SECHE