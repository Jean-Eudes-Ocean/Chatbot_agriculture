# services/handlers/handlers_sols.py

from services.utils import query_db
from services.utils import format_response


def handle_sols(entities):
    """
    🔍 Handler pour rechercher les sols adaptés à une culture.
    """

    # 🌾 Vérifie si une culture a été détectée par le NER
    if entities.get("cultures"):
        culture = entities["cultures"][0].lower()

        # Recherche dans la DB (la colonne peut contenir plusieurs cultures séparées)
        rows = query_db(
            """
            SELECT *
            FROM sols
            WHERE LOWER(cultures_adaptees) LIKE ?
            """,
            (f"%{culture}%",),
        )

        # ✔️ Résultats trouvés
        if rows and len(rows) > 0:
            # Formater la réponse avec un en-tête personnalisé
            culture_capitalized = culture.capitalize()
            if len(rows) > 1:
                response = f"🌱 **Sols adaptés pour {culture_capitalized}**\n"
                response += f"*{len(rows)} types de sols trouvés*\n\n"
            else:
                response = f"🌱 **Sol adapté pour {culture_capitalized}**\n\n"
            
            # Utiliser format_response pour le formatage détaillé
            formatted = format_response("sol", rows)
            # Retirer le titre générique si présent et ajouter notre titre personnalisé
            if formatted.startswith("🌱 **Informations sur le sol**"):
                formatted = formatted.replace("🌱 **Informations sur le sol**\n\n", "")
            response += formatted
            
            return {
                "intent": "sols_adaptes_culture",
                "culture": culture,
                "response": response,
            }

        # ❌ Aucun sol n'est compatible
        return {
            "intent": "sols_adaptes_culture",
            "culture": culture,
            "response": (
                f"❌ **Aucun sol adapté trouvé**\n\n"
                f"Aucun type de sol n'a été trouvé comme particulièrement adapté à la culture **{culture}**.\n\n"
                "👉 **Suggestions :**\n"
                "• Essayez une autre culture\n"
                "• Reformulez votre question\n"
                "• Vérifiez l'orthographe de la culture"
            ),
        }

    # ❗ Aucune culture détectée
    return {
        "intent": "sols_adaptes_culture",
        "response": (
            "🌱 **Sols adaptés aux cultures**\n\n"
            "Pour connaître les sols adaptés, veuillez préciser la culture recherchée.\n\n"
            "**Exemples de questions :**\n"
            "• « Quels sols conviennent pour le mil ? »\n"
            "• « Quel type de sol pour le riz ? »\n"
            "• « Sols adaptés au maïs »"
        ),
    }
