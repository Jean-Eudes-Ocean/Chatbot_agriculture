# alertes_meteo.py

"""
Module d'analyse des risques météorologiques pour l'agriculture.
Il reçoit un dictionnaire météo (OpenWeatherMap) et renvoie une liste d'alertes.
"""

def analyser_alertes(meteo):
    """
    Analyse les données météo et génère des alertes agricoles.
    Paramètre:
        meteo : dict avec les clés :
            - temperature
            - humidite
            - vent
            - description
    Retour:
        Liste de messages d'alertes (0, 1 ou plusieurs).
    """
    alertes = []

    # --- Extraction sécurisée ---
    temp = meteo.get("temperature", None)
    hum = meteo.get("humidite", None)
    vent = meteo.get("vent", None)
    description = (meteo.get("description") or "").lower()

    # --- Analyse pluie ---
    pluie_mm = meteo.get("pluviometrie", 0)  # Pluviométrie en mm (si disponible)
    
    if "pluie" in description:
        alertes.append("🌧️ **Risque de pluie** : Protégez vos semis et évitez la fertilisation avant la pluie.")

    if "fort" in description and "pluie" in description:
        alertes.append("⛈️ **Forte pluie** : Risque de ruissellement, drainer les parcelles sensibles.")
    
    # --- Détection inondation (pluie excessive) ---
    if pluie_mm > 50:
        alertes.append("🌊 **Risque d'inondation** : Pluie excessive détectée ({:.1f} mm). Évacuez les zones basses et protégez les cultures sensibles.".format(pluie_mm))
    elif pluie_mm > 30:
        alertes.append("🌧️ **Pluie très forte** : Risque de ruissellement important. Vérifiez le drainage et protégez les cultures fragiles.")

    # --- Analyse chaleur extrême ---
    if temp is not None and temp >= 38:
        alertes.append("🔥 **Chaleur extrême** : Irriguation recommandée tôt le matin. Évitez les travaux à midi.")

    # --- Analyse sécheresse ---
    if hum is not None and hum <= 20:
        alertes.append("💨 **Sécheresse potentielle** : Augmentez la fréquence d'arrosage et utilisez du paillage.")

    # --- Analyse vent violent ---
    if vent is not None and vent >= 10:
        alertes.append("🌬️ **Vent violent** : Risque de chute des plantes hautes. Renforcez les tuteurs.")

    # --- Aucun risque détecté ---
    if len(alertes) == 0:
        return ["✔️ Aucune alerte météo détectée. Conditions normales."]

    return alertes
