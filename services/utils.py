import sqlite3

DB_PATH = "agri_data.db"


def query_db(query, args=(), one=False):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cur = conn.execute(query, args)
    
    # Si c'est une requête de modification (INSERT, UPDATE, DELETE), faire un commit
    query_upper = query.strip().upper()
    if any(query_upper.startswith(cmd) for cmd in ['INSERT', 'UPDATE', 'DELETE', 'CREATE', 'DROP', 'ALTER']):
        conn.commit()
    
    rows = cur.fetchall()
    conn.close()
    result = [dict(row) for row in rows]
    return (result[0] if result else None) if one else result


def get_last_context(user_id):
    rows = query_db("SELECT cle, valeur FROM contexte WHERE user_id=?", (user_id,))
    
    context = {}
    for r in rows:
        context[r["cle"]] = r["valeur"]
    
    return context

# Champ getter insensible à la casse (row est dict)
def get_field(row, *candidates, default=None):
    """
    Retourne la valeur du premier candidat présent comme clé (insensible à la casse)
    Exemple: get_field(row, 'culture', 'Culture') 
    """
    if not row:
        return default
    for cand in candidates:
        for k in row.keys():
            if k.lower() == cand.lower():
                return row[k]
    return default


def format_list_rows(rows, fields_map):
    """
    rows : list of dict rows
    fields_map : list of tuples (label, [candidate_field_names])
    returns a combined response string
    """
    lines = []
    for r in rows:
        parts = []
        for label, candidates in fields_map:
            val = None
            for cand in candidates:
                val = get_field(r, cand)
                if val:
                    break
            if val:
                parts.append(f"{label}: {val}")
        if parts:
            lines.append(" • " + "; ".join(parts))
    return "\n".join(lines) if lines else None


def format_response(intent, data):
    """Formate les réponses du chatbot selon l'intent."""
    # Si data est déjà un dict avec une réponse formatée, la retourner directement
    if isinstance(data, dict) and "response" in data:
        # Ajouter les alertes si présentes
        response = data.get("response", "")
        alertes = data.get("alertes", [])
        if alertes and isinstance(alertes, list) and len(alertes) > 0:
            if isinstance(alertes[0], str) and not alertes[0].startswith("✔️"):
                response += "\n\n⚠️ **Alertes** :\n" + "\n".join(f"• {a}" for a in alertes)
        return response
    
    # Si `data` est une seule ligne, la convertir en liste pour la gestion uniforme
    rows = [data] if isinstance(data, dict) else list(data) if data else []

    # Gestion du cas "Période de plantation"
    if intent == "periode_plantation":
        # Récupérer les données pour la culture
        row = rows[0] if rows else {}
        culture = get_field(row, "culture") or "Culture inconnue"
        periode = get_field(row, "periode_plantation", "periode", "periode_recolte") or "N/A"
        type_sol = get_field(row, "type_sol", "Type_sol", "type_de_sol") or "N/A"
        conseils = get_field(row, "conseils") or get_field(row, "conseils_agricoles_generaux") or "Aucun conseil disponible"

        # Récupérer les engrais recommandés pour cette culture
        engrais = query_db("SELECT type_engrais, npk FROM engrais WHERE culture = ?", (culture,))
        engrais_text = ", ".join([f"{e['type_engrais']} (NPK: {e['npk']})" for e in engrais]) if engrais else "Aucun engrais recommandé."

        response = f"🌾 **Période de plantation pour {culture}**\n\n"
        response += f"📅 **Période idéale** : {periode}\n"
        response += f"🪴 **Type de sol conseillé** : {type_sol}\n"
        if conseils != "Aucun conseil disponible":
            response += f"\n💡 **Conseils** :\n{conseils}\n"
        if engrais_text != "Aucun engrais recommandé.":
            response += f"\n💧 **Engrais recommandés** : {engrais_text}"
        
        return response

    # Gestion du cas "Récolte"
    if intent == "recolte":
        row = rows[0] if rows else {}
        culture = get_field(row, "culture") or "Culture inconnue"
        periode_recolte = get_field(row, "periode_recolte") or "Non spécifiée"
        rendement = get_field(row, "rendement_moyen_kg_ha") or "Non spécifié"
        conseils = get_field(row, "conseils") or "Aucun conseil spécifique"
        
        response = f"🌾 **Récolte de {culture}**\n\n"
        response += f"📅 **Période de récolte recommandée** : {periode_recolte}\n"
        response += f"📊 **Rendement moyen attendu** : {rendement}\n"
        if conseils != "Aucun conseil spécifique":
            response += f"\n💡 **Conseils pour la récolte** :\n{conseils}"
        
        return response


    # Gestion des maladies
    if intent == "maladie":
        if not rows:
            return "🧬 Aucune information sur les maladies trouvée pour cette culture."
        
        text = "🧬 **Maladies et parasites**\n\n"
        for idx, row in enumerate(rows, 1):
            maladie = get_field(row, "maladie_ou_parasite") or "Non renseigné"
            symptomes = get_field(row, "symptomes") or "Non renseigné"
            traitement = get_field(row, "traitement") or "Non renseigné"
            prevention = get_field(row, "prevention") or "Non renseigné"
            gravite = get_field(row, "gravite") or "Non renseigné"
            periode_favorable = get_field(row, "periode_favorable") or "Non renseigné"
            
            text += f"**{idx}. {maladie}**\n"
            if gravite != "Non renseigné":
                text += f"⚠️ Gravité : {gravite}\n"
            text += f"📋 **Symptômes** : {symptomes}\n"
            text += f"💊 **Traitement** : {traitement}\n"
            text += f"🛡️ **Prévention** : {prevention}\n"
            if periode_favorable != "Non renseigné":
                text += f"📅 **Période favorable** : {periode_favorable}\n"
            
            if idx < len(rows):
                text += "\n---\n\n"
        
        return text


    # Gestion des informations sur le sol
    if intent == "sol":
        if not rows:
            return "🌱 Aucune information spécifique sur le sol trouvée."
        
        # Si plusieurs sols, les formater individuellement avec séparation claire
        if len(rows) > 1:
            response = ""  # Le titre sera ajouté par le handler
            
            for idx, row in enumerate(rows, 1):
                type_sol = get_field(row, "type_de_sol", "type_sol", "type") or "Non spécifié"
                cultures = get_field(row, "cultures_adaptees") or "Non spécifié"
                amendements = get_field(row, "amendements_recommandes") or "Non spécifié"
                gestion = get_field(row, "gestion_recommandee", "conseils") or "Non spécifié"
                
                response += f"**{idx}. {type_sol}**\n\n"
                response += f"🌾 **Cultures adaptées** : {cultures}\n"
                if amendements != "Non spécifié":
                    response += f"🪴 **Amendements recommandés** : {amendements}\n"
                if gestion != "Non spécifié":
                    response += f"💡 **Gestion recommandée** : {gestion}\n"
                
                if idx < len(rows):
                    response += "\n---\n\n"
            
            return response
        
        # Un seul sol - format simple
        response = "🌱 **Informations sur le sol**\n\n"
        row = rows[0]
        type_sol = get_field(row, "type_de_sol", "type_sol", "type") or "Non spécifié"
        cultures = get_field(row, "cultures_adaptees") or "Non spécifié"
        amendements = get_field(row, "amendements_recommandes") or "Non spécifié"
        gestion = get_field(row, "gestion_recommandee", "conseils") or "Non spécifié"
        
        response += f"🪴 **Type de sol** : {type_sol}\n"
        response += f"🌾 **Cultures adaptées** : {cultures}\n"
        if amendements != "Non spécifié":
            response += f"📋 **Amendements recommandés** : {amendements}\n"
        if gestion != "Non spécifié":
            response += f"💡 **Gestion recommandée** : {gestion}\n"
        
        return response

    # Gestion des informations sur les engrais (formatage de base, mais généralement géré par le handler)
    if intent == "engrais":
        if not rows:
            return "🌾 Aucune recommandation d'engrais trouvée pour cette culture."
        
        fields_map = [
            ("Type d'engrais", ["type_engrais", "engrais"]),
            ("Formulation NPK", ["npk"]),
            ("Dosage (kg/ha)", ["dosage_kg_ha", "dosage"]),
            ("Moment d'application", ["moment_application"]),
            ("Fréquence", ["frequence"]),
            ("Conseils", ["conseils"])
        ]
        text = format_list_rows(rows, fields_map)
        return text or "🌾 Aucune recommandation d'engrais trouvée pour cette culture."

    # Gestion des conseils de productivité
    if intent in ("conseils", "productivite"):
        fields_map = [("Conseils", ["conseils_productivite", "conseils", "conseils_agricoles_generaux"])]
        text = format_list_rows(rows, fields_map)
        return text or "📌 Aucun conseil spécifique pour améliorer la productivité."

    # Conseils pour la saison sèche
    if intent == "saison_seche":
        row = rows[0] if rows else {}
        conseil = get_field(row, "conseils") or "Paillage, irrigation contrôlée, variétés résistantes."
        return f"☀️ Conseils pour la saison sèche :\n{conseil}"

    # Cas par défaut
    return "🤔 Je n'ai pas encore d'informations détaillées pour cette demande."


def table_columns(table):
    """Retourne la liste des colonnes (noms en minuscules) pour une table donnée."""
    cols = query_db(f"PRAGMA table_info({table})")
    return [c["name"].lower() for c in cols] if cols else []

def find_tables_with_columns(required_cols):
    """
    Retourne la liste des tables contenant toutes les colonnes demandées.
    required_cols : liste de colonnes attendues (insensible à la casse)
    """
    tables = query_db("SELECT name FROM sqlite_master WHERE type='table'")
    if not tables:
        return []
    valid = []
    for t in tables:
        table = t["name"]
        col_names = table_columns(table)
        if all(col.lower() in col_names for col in required_cols):
            valid.append(table)
    return valid

def find_tables_with_any_columns(candidate_cols):
    """
    Retourne la liste de tables contenant au moins une colonne parmi candidate_cols.
    Utile pour rechercher tables 'maladies' qui peuvent utiliser différents noms de colonnes.
    """
    tables = query_db("SELECT name FROM sqlite_master WHERE type='table'")
    if not tables:
        return []
    valid = []
    for t in tables:
        table = t["name"]
        col_names = table_columns(table)
        if any(col.lower() in col_names for col in candidate_cols):
            valid.append(table)
    return valid
