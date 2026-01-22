# migrate_database.py
# Script pour ajouter les colonnes session_id et response à la table historique

import sqlite3
import os

DB_PATH = "agri_data.db"

def migrate_database():
    """Ajoute les colonnes session_id et response à la table historique si elles n'existent pas."""
    if not os.path.exists(DB_PATH):
        print(f"❌ Base de données {DB_PATH} non trouvée.")
        return False
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    try:
        # Vérifier si les colonnes existent déjà
        cursor.execute("PRAGMA table_info(historique)")
        columns = [column[1] for column in cursor.fetchall()]
        
        # Ajouter session_id si nécessaire
        if "session_id" not in columns:
            print("🔄 Ajout de la colonne session_id à la table historique...")
            cursor.execute("ALTER TABLE historique ADD COLUMN session_id TEXT")
            
            # Mettre à jour les enregistrements existants avec un session_id basé sur user_id
            # (pour les anciens enregistrements, on utilise user_id comme session_id)
            cursor.execute("UPDATE historique SET session_id = user_id WHERE session_id IS NULL")
            
            conn.commit()
            print("✅ Colonne session_id ajoutée avec succès !")
            print("✅ Anciens enregistrements mis à jour.")
        else:
            print("✅ La colonne session_id existe déjà.")
        
        # Ajouter response si nécessaire
        if "response" not in columns:
            print("🔄 Ajout de la colonne response à la table historique...")
            cursor.execute("ALTER TABLE historique ADD COLUMN response TEXT")
            conn.commit()
            print("✅ Colonne response ajoutée avec succès !")
        else:
            print("✅ La colonne response existe déjà.")
        
        # Afficher la structure de la table
        cursor.execute("PRAGMA table_info(historique)")
        columns = cursor.fetchall()
        print("\n📋 Structure de la table historique :")
        for col in columns:
            print(f"   - {col[1]} ({col[2]})")
        
        return True
        
    except Exception as e:
        print(f"❌ Erreur lors de la migration : {e}")
        conn.rollback()
        return False
    finally:
        conn.close()

if __name__ == "__main__":
    migrate_database()

