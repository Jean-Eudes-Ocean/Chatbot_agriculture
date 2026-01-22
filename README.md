# 🌾 FarmerBot - Chatbot d'Orientation des Agriculteurs

**Projet Tutoré - Agriculture Intelligente**

Un chatbot intelligent développé avec Flask et spaCy pour aider les agriculteurs du Burkina Faso à obtenir des conseils personnalisés sur la gestion de leurs cultures et exploitations agricoles. Le système fournit des informations sur les périodes de plantation, les prévisions météorologiques locales, les méthodes de lutte contre les parasites, et bien plus encore.

## 📋 Table des Matières

- [Fonctionnalités](#fonctionnalités)
- [Installation](#installation)
- [Configuration](#configuration)
- [Utilisation](#utilisation)
- [Structure du Projet](#structure-du-projet)
- [Documentation](#documentation)

## ✨ Fonctionnalités

### 🌱 Conseils Agricoles
- **Périodes de plantation** : Informations sur quand planter chaque culture
- **Périodes de récolte** : Conseils sur les meilleures périodes de récolte
- **Types de sols** : Recommandations de sols adaptés aux cultures
- **Engrais** : Recommandations d'engrais par culture ou type de sol
- **Maladies** : Informations sur les maladies et leurs traitements
- **Arrosage** : Conseils sur la fréquence et la quantité d'arrosage
- **Productivité** : Conseils pour améliorer le rendement

### 🌡️ Météorologie
- **Météo actuelle** : Conditions météorologiques en temps réel
- **Prévisions** : Prévisions météo jusqu'à 5 jours
- **Alertes automatiques** : Alertes pour chaleur, sécheresse, pluie excessive

### 💬 Fonctionnalités de Conversation
- **Historique des discussions** : Sauvegarde automatique de toutes les conversations
- **Nouvelles discussions** : Possibilité de démarrer de nouvelles sessions
- **Contexte intelligent** : Le bot se souvient des informations précédentes

## 🚀 Installation

### Prérequis
- Python 3.8 ou supérieur
- pip (gestionnaire de paquets Python)

### Étapes d'installation

1. **Cloner le projet** (ou télécharger les fichiers)

2. **Créer un environnement virtuel** (recommandé)
```bash
python -m venv venv
```

3. **Activer l'environnement virtuel**
   - Sur Windows :
     ```bash
     venv\Scripts\activate
     ```
   - Sur Linux/Mac :
     ```bash
     source venv/bin/activate
     ```

4. **Installer les dépendances**
```bash
pip install -r requirements.txt
```

5. **Télécharger le modèle linguistique spaCy (français)**
```bash
python -m spacy download fr_core_news_sm
```

6. **Initialiser la base de données**
```bash
python models/database.py
```

7. **Migrer la base de données** (pour ajouter les colonnes nécessaires)
```bash
python migrate_database.py
```

## ⚙️ Configuration

### Clé API Météo

Pour utiliser les fonctionnalités météorologiques, vous devez obtenir une clé API gratuite depuis [OpenWeatherMap](https://openweathermap.org/api).

#### 🚀 Méthode Rapide (Recommandée)

**Utilisez le script interactif** :
```bash
python setup_api_key.py
```

Le script vous guidera pour créer automatiquement le fichier `.env` avec votre clé API.

#### 📝 Méthode Manuelle

**Option 1 : Fichier .env (Le plus simple)**

1. Créez un fichier `.env` à la racine du projet
2. Ajoutez votre clé API :
   ```
   METEO_API_KEY=votre_cle_api_ici
   ```
3. Installez python-dotenv :
   ```bash
   pip install python-dotenv
   ```
4. Redémarrez l'application

**Option 2 : Variable d'environnement**

**Sur Windows (PowerShell) :**
```powershell
$env:METEO_API_KEY="votre_cle_api_ici"
```

**Sur Linux/Mac :**
```bash
export METEO_API_KEY="votre_cle_api_ici"
```

> 📝 **Note** : Sans clé API, le chatbot fonctionnera mais les fonctionnalités météo ne seront pas disponibles.

📖 **Guide détaillé** : Voir [CONFIGURATION_API.md](CONFIGURATION_API.md) pour plus de détails et dépannage.

## 🎯 Utilisation

### Démarrer l'application

```bash
python app.py
```

L'application sera accessible à l'adresse : `http://localhost:5000`

### Exemples de questions

- "Quand planter le maïs ?"
- "Quelle est la météo à Ouagadougou ?"
- "Quels engrais pour le mil ?"
- "Quand récolter les tomates ?"
- "Quel sol pour le riz ?"
- "Prévisions météo pour la semaine"
- "Comment lutter contre les maladies du riz ?"
- "Comment améliorer le rendement du maïs ?"


## 📁 Structure du Projet

```
chatbot_agriculteur/
│
├── app.py                      # Application Flask principale
├── config.py                   # Configuration (clés API, etc.)
├── meteo_api.py                # API météorologique
├── migrate_database.py          # Script de migration de la base de données
├── requirements.txt             # Dépendances Python
├── README.md                    # Ce fichier
├── CONFIGURATION.md             # Guide de configuration
│
├── data/                        # Données CSV pour la base de données
│   ├── cultures.csv
│   ├── sols.csv
│   ├── maladies.csv
│   ├── engrais.csv
│   ├── climat.csv
│   └── conseils_generaux.csv
│
├── models/                      # Modèles de données
│   └── database.py             # Initialisation de la base de données
│
├── services/                    # Services principaux
│   ├── chatbot.py              # Logique principale du chatbot
│   ├── nlp_engine.py           # Moteur NLP (spaCy)
│   ├── nlp_utils.py            # Utilitaires NLP (extraction d'entités)
│   ├── context.py              # Gestion du contexte et historique
│   ├── utils.py                # Utilitaires généraux
│   ├── constants.py            # Constantes et listes
│   ├── alertes_meteo.py        # Système d'alertes météo
│   └── conseils_meteo.py       # Conseils basés sur la météo
│   │
│   └── handlers/               # Handlers pour chaque type d'intent
│       ├── handlers_arrosage.py
│       ├── handlers_engrais.py
│       ├── handlers_maladie.py
│       ├── handlers_meteo.py
│       ├── handlers_periode.py
│       ├── handlers_productivite.py
│       ├── handlers_recolte.py
│       ├── handlers_saison_seche.py
│       ├── handlers_salutation.py
│       ├── handlers_sols.py
│       └── handlers_context.py
│
├── static/                      # Fichiers statiques
│   ├── css/
│   │   └── style.css           # Styles de l'interface
│   └── js/
│       └── chat.js             # JavaScript côté client
│
├── templates/                    # Templates HTML
│   └── chat.html               # Interface principale du chatbot

```


## 🔧 Technologies Utilisées

- **Flask** : Framework web Python
- **spaCy** : Traitement du langage naturel (NLP)
- **SQLite** : Base de données
- **OpenWeatherMap API** : Données météorologiques
- **HTML/CSS/JavaScript** : Interface utilisateur

## 📝 Notes Importantes

- La base de données est créée automatiquement au premier lancement
- Les données sont importées depuis les fichiers CSV dans le dossier `data/`
- L'historique des conversations est sauvegardé automatiquement
- Chaque session de discussion a un identifiant unique
- Le modèle spaCy `fr_core_news_sm` doit être installé pour le traitement du langage naturel

## 🎯 Fonctionnalités Principales Implémentées

### Conformité aux Consignes du Projet

✅ **Réponses aux questions sur :**
- Les périodes de plantation
- La gestion des récoltes
- La lutte contre les maladies

✅ **Prévisions météorologiques personnalisées :**
- Météo actuelle pour les régions rurales du Burkina Faso
- Prévisions jusqu'à 5 jours
- Conseils agricoles adaptés selon les conditions météo

✅ **Conseils basés sur :**
- Les types de sols
- Les cultures spécifiques
- Les pratiques locales

✅ **Alertes météorologiques :**
- Sécheresse (humidité ≤ 20%)
- Chaleur extrême (température ≥ 38°C)
- Forte pluie et risques d'inondation (pluie > 50mm)
- Vent violent

## 🔍 Tests

Pour tester le système, vous pouvez :
1. Lancer l'application avec `python app.py`
2. Accéder à l'interface web sur `http://localhost:5000`
3. Poser des questions comme :
   - "Quand planter le maïs ?"
   - "Quelle est la météo à Ouagadougou ?"
   - "Quels engrais pour le mil ?"
   - "Prévisions météo pour la semaine"

## 📊 Structure des Données

Le projet utilise une base de données SQLite avec les tables suivantes :
- `cultures` : Informations sur les cultures (périodes, sols, rendements)
- `sols` : Types de sols et leurs caractéristiques
- `maladies` : Maladies, symptômes, traitements et prévention
- `engrais` : Recommandations d'engrais par culture
- `climat` : Données climatiques par région
- `historique` : Historique des conversations
- `contexte` : Contexte utilisateur pour la continuité des conversations

## 🛠️ Technologies et Bibliothèques

- **Flask 3.1.2** : Framework web
- **spaCy 3.8.7** : Traitement du langage naturel
- **SQLite** : Base de données
- **OpenWeatherMap API** : Données météorologiques
- **Pandas** : Manipulation des données CSV
- **Requests** : Appels API HTTP

## 📚 Documentation

Le projet inclut plusieurs documents pour faciliter la compréhension et l'utilisation :

- **[README.md](README.md)** : Ce fichier - Documentation principale du projet
- **[CONFIGURATION.md](CONFIGURATION.md)** : Guide de configuration détaillé pour la clé API météo
- **[GUIDE_DEMARRAGE_RAPIDE.md](GUIDE_DEMARRAGE_RAPIDE.md)** : Guide d'installation rapide en 5 minutes
- **[RESUME_PROJET.md](RESUME_PROJET.md)** : Résumé complet du projet, fonctionnalités et conformité
- **[CHECKLIST_REMISE.md](CHECKLIST_REMISE.md)** : Checklist de vérification avant remise

## 📄 Licence

Ce projet est développé dans le cadre d'un projet tutoré.

---

**Développé avec ❤️ pour aider les agriculteurs du Burkina Faso** 🌾

