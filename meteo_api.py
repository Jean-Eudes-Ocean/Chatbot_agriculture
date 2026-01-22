# meteo_api.py
import requests
from config import METEO_API_KEY

API_KEY = METEO_API_KEY

# Vérifier la clé API au chargement du module
if not API_KEY:
    print("⚠️  ATTENTION: Clé API météo non configurée dans meteo_api.py")
    print("   Les fonctionnalités météo ne seront pas disponibles.")

def get_meteo_data(ville):
    """
    Récupère la météo actuelle pour une ville du Burkina Faso.
    Renvoie un dictionnaire prêt à être utilisé par le chatbot.
    """
    if not API_KEY:
        return {
            "error": "Clé API météo non configurée. Définissez la variable d'environnement METEO_API_KEY."
        }
    
    # Essayer d'abord avec le code pays BF
    url = f"https://api.openweathermap.org/data/2.5/weather?q={ville},BF&units=metric&lang=fr&appid={API_KEY}"
    response = requests.get(url)

    # Si erreur 404, essayer sans code pays (certaines villes peuvent être trouvées sans)
    if response.status_code == 404:
        url = f"https://api.openweathermap.org/data/2.5/weather?q={ville}&units=metric&lang=fr&appid={API_KEY}"
        response = requests.get(url)

    if response.status_code != 200:
        # Récupérer le message d'erreur de l'API si disponible
        try:
            error_data = response.json()
            error_message = error_data.get("message", "Erreur inconnue")
            
            # Messages d'erreur spécifiques
            if "Invalid API key" in error_message or "Invalid API Key" in error_message:
                error_message = "Clé API invalide. Vérifiez votre clé API OpenWeatherMap."
            elif "city not found" in error_message.lower():
                error_message = f"Ville '{ville}' non trouvée dans la base de données OpenWeatherMap."
        except:
            error_message = f"Code d'erreur HTTP: {response.status_code}"
        
        return {
            "error": f"Impossible d'obtenir la météo pour {ville}",
            "details": error_message,
            "status_code": response.status_code
        }

    data = response.json()
    resultat = {
        "ville": ville,
        "temperature": data["main"]["temp"],
        "humidite": data["main"]["humidity"],
        "description": data["weather"][0]["description"],
        "vent": data["wind"]["speed"],
        "alerte": None
    }

    desc = resultat["description"].lower()
    if "pluie" in desc:
        resultat["alerte"] = "🌧️ Risque de pluie — pensez à protéger vos cultures."
    elif resultat["temperature"] > 38:
        resultat["alerte"] = "🔥 Chaleur extrême — évitez les travaux en plein soleil."
    elif resultat["humidite"] < 20:
        resultat["alerte"] = "💨 Risque de sécheresse — augmentez l’irrigation."

    return resultat


def get_forecast(ville, jours=5):
    """
    Récupère les prévisions météorologiques pour une ville du Burkina Faso.
    Par défaut, récupère les prévisions sur 5 jours (maximum disponible gratuitement).
    
    Args:
        ville: Nom de la ville
        jours: Nombre de jours de prévision (max 5 pour l'API gratuite)
    
    Returns:
        Dictionnaire avec les prévisions ou erreur
    """
    if not API_KEY:
        return {
            "error": "Clé API météo non configurée. Définissez la variable d'environnement METEO_API_KEY."
        }
    
    # Limiter à 5 jours (limite de l'API gratuite)
    jours = min(jours, 5)
    
    url = f"https://api.openweathermap.org/data/2.5/forecast?q={ville},BF&units=metric&lang=fr&appid={API_KEY}&cnt={jours * 8}"
    response = requests.get(url)
    
    if response.status_code != 200:
        return {"error": f"Impossible d'obtenir les prévisions pour {ville}"}
    
    data = response.json()
    
    # Grouper les prévisions par jour (l'API retourne des prévisions toutes les 3h)
    previsions = []
    jours_vus = set()
    
    for item in data.get("list", []):
        date_str = item["dt_txt"]
        date_jour = date_str.split()[0]  # Extraire juste la date (YYYY-MM-DD)
        
        # Ne garder qu'une prévision par jour (la première de chaque jour)
        if date_jour not in jours_vus:
            jours_vus.add(date_jour)
            previsions.append({
                "date": date_jour,
                "temperature": item["main"]["temp"],
                "temperature_min": item["main"]["temp_min"],
                "temperature_max": item["main"]["temp_max"],
                "humidite": item["main"]["humidity"],
                "description": item["weather"][0]["description"],
                "vent": item["wind"]["speed"],
                "pluviometrie": item.get("rain", {}).get("3h", 0)  # Pluie sur 3h en mm
            })
            
            # Limiter au nombre de jours demandé
            if len(previsions) >= jours:
                break
    
    return {
        "ville": ville,
        "previsions": previsions,
        "nombre_jours": len(previsions)
    }
