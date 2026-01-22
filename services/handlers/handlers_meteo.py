# handlers_meteo.py
# -*- coding: utf-8 -*-

import difflib
from services.constants import ALIAS_VILLES
from meteo_api import get_meteo_data, get_forecast
from services.utils import query_db
from services.alertes_meteo import analyser_alertes
from services.conseils_meteo import generer_conseils, formater_conseils_pour_reponse


# ----------------------------------------------------
# Normalisation intelligente des noms de villes/régions
# ----------------------------------------------------

def normalize_region_name(region: str) -> str:
    """Convertit n'importe quelle forme ('bobo', 'BOBO', 'Bobo-D') en nom officiel."""
    key = region.lower().replace(" ", "").replace("-", "")

    # 1) Alias directs
    if key in ALIAS_VILLES:
        return ALIAS_VILLES[key]

    # 2) Alias simples
    if region.lower() in ALIAS_VILLES:
        return ALIAS_VILLES[region.lower()]

    # 3) Cas spécifiques connus : "Bobo"
    if region.lower().startswith("bobo"):
        return "Bobo-Dioulasso"

    # 4) Aucun changement
    return region


# ----------------------------------------------------
#   Fuzzy match sur toutes les régions de la BDD
# ----------------------------------------------------

def fuzzy_region(region):
    rows = query_db("SELECT DISTINCT region FROM climat")
    regions = [r["region"].lower() for r in rows]

    match = difflib.get_close_matches(region.lower(), regions, n=1, cutoff=0.7)
    return match[0] if match else None


# ----------------------------------------------------
#               Handler METEO principal
# ----------------------------------------------------

def handle_meteo(entities):
    regions = entities.get("regions", [])
    dates = entities.get("dates", [])
    
    # Détecter si l'utilisateur demande des prévisions
    question_text = entities.get("_question_text", "").lower()
    mots_prevision = ["prévision", "prevision", "prévisions", "previsions", "demain", "semaine", "prochain", "futur", "jours", "jour"]
    
    # Vérifier les mots-clés dans la question ou les dates
    demande_previsions = any(mot in question_text for mot in mots_prevision) or \
                        any(mot in str(dates).lower() for mot in mots_prevision)
    
    # Si l'utilisateur mentionne plusieurs jours ou "prévision", utiliser les prévisions
    if demande_previsions:
        return handle_forecast(entities)

    if not regions:
        return {
            "intent": "INTENT_METEO",
            "response": (
                "🌍 **Météo**\n\n"
                "Pour connaître la météo, veuillez préciser une ville du Burkina Faso.\n\n"
                "**Exemples de questions :**\n"
                "• « Quelle est la météo à Ouagadougou ? »\n"
                "• « Météo de Bobo-Dioulasso »\n"
                "• « Conditions météo à Koudougou »"
            )
        }

    # Région principale
    region = regions[0]
    region_query = normalize_region_name(region)

    date = dates[0] if dates else "aujourd'hui"

    # Vérifier si la clé API est configurée
    from config import METEO_API_KEY
    if not METEO_API_KEY:
        return {
            "intent": "INTENT_METEO",
            "response": (
                "❌ **Clé API météo non configurée**\n\n"
                "Pour utiliser les fonctionnalités météo, vous devez configurer votre clé API OpenWeatherMap.\n\n"
                "**Instructions :**\n"
                "1. Obtenez une clé gratuite sur https://openweathermap.org/api\n"
                "2. Définissez la variable d'environnement :\n"
                "   - Windows (PowerShell) : `$env:METEO_API_KEY=\"votre_cle\"`\n"
                "   - Linux/Mac : `export METEO_API_KEY=\"votre_cle\"`\n"
                "3. Redémarrez l'application"
            )
        }

    # --- Récupération météo depuis API ---
    meteo = get_meteo_data(region_query)

    # Si erreur → tentative avec le nom original
    if not meteo or ("error" in meteo):
        # Essayer avec le nom original si différent
        if region_query != region:
            meteo = get_meteo_data(region)
    
    # Si erreur → tentative fuzzy
    if not meteo or ("error" in meteo):
        alt = fuzzy_region(region)
        if alt:
            meteo = get_meteo_data(alt)

    # Si toujours erreur
    if not meteo or ("error" in meteo):
        error_details = meteo.get("details", "") if isinstance(meteo, dict) else ""
        status_code = meteo.get("status_code", "") if isinstance(meteo, dict) else ""
        
        error_msg = f"❌ **Impossible d'obtenir la météo pour {region}**\n\n"
        
        # Ajouter des détails si disponibles
        if error_details:
            error_msg += f"📋 **Détails de l'erreur :**\n{error_details}\n\n"
        
        # Messages spécifiques selon le type d'erreur
        if "Clé API invalide" in error_details or "Invalid API" in error_details:
            error_msg += "🔑 **Solution :**\n"
            error_msg += "• Vérifiez que votre clé API OpenWeatherMap est correcte\n"
            error_msg += "• Assurez-vous que la clé API est activée sur votre compte\n"
            error_msg += "• Obtenez une nouvelle clé sur https://openweathermap.org/api\n\n"
        elif "city not found" in error_details.lower():
            error_msg += "🌍 **Solution :**\n"
            error_msg += "• Essayez un nom de ville différent\n"
            error_msg += "• Utilisez le nom officiel de la ville\n"
            error_msg += "• Exemples : Ouagadougou, Bobo-Dioulasso, Koudougou\n\n"
        else:
            # Suggestions générales
            error_msg += "💡 **Suggestions :**\n"
            error_msg += "• Vérifiez que la clé API météo est configurée\n"
            error_msg += "• Essayez un nom de ville plus précis\n"
            error_msg += "• Vérifiez votre connexion internet\n"
            if status_code:
                error_msg += f"• Code d'erreur HTTP : {status_code}\n"
        
        return {
            "intent": "INTENT_METEO",
            "response": error_msg
        }

    # --- Analyse des alertes météo ---
    alertes = analyser_alertes(meteo)

    # --- Génération des conseils agricoles ---
    conseils = generer_conseils(meteo)
    conseils_texte = formater_conseils_pour_reponse(conseils)

    # --- Construction message ---
    ville = meteo.get("ville", region_query)
    msg = f"🌦️ **Météo à {ville}** ({date})\n\n"
    msg += f"📊 **Conditions actuelles :**\n"
    msg += f"• 🌡️ Température : **{meteo.get('temperature')}°C**\n"
    msg += f"• ☁️ Conditions : {meteo.get('description')}\n"
    msg += f"• 💧 Humidité : **{meteo.get('humidite')}%**\n"
    msg += f"• 💨 Vent : **{meteo.get('vent')} m/s**\n"
    
    # Ajouter les conseils au message
    if conseils_texte:
        msg += "\n" + conseils_texte

    return {
        "intent": "INTENT_METEO",
        "region": ville,
        "response": msg,
        "alertes": alertes,
        "conseils": conseils,  # Garder les conseils structurés pour un usage futur
    }


def handle_forecast(entities):
    """
    Handler pour les prévisions météorologiques à plusieurs jours.
    """
    regions = entities.get("regions", [])
    dates = entities.get("dates", [])

    if not regions:
        return {
            "intent": "INTENT_METEO",
            "response": (
                "🌍 **Prévisions météo**\n\n"
                "Pour obtenir les prévisions, veuillez préciser une ville du Burkina Faso.\n\n"
                "**Exemples de questions :**\n"
                "• « Prévisions météo pour Ouagadougou »\n"
                "• « Météo de demain à Bobo-Dioulasso »\n"
                "• « Prévisions pour la semaine à Koudougou »"
            )
        }

    region = regions[0]
    region_query = normalize_region_name(region)
    
    # Déterminer le nombre de jours (par défaut 5)
    jours = 5
    if dates:
        date_str = str(dates[0]).lower()
        if "demain" in date_str:
            jours = 1
        elif "semaine" in date_str or "7" in date_str:
            jours = 5
        elif any(c.isdigit() for c in date_str):
            # Essayer d'extraire un nombre
            import re
            numbers = re.findall(r'\d+', date_str)
            if numbers:
                jours = min(int(numbers[0]), 5)  # Max 5 jours

    # --- Récupération prévisions depuis API ---
    forecast = get_forecast(region_query, jours)

    # Si erreur → tentative fuzzy
    if not forecast or ("error" in forecast):
        alt = fuzzy_region(region)
        if alt:
            forecast = get_forecast(alt, jours)

    # Si toujours erreur
    if not forecast or ("error" in forecast):
        return {
            "intent": "INTENT_METEO",
            "response": f"❌ Impossible d'obtenir les prévisions pour **{region}**. "
                        f"Essayez un nom plus précis."
        }

    # --- Construction message avec prévisions ---
    ville = forecast.get("ville", region_query)
    previsions = forecast.get("previsions", [])
    
    if not previsions:
        return {
            "intent": "INTENT_METEO",
            "response": f"❌ Aucune prévision disponible pour **{ville}**."
        }
    
    msg = f"📅 **Prévisions météo pour {ville}**\n"
    msg += f"*Sur {len(previsions)} jour(s)*\n\n"
    msg += "---\n\n"
    
    for idx, prev in enumerate(previsions, 1):
        date_prev = prev.get("date", "N/A")
        temp = prev.get("temperature", "N/A")
        temp_min = prev.get("temperature_min", "N/A")
        temp_max = prev.get("temperature_max", "N/A")
        desc = prev.get("description", "N/A")
        hum = prev.get("humidite", "N/A")
        pluie = prev.get("pluviometrie", 0)
        
        msg += f"**📆 {date_prev}**\n"
        msg += f"• ☁️ Conditions : {desc}\n"
        msg += f"• 🌡️ Température : {temp}°C (min: {temp_min}°C, max: {temp_max}°C)\n"
        msg += f"• 💧 Humidité : {hum}%\n"
        if pluie > 0:
            msg += f"• 🌧️ Pluie prévue : {pluie} mm\n"
        
        if idx < len(previsions):
            msg += "\n---\n\n"
    
    # Analyse des alertes sur les prévisions
    alertes_prev = []
    conseils_prev = []
    
    for prev in previsions:
        temp_max = prev.get("temperature_max")
        hum = prev.get("humidite")
        pluie = prev.get("pluviometrie", 0)
        desc = prev.get("description", "").lower()
        
        # Créer un dict météo pour chaque jour pour générer des conseils
        meteo_jour = {
            "temperature": prev.get("temperature"),
            "humidite": hum,
            "vent": prev.get("vent"),
            "description": desc
        }
        conseils_jour = generer_conseils(meteo_jour)
        if conseils_jour:
            conseils_prev.append({
                "date": prev.get("date"),
                "conseils": conseils_jour
            })
        
        if temp_max and temp_max >= 38:
            alertes_prev.append(f"🔥 {prev.get('date')} : Chaleur extrême prévue ({temp_max}°C)")
        if hum and hum <= 20:
            alertes_prev.append(f"💨 {prev.get('date')} : Risque de sécheresse (humidité {hum}%)")
        # Détection inondation (pluie excessive)
        if pluie > 50:
            alertes_prev.append(f"🌊 {prev.get('date')} : RISQUE D'INONDATION - Pluie excessive prévue ({pluie} mm)")
        elif pluie > 30:
            alertes_prev.append(f"🌧️ {prev.get('date')} : Pluie très forte prévue ({pluie} mm) - Risque de ruissellement")
        elif pluie > 10:
            alertes_prev.append(f"🌧️ {prev.get('date')} : Forte pluie prévue ({pluie} mm)")
        elif "pluie" in desc and pluie > 0:
            alertes_prev.append(f"🌧️ {prev.get('date')} : Pluie prévue ({pluie} mm)")
    
    # Ajouter les conseils pour les prévisions
    if conseils_prev:
        msg += "\n---\n\n"
        msg += "📋 **Conseils agricoles pour les prochains jours**\n\n"
        for item in conseils_prev[:3]:  # Limiter à 3 jours pour ne pas surcharger
            msg += f"📆 **{item['date']}** :\n"
            for conseil in item['conseils'][:1]:  # Un conseil principal par jour
                msg += f"• {conseil['conseil']}\n"
            msg += "\n"

    return {
        "intent": "INTENT_METEO",
        "region": ville,
        "response": msg,
        "alertes": alertes_prev if alertes_prev else ["✔️ Aucune alerte particulière sur la période."],
        "type": "forecast"
    }
