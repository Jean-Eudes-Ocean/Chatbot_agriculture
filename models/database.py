import sqlite3
import pandas as pd
import os

# --- Connexion à la base SQLite ---
db_path = "agri_data.db"
conn = sqlite3.connect(db_path)
cursor = conn.cursor()


# --- Création des tables ---
cursor.executescript("""
DROP TABLE IF EXISTS cultures;
DROP TABLE IF EXISTS sols;
DROP TABLE IF EXISTS maladies;
DROP TABLE IF EXISTS climat;
DROP TABLE IF EXISTS conseils_generaux;
DROP TABLE IF EXISTS engrais;
DROP TABLE IF EXISTS contexte;
DROP TABLE IF EXISTS historique;

-- ============================
-- TABLE CONTEXTE (mémoire utilisateur)
-- ============================
CREATE TABLE IF NOT EXISTS contexte (
    user_id TEXT,
    cle TEXT,
    valeur TEXT
);

-- ============================
-- TABLE HISTORIQUE
-- ============================
CREATE TABLE IF NOT EXISTS historique (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id TEXT,
    session_id TEXT,
    question TEXT,
    intent TEXT,
    entities TEXT,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- ============================
-- TABLE CULTURES
-- ============================
CREATE TABLE cultures (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    culture TEXT,
    periode_plantation TEXT,
    periode_recolte TEXT,
    type_sol TEXT,
    rendement_moyen_kg_ha TEXT,
    irrigation TEXT,
    sensibilite TEXT,
    conseils TEXT,

    -- 🌱 Ajout 1 : pour INTENT_ARROSAGE
    besoins_eau TEXT,

    -- 🌍 Ajout 2 : pour INTENT_SOL_PAR_CULTURE
    sols_recommandes TEXT
);

-- ============================
-- TABLE SOLS
-- ============================
CREATE TABLE sols (
    id INTEGER PRIMARY KEY,
    type_de_sol TEXT,
    description TEXT,
    texture TEXT,
    capacite_retention_eau TEXT,
    pH_moyen TEXT,
    fertilite TEXT,
    risques TEXT,
    regions_principales TEXT,
    cultures_adaptees TEXT,
    amendements_recommandes TEXT,
    gestion_recommandee TEXT,

    -- 🌾 Ajout 3 : pour INTENT_ENGRAIS_SOL
    engrais_recommandes TEXT
);

-- ============================
-- TABLE MALADIES
-- ============================
CREATE TABLE maladies (
    id INTEGER PRIMARY KEY,
    culture TEXT,
    maladie_ou_parasite TEXT,
    type TEXT,
    symptomes TEXT,
    causes TEXT,
    traitement TEXT,
    prevention TEXT,
    regions_concernees TEXT,
    gravite TEXT,
    periode_favorable TEXT
);

-- ============================
-- TABLE CLIMAT
-- ============================
CREATE TABLE climat (
    id INTEGER PRIMARY KEY,
    region TEXT,
    temperature_moyenne TEXT,
    pluviometrie_annuelle TEXT,
    humidite_moyenne TEXT,
    saison_pluie TEXT,
    saison_seche TEXT,
    risques_meteo_principaux TEXT,
    conseils_agricoles_generaux TEXT,
    stress_hydrique TEXT,
    risque_maladies_fongiques TEXT
);

-- ============================
-- TABLE CONSEILS GENERAUX
-- ============================
CREATE TABLE conseils_generaux (
    id INTEGER PRIMARY KEY,
    theme TEXT,
    sous_theme TEXT,
    conseil TEXT
);

-- ============================
-- TABLE ENGRAIS
-- ============================
CREATE TABLE engrais (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    culture TEXT,
    type_engrais TEXT,
    npk TEXT,
    dosage_kg_ha TEXT,
    moment_application TEXT,
    frequence TEXT,
    conseils TEXT
);
""")

conn.commit()

# --- Importation automatique des CSV ---
csv_folder = "data"

files = {
    "cultures": "cultures.csv",
    "sols": "sols.csv",
    "maladies": "maladies.csv",
    "climat": "climat.csv",
    "conseils_generaux": "conseils_generaux.csv",
    "engrais": "engrais.csv"
}

for table, file_name in files.items():
    file_path = os.path.join(csv_folder, file_name)
    if os.path.exists(file_path):
        print(f"Importation de {file_name} dans la table {table}...")
        df = pd.read_csv(file_path, sep=';')
        df.to_sql(table, conn, if_exists="append", index=False)
    else:
        print(f"⚠️ Fichier {file_name} non trouvé !")

conn.close()
print("✅ Importation terminée avec succès !")
