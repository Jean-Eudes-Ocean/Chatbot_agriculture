# app.py
from flask import Flask, jsonify, render_template, request
from services.chatbot import process_question
from services.utils import query_db


app = Flask(__name__)

@app.route("/")
def home():
    return render_template("chat.html")


# --- API: données ----
@app.route("/cultures")
def get_cultures():
    return jsonify(query_db("SELECT * FROM cultures"))

@app.route("/sols")
def get_sols():
    return jsonify(query_db("SELECT * FROM sols"))

@app.route("/maladies")
def get_maladies():
    return jsonify(query_db("SELECT * FROM maladies"))

@app.route("/climat")
def get_climat():
    return jsonify(query_db("SELECT * FROM climat"))


# --- API du chatbot (nouvelle route utilisée par chat.js) ---
@app.route("/ask", methods=["POST"])
def ask():
    from datetime import datetime
    
    data = request.get_json(force=True)
    user_message = data.get("message", "")
    user_id = data.get("user_id", "web_user")

    if not user_message:
        return jsonify({"response": "⚠️ Je n'ai pas reçu de question.", "alertes": []})

    # Récupérer le session_id depuis la requête
    session_id = data.get("session_id", user_id)
    
    # Process chatbot logic avec session_id
    bot_reply = process_question(user_message, user_id=user_id, session_id=session_id)

    # Extraire la réponse du bot
    bot_response = ""
    if isinstance(bot_reply, dict):
        bot_response = bot_reply.get("response", "")
    else:
        bot_response = str(bot_reply)
    
    # Enregistrer la conversation complète (question + réponse) dans l'historique
    from services.context import save_conversation
    intent = bot_reply.get("intent", "unknown") if isinstance(bot_reply, dict) else "unknown"
    entities = bot_reply.get("entities", {}) if isinstance(bot_reply, dict) else {}
    
    # Enregistrer la conversation avec la réponse
    save_conversation(user_id, user_message, intent, entities, session_id=session_id, response=bot_response)

    # Retourner réponse enrichie avec alertes et autres infos
    if isinstance(bot_reply, dict):
        # Extraire les alertes depuis raw_response si disponible
        raw_response = bot_reply.get("raw_response", {})
        alertes = raw_response.get("alertes", [])
        
        # Si alertes est une liste de strings, la garder telle quelle
        if not isinstance(alertes, list):
            alertes = []
        
        response_data = {
            "response": bot_response,
            "alertes": alertes,
            "intent": intent,
            "timestamp": datetime.now().isoformat()
        }
        return jsonify(response_data)

    # Sinon on renvoie directement le texte
    return jsonify({
        "response": bot_response, 
        "alertes": [],
        "timestamp": datetime.now().isoformat()
    })


# --- API: Historique des conversations ---
@app.route("/history", methods=["GET"])
def get_history():
    """Récupère la liste des sessions de discussion pour un user_id donné."""
    user_id = request.args.get("user_id", "web_user")
    limit = request.args.get("limit", 100, type=int)
    
    try:
        # Récupérer toutes les sessions distinctes pour cet utilisateur
        sessions = query_db(
            """
            SELECT DISTINCT session_id, 
                   MIN(timestamp) as first_message,
                   MAX(timestamp) as last_message,
                   COUNT(*) as message_count
            FROM historique 
            WHERE user_id=? 
            GROUP BY session_id 
            ORDER BY last_message DESC 
            LIMIT ?
            """,
            (user_id, limit)
        )
        
        return jsonify(sessions or [])
        
    except Exception as e:
        print(f"❌ Erreur lors de la récupération de l'historique: {e}")
        import traceback
        traceback.print_exc()
        return jsonify([])


# --- API: Conversations d'une session spécifique ---
@app.route("/history/session", methods=["GET"])
def get_session_history():
    """Récupère toutes les conversations d'une session spécifique."""
    session_id = request.args.get("session_id", None)
    
    try:
        if not session_id:
            return jsonify([])
        
        # Récupérer toutes les conversations de cette session
        conversations = query_db(
            """
            SELECT id, question, response, intent, timestamp 
            FROM historique 
            WHERE session_id=? 
            ORDER BY timestamp ASC
            """,
            (session_id,)
        )
        
        return jsonify(conversations or [])
        
    except Exception as e:
        print(f"Erreur lors de la récupération des conversations de la session: {e}")
        import traceback
        traceback.print_exc()
        return jsonify([])


# --- API: Suggestions de questions ---
@app.route("/suggestions", methods=["GET"])
def get_suggestions():
    """Retourne des suggestions de questions basées sur le contexte ou des suggestions générales."""
    suggestions = [
        "Salut",
        "Quand planter le maïs ?",
        "Quelle est la météo à Ouagadougou ?",
        "Comment lutter contre les maladies du riz ?",
        "Quels engrais pour le mil ?",
        "Quand récolter les tomates ?",
        "Quel sol pour le sorgho ?",
        "Prévisions météo pour la semaine à Ouagadougou",
        "Comment améliorer le rendement du maïs ?"
    ]
    return jsonify(suggestions)


# --- API: Nouvelle discussion (réinitialiser le contexte) ---
@app.route("/new-discussion", methods=["POST"])
def new_discussion():
    """Réinitialise le contexte pour une nouvelle discussion. Le session_id reste le même."""
    from services.context import clear_context
    
    data = request.get_json(force=True) if request.is_json else {}
    user_id = data.get("user_id", "web_user")
    session_id = data.get("session_id", user_id)
    
    # Supprimer le contexte de l'utilisateur (mais garder l'historique)
    clear_context(user_id)
    
    return jsonify({
        "success": True,
        "message": "Nouvelle discussion créée avec succès",
        "user_id": user_id,
        "session_id": session_id
    })


# Ancienne route (garde mais plus utilisée)
@app.route("/chatbot", methods=["POST"])
def chatbot_route():
    data = request.get_json(force=True)
    question = data.get("question", "")
    user_id = data.get("user_id", "anonymous")

    if not question:
        return jsonify({"error": "Aucune question fournie"}), 400

    response = process_question(question, user_id)
    return jsonify(response)


if __name__ == "__main__":
    app.run(debug=True)
