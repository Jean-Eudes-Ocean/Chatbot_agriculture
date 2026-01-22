# services/handlers/handlers_engrais.py

from services.utils import query_db


def handle_engrais(entities):
    sol = None
    culture = None

    # 🌍 Détection du sol
    if entities.get("sols"):
        sol = entities["sols"][0].lower()

    # 🌾 Détection de la culture
    if entities.get("cultures"):
        culture = entities["cultures"][0].lower()

    # -------------------------------------------------------------------
    # 1️⃣ ENGRAIS RECOMMANDÉS PAR TYPE DE SOL
    # -------------------------------------------------------------------
    if sol:
        rows = query_db(
            "SELECT engrais_recommandes FROM sols WHERE LOWER(type_de_sol) LIKE ?",
            (f"%{sol}%",),
        )

        if rows:
            engrais = rows[0]["engrais_recommandes"]
            return {
                "intent": "engrais",
                "sol": sol,
                "response": (
                    f"🌱 **Engrais recommandés pour un sol {sol}**\n\n"
                    f"📋 **Recommandations :**\n{engrais}"
                ),
            }

        return {
            "intent": "engrais",
            "response": (
                f"❌ Aucun engrais trouvé pour le sol **{sol}**.\n\n"
                "👉 **Suggestions :**\n"
                "• Vérifiez l'orthographe du type de sol\n"
                "• Essayez une formulation différente (ex: « sol ferrugineux »)"
            ),
        }

    # -------------------------------------------------------------------
    # 2️⃣ ENGRAIS RECOMMANDÉS PAR CULTURE
    # -------------------------------------------------------------------
    if culture:
        # Rechercher dans la table engrais (pas dans cultures)
        # Utiliser LIKE pour une recherche plus flexible (insensible à la casse et aux variations)
        rows = query_db(
            "SELECT type_engrais, npk, dosage_kg_ha, moment_application, frequence, conseils FROM engrais WHERE LOWER(culture) LIKE ?",
            (f"%{culture}%",),
        )

        if rows:
            # Formater toutes les recommandations d'engrais pour cette culture
            response_text = f"🌿 **Engrais recommandés pour {culture.capitalize()}**\n\n"
            
            for idx, row in enumerate(rows, 1):
                response_text += f"**{idx}. {row.get('type_engrais', 'Engrais')}**\n"
                
                if row.get("npk"):
                    response_text += f"   📊 **Formulation NPK** : {row['npk']}\n"
                if row.get("dosage_kg_ha"):
                    response_text += f"   📏 **Dosage** : {row['dosage_kg_ha']}\n"
                if row.get("moment_application"):
                    response_text += f"   ⏰ **Moment d'application** : {row['moment_application']}\n"
                if row.get("frequence"):
                    response_text += f"   🔄 **Fréquence** : {row['frequence']}\n"
                if row.get("conseils"):
                    response_text += f"   💡 **Conseils** : {row['conseils']}\n"
                
                if idx < len(rows):
                    response_text += "\n"
            
            return {
                "intent": "engrais",
                "culture": culture,
                "response": response_text,
            }

        return {
            "intent": "engrais",
            "response": (
                f"❌ Aucun engrais trouvé pour la culture **{culture}**.\n\n"
                "👉 **Informations :**\n"
                "Cette culture existe peut-être, mais aucune donnée d'engrais n'est enregistrée dans notre base de données."
            ),
        }

    # -------------------------------------------------------------------
    # 3️⃣ Aucun sol ou culture précisé
    # -------------------------------------------------------------------
    return {
        "intent": "engrais",
        "response": (
            "🌾 **Recommandations d'engrais**\n\n"
            "Pour vous recommander un engrais adapté, j'ai besoin d'une précision :\n\n"
            "👉 **Indiquez soit :**\n"
            "• Le **type de sol** (ex: sol ferrugineux, sol sablo-limoneux)\n"
            "• La **culture cultivée** (ex: maïs, riz, mil)\n\n"
            "**Exemples de questions :**\n"
            "• « Quel engrais pour un sol ferrugineux ? »\n"
            "• « Quel engrais pour le maïs ? »\n"
            "• « Recommandations d'engrais pour le riz »"
        ),
    }
