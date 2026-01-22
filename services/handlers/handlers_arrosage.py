from services.utils import get_field, query_db


def handle_arrosage(entities):
    """
    Handler pour les questions sur l'arrosage des cultures.
    """
    if entities.get("cultures"):
        culture = entities["cultures"][0].lower()
        
        # Recherche dans la base de données
        row = query_db("SELECT * FROM cultures WHERE LOWER(culture) LIKE ?", (f"%{culture}%",), one=True)
        
        if row:
            culture_name = get_field(row, "culture")
            irrigation = get_field(row, "irrigation") or get_field(row, "besoins_eau") or "Information non disponible"
            conseils = get_field(row, "conseils") or ""
            
            # Construction d'une réponse bien formatée
            response = f"💧 **Arrosage pour {culture_name}**\n\n"
            response += f"📋 **Besoins en eau** :\n{irrigation}\n"
            
            if conseils and conseils != irrigation:
                response += f"\n💡 **Conseils supplémentaires** :\n{conseils}"
            
            return {
                "intent": "arrosage_culture",
                "culture": culture_name,
                "response": response
            }
    
    return {
        "intent": "arrosage_culture",
        "response": (
            "💧 Pour connaître les besoins en arrosage, veuillez préciser la culture.\n\n"
            "**Exemples de questions :**\n"
            "• « Quelle fréquence d'arrosage pour le maïs ? »\n"
            "• « Besoins en eau du riz »"
        )
    }
