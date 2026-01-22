# conseils_meteo.py
# -*- coding: utf-8 -*-

"""
Module de génération de conseils agricoles basés sur les conditions météorologiques.
"""

def generer_conseils(meteo):
    """
    Génère des conseils agricoles personnalisés basés sur les conditions météo.
    
    Args:
        meteo: dict avec temperature, humidite, vent, description
    
    Returns:
        Liste de conseils (strings)
    """
    conseils = []
    
    temp = meteo.get("temperature", None)
    hum = meteo.get("humidite", None)
    vent = meteo.get("vent", None)
    description = (meteo.get("description") or "").lower()
    
    # --- Conseils basés sur la température ---
    if temp is not None:
        if temp >= 38:
            conseils.append({
                "type": "chaleur_extreme",
                "titre": "🌡️ **Chaleur extrême détectée**",
                "conseil": (
                    "💧 **Arrosage intensif recommandé** :\n"
                    "• Arrosez tôt le matin (avant 8h) ou en fin de journée (après 18h)\n"
                    "• Augmentez la fréquence d'arrosage (2-3 fois par jour si nécessaire)\n"
                    "• Utilisez du paillage pour conserver l'humidité du sol\n"
                    "• Évitez les travaux agricoles entre 11h et 16h\n"
                    "• Protégez les jeunes plants avec des ombrières"
                )
            })
        elif temp >= 35:
            conseils.append({
                "type": "chaleur",
                "titre": "🌡️ **Température élevée**",
                "conseil": (
                    "💧 **Arrosage régulier nécessaire** :\n"
                    "• Arrosez matin et soir\n"
                    "• Surveillez l'état d'hydratation des plantes\n"
                    "• Utilisez du paillage pour réduire l'évaporation"
                )
            })
        elif temp <= 15:
            conseils.append({
                "type": "froid",
                "titre": "❄️ **Température fraîche**",
                "conseil": (
                    "🌱 **Protection contre le froid** :\n"
                    "• Réduisez l'arrosage pour éviter le gel\n"
                    "• Protégez les cultures sensibles avec des bâches\n"
                    "• Évitez l'arrosage le soir pour prévenir le gel nocturne"
                )
            })
    
    # --- Conseils basés sur l'humidité ---
    if hum is not None:
        if hum <= 20:
            conseils.append({
                "type": "secheresse",
                "titre": "💨 **Air très sec**",
                "conseil": (
                    "💧 **Irrigation intensive requise** :\n"
                    "• Arrosez abondamment et fréquemment (2-3 fois par jour)\n"
                    "• Utilisez des techniques d'irrigation au goutte-à-goutte\n"
                    "• Appliquez du paillage épais (paille, feuilles, carton)\n"
                    "• Évitez de travailler le sol pour limiter l'évaporation\n"
                    "• Privilégiez l'arrosage le matin et le soir"
                )
            })
        elif hum <= 30:
            conseils.append({
                "type": "humidite_faible",
                "titre": "💨 **Humidité faible**",
                "conseil": (
                    "💧 **Arrosage régulier recommandé** :\n"
                    "• Arrosez quotidiennement\n"
                    "• Utilisez du paillage pour conserver l'humidité\n"
                    "• Surveillez l'état des cultures"
                )
            })
        elif hum >= 80:
            conseils.append({
                "type": "humidite_elevee",
                "titre": "💧 **Humidité élevée**",
                "conseil": (
                    "🌱 **Attention aux maladies fongiques** :\n"
                    "• Réduisez l'arrosage pour éviter l'excès d'humidité\n"
                    "• Assurez une bonne aération des cultures\n"
                    "• Surveillez l'apparition de moisissures\n"
                    "• Espacez les plants pour améliorer la circulation d'air"
                )
            })
    
    # --- Conseils basés sur la pluie ---
    if "pluie" in description:
        if "fort" in description or "orage" in description:
            conseils.append({
                "type": "forte_pluie",
                "titre": "⛈️ **Forte pluie prévue**",
                "conseil": (
                    "🛡️ **Protection des cultures** :\n"
                    "• Protégez les semis fragiles avec des bâches\n"
                    "• Vérifiez le drainage de vos parcelles\n"
                    "• Évitez la fertilisation avant la pluie (risque de lessivage)\n"
                    "• Renforcez les tuteurs des plantes hautes\n"
                    "• Récoltez les fruits mûrs avant la pluie"
                )
            })
        else:
            conseils.append({
                "type": "pluie",
                "titre": "🌧️ **Pluie prévue**",
                "conseil": (
                    "🌱 **Conseils pour la pluie** :\n"
                    "• Réduisez l'arrosage manuel (la pluie suffira)\n"
                    "• Protégez les semis récents si la pluie est forte\n"
                    "• Évitez la fertilisation juste avant la pluie\n"
                    "• Profitez de la pluie pour planter de nouvelles cultures"
                )
            })
    
    # --- Conseils basés sur le vent ---
    if vent is not None:
        if vent >= 10:
            conseils.append({
                "type": "vent_fort",
                "titre": "🌬️ **Vent fort**",
                "conseil": (
                    "🛡️ **Protection contre le vent** :\n"
                    "• Renforcez les tuteurs des plantes hautes (maïs, tomates)\n"
                    "• Installez des brise-vents si possible\n"
                    "• Évitez les travaux de pulvérisation (dérive)\n"
                    "• Protégez les jeunes plants fragiles"
                )
            })
        elif vent >= 6:
            conseils.append({
                "type": "vent_modere",
                "titre": "💨 **Vent modéré**",
                "conseil": (
                    "🌱 **Conseils pour vent modéré** :\n"
                    "• Vérifiez la solidité des tuteurs\n"
                    "• Le vent peut aider à sécher l'excès d'humidité\n"
                    "• Évitez les pulvérisations par temps venteux"
                )
            })
    
    # --- Conseils généraux si conditions normales ---
    if len(conseils) == 0:
        conseils.append({
            "type": "conditions_normales",
            "titre": "✅ **Conditions météo favorables**",
            "conseil": (
                "🌱 **Conseils généraux** :\n"
                "• Conditions météorologiques normales pour l'agriculture\n"
                "• Maintenez un arrosage régulier selon les besoins de vos cultures\n"
                "• C'est un bon moment pour les travaux agricoles\n"
                "• Surveillez régulièrement l'état de vos plantes"
            )
        })
    
    return conseils


def formater_conseils_pour_reponse(conseils):
    """
    Formate les conseils pour l'affichage dans la réponse du chatbot.
    
    Args:
        conseils: Liste de dictionnaires de conseils
    
    Returns:
        String formaté avec tous les conseils
    """
    if not conseils:
        return ""
    
    texte = "\n\n---\n\n📋 **Conseils agricoles** :\n\n"
    
    for conseil in conseils:
        texte += f"{conseil['titre']}\n"
        texte += f"{conseil['conseil']}\n\n"
    
    return texte

