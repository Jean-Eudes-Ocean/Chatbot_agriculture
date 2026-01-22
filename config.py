import os
from pathlib import Path

# Charger les variables d'environnement depuis un fichier .env si présent
try:
    from dotenv import load_dotenv
    # Chercher le fichier .env dans le répertoire courant
    env_path = Path('.') / '.env'
    if env_path.exists():
        load_dotenv(env_path)
        print("✅ Fichier .env chargé")
except ImportError:
    # python-dotenv n'est pas installé, continuer sans
    pass

DB_PATH = "agri_data.db"
DEBUG = True

# Clé API météo - peut être définie via :
# 1. Fichier .env (recommandé) : créez un fichier .env avec METEO_API_KEY=votre_cle
# 2. Variable d'environnement système
METEO_API_KEY = os.getenv("METEO_API_KEY")

if not METEO_API_KEY:
    print("⚠️  ATTENTION: La clé API météo n'est pas définie.")
    print("   Pour configurer la clé API, choisissez une méthode :")
    print("   1. Créez un fichier .env à la racine du projet avec :")
    print("      METEO_API_KEY=votre_cle_api_ici")
    print("   2. Ou définissez la variable d'environnement :")
    print("      Windows (PowerShell): $env:METEO_API_KEY=\"votre_cle\"")
    print("      Linux/Mac: export METEO_API_KEY=\"votre_cle\"")
    print("   Obtenez une clé gratuite sur: https://openweathermap.org/api")
    # Le système fonctionnera mais les fonctionnalités météo ne seront pas disponibles
