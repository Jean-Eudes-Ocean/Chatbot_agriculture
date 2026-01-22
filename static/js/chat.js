document.addEventListener("DOMContentLoaded", () => {
    const input = document.getElementById("userInput");
    const sendBtn = document.getElementById("sendBtn");
    const messages = document.getElementById("messages");
    const historyBtn = document.getElementById("historyBtn");
    const newDiscussionBtn = document.getElementById("newDiscussionBtn");
    const historyPanel = document.getElementById("historyPanel");
    const closeHistoryBtn = document.getElementById("closeHistoryBtn");
    const historyContent = document.getElementById("historyContent");
    const suggestionsContainer = document.getElementById("suggestionsContainer");
    const suggestions = document.getElementById("suggestions");
    
    // Générer un seul session_id pour toute la session du navigateur
    // Ce session_id reste le même même après une nouvelle discussion
    let sessionId = sessionStorage.getItem("chatbot_session_id");
    if (!sessionId) {
        sessionId = "session_" + Date.now();
        sessionStorage.setItem("chatbot_session_id", sessionId);
    }
    
    // user_id peut changer, mais session_id reste le même
    let userId = sessionStorage.getItem("chatbot_user_id") || "web_user";
    sessionStorage.setItem("chatbot_user_id", userId);
    
    let isLoading = false;

    // Charger les suggestions au démarrage
    loadSuggestions();

    // Fonction pour formater le texte (markdown simple)
    function formatMessage(text) {
        if (!text) return "";
        
        // Convertir **texte** en <strong>
        text = text.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
        
        // Convertir *texte* en <em>
        text = text.replace(/\*(.*?)\*/g, '<em>$1</em>');
        
        // Convertir les sauts de ligne en <br>
        text = text.replace(/\n/g, '<br>');
        
        // Convertir les listes simples (• ou -)
        text = text.replace(/^[•\-]\s+(.+)$/gm, '<li>$1</li>');
        if (text.includes('<li>')) {
            text = '<ul>' + text + '</ul>';
        }
        
        return text;
    }

    // Fonction pour créer un message avec formatage
    function addMessage(text, sender = "user", alertes = []) {
        const div = document.createElement("div");
        div.classList.add("message", sender);
        
        const contentDiv = document.createElement("div");
        contentDiv.classList.add("message-content");
        contentDiv.innerHTML = formatMessage(text);
        
        div.appendChild(contentDiv);
        
        // Ajouter les alertes si présentes
        if (alertes && alertes.length > 0) {
            const alertesDiv = document.createElement("div");
            alertesDiv.classList.add("alertes-container");
            
            alertes.forEach(alerte => {
                const alerteItem = document.createElement("div");
                alerteItem.classList.add("alerte-item");
                
                // Déterminer le type d'alerte selon le contenu
                if (alerte.includes("🔥") || alerte.includes("Chaleur")) {
                    alerteItem.classList.add("danger");
                } else if (alerte.includes("🌧️") || alerte.includes("Pluie")) {
                    alerteItem.classList.add("info");
                } else if (alerte.includes("💨") || alerte.includes("Sécheresse")) {
                    alerteItem.classList.add("warning");
                } else if (alerte.includes("✔️")) {
                    alerteItem.classList.add("success");
                } else {
                    alerteItem.classList.add("info");
                }
                
                alerteItem.innerHTML = formatMessage(alerte);
                alertesDiv.appendChild(alerteItem);
            });
            
            div.appendChild(alertesDiv);
        }
        
        messages.appendChild(div);
        messages.scrollTop = messages.scrollHeight;
        
        // Animation d'apparition
        setTimeout(() => {
            div.style.opacity = "1";
        }, 10);
    }

    // Fonction pour envoyer un message
    async function sendMessage(messageText = null) {
        const userText = messageText || input.value.trim();
        if (!userText || isLoading) return;

        isLoading = true;
        sendBtn.disabled = true;
        sendBtn.style.opacity = "0.5";

        // Afficher le message de l'utilisateur
        addMessage(userText, "user");
        input.value = "";

        // Afficher un indicateur de chargement
        const loadingDiv = document.createElement("div");
        loadingDiv.classList.add("message", "bot");
        loadingDiv.innerHTML = '<div class="message-content">⏳ Réflexion en cours...</div>';
        messages.appendChild(loadingDiv);
        messages.scrollTop = messages.scrollHeight;

        try {
            const response = await fetch("/ask", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ 
                    message: userText,
                    user_id: userId,
                    session_id: sessionId
                })
            });

            const data = await response.json();
            
            // Retirer l'indicateur de chargement
            loadingDiv.remove();
            
            // Afficher la réponse avec les alertes
            addMessage(data.response || "Désolé, je n'ai pas pu traiter votre question.", "bot", data.alertes || []);

            // Recharger les suggestions après une réponse
            loadSuggestions();

        } catch (e) {
            loadingDiv.remove();
            addMessage("❌ Erreur de communication avec le serveur. Veuillez réessayer.", "bot");
            console.error("Erreur:", e);
        } finally {
            isLoading = false;
            sendBtn.disabled = false;
            sendBtn.style.opacity = "1";
        }
    }

    // Charger les suggestions
    async function loadSuggestions() {
        try {
            const response = await fetch("/suggestions");
            const suggestionsList = await response.json();
            
            suggestions.innerHTML = "";
            
            suggestionsList.forEach(suggestion => {
                const btn = document.createElement("button");
                btn.classList.add("suggestion-btn");
                btn.textContent = suggestion;
                btn.addEventListener("click", () => {
                    input.value = suggestion;
                    input.focus();
                });
                suggestions.appendChild(btn);
            });
        } catch (e) {
            console.error("Erreur lors du chargement des suggestions:", e);
        }
    }

    // Charger l'historique (liste des sessions)
    async function loadHistory() {
        try {
            historyContent.innerHTML = '<p class="loading">Chargement...</p>';
            
            // Récupérer toutes les sessions de discussion pour cet utilisateur
            const url = `/history?user_id=${encodeURIComponent(userId)}&limit=100`;
            
            const response = await fetch(url);
            const sessions = await response.json();
            
            if (!sessions || sessions.length === 0) {
                historyContent.innerHTML = '<p class="loading">Aucun historique disponible.</p>';
                return;
            }
            
            historyContent.innerHTML = "";
            
            // En-tête
            const sessionHeader = document.createElement("div");
            sessionHeader.classList.add("history-session-header");
            sessionHeader.innerHTML = `
                <div class="session-title">📜 Historique des discussions</div>
                <div class="session-count">${sessions.length} discussion${sessions.length > 1 ? 's' : ''}</div>
            `;
            historyContent.appendChild(sessionHeader);
            
            // Afficher chaque session
            sessions.forEach(session => {
                const sessionItem = document.createElement("div");
                sessionItem.classList.add("history-item", "session-item");
                
                // Vérifier si c'est la session actuelle
                if (session.session_id === sessionId) {
                    sessionItem.classList.add("current-session");
                }
                
                sessionItem.addEventListener("click", () => {
                    loadSessionConversations(session.session_id);
                });
                
                const firstDate = new Date(session.first_message);
                const lastDate = new Date(session.last_message);
                
                sessionItem.innerHTML = `
                    <div class="session-info">
                        <div class="session-title-text">💬 Discussion du ${formatDate(firstDate)}</div>
                        <div class="session-meta">
                            <span class="session-messages">${session.message_count} message${session.message_count > 1 ? 's' : ''}</span>
                            <span class="session-date">${formatTimestamp(session.last_message)}</span>
                        </div>
                    </div>
                `;
                
                historyContent.appendChild(sessionItem);
            });
        } catch (e) {
            historyContent.innerHTML = '<p class="loading">Erreur lors du chargement de l\'historique.</p>';
            console.error("Erreur:", e);
        }
    }
    
    // Charger toutes les conversations d'une session et les afficher
    async function loadSessionConversations(targetSessionId) {
        try {
            historyContent.innerHTML = '<p class="loading">Chargement des conversations...</p>';
            
            const response = await fetch(`/history/session?session_id=${encodeURIComponent(targetSessionId)}`);
            const conversations = await response.json();
            
            if (!conversations || conversations.length === 0) {
                historyContent.innerHTML = '<p class="loading">Aucune conversation dans cette session.</p>';
                return;
            }
            
            // Fermer le panneau d'historique
            historyPanel.classList.remove("active");
            
            // Vider la zone de messages
            messages.innerHTML = `
                <div class="message bot welcome">
                    <div class="message-content">
                        <strong>📜 Historique de la discussion</strong><br>
                        Affichage de ${conversations.length} conversation${conversations.length > 1 ? 's' : ''}
                    </div>
                </div>
            `;
            
            // Afficher toutes les conversations de cette session
            conversations.forEach(conv => {
                if (conv.question) {
                    addMessage(conv.question, "user");
                }
                if (conv.response) {
                    // Extraire les alertes si présentes dans la réponse
                    const alertes = [];
                    addMessage(conv.response, "bot", alertes);
                }
            });
            
            // Scroll vers le bas
            messages.scrollTop = messages.scrollHeight;
            
        } catch (e) {
            console.error("Erreur lors du chargement des conversations:", e);
            addMessage("❌ Erreur lors du chargement des conversations de cette session.", "bot");
        }
    }
    
    // Formater une date complète
    function formatDate(date) {
        if (!date) return "";
        return date.toLocaleDateString("fr-FR", {
            day: "numeric",
            month: "long",
            year: "numeric",
            hour: "2-digit",
            minute: "2-digit"
        });
    }

    // Formater le timestamp
    function formatTimestamp(timestamp) {
        if (!timestamp) return "";
        const date = new Date(timestamp);
        const now = new Date();
        const diff = now - date;
        
        if (diff < 60000) return "Il y a quelques secondes";
        if (diff < 3600000) return `Il y a ${Math.floor(diff / 60000)} minutes`;
        if (diff < 86400000) return `Il y a ${Math.floor(diff / 3600000)} heures`;
        if (diff < 604800000) return `Il y a ${Math.floor(diff / 86400000)} jours`;
        
        return date.toLocaleDateString("fr-FR", {
            day: "numeric",
            month: "short",
            year: "numeric",
            hour: "2-digit",
            minute: "2-digit"
        });
    }

    // Événements
    sendBtn.addEventListener("click", () => sendMessage());
    
    input.addEventListener("keydown", (e) => {
        if (e.key === "Enter" && !e.shiftKey) {
            e.preventDefault();
            sendMessage();
        }
    });

    // Gestion de l'historique
    historyBtn.addEventListener("click", () => {
        historyPanel.classList.add("active");
        loadHistory();
    });

    closeHistoryBtn.addEventListener("click", () => {
        historyPanel.classList.remove("active");
    });

    // Fermer l'historique en cliquant en dehors
    historyPanel.addEventListener("click", (e) => {
        if (e.target === historyPanel) {
            historyPanel.classList.remove("active");
        }
    });

    // Gestion de la nouvelle discussion
    newDiscussionBtn.addEventListener("click", async () => {
        if (confirm("Voulez-vous démarrer une nouvelle discussion ? Le contexte actuel sera réinitialisé, mais l'historique sera conservé.")) {
            try {
                // Générer un nouveau session_id pour cette nouvelle discussion
                const newSessionId = "session_" + Date.now();
                sessionId = newSessionId;
                sessionStorage.setItem("chatbot_session_id", sessionId);
                
                const response = await fetch("/new-discussion", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({ 
                        user_id: userId,
                        session_id: sessionId
                    })
                });
                
                const data = await response.json();
                
                if (data.success) {
                    // Vider les messages (garder seulement le message de bienvenue)
                    messages.innerHTML = `
                        <div class="message bot welcome">
                            <div class="message-content">
                                <strong>Bonjour 👋 !</strong> Je suis FarmerBot.<br>
                                Posez-moi vos questions sur les <b>cultures</b>, le <b>sol</b> ou la <b>météo</b> 🌱
                            </div>
                        </div>
                    `;
                    
                    // Afficher un message de confirmation
                    addMessage("✅ Nouvelle discussion créée ! L'historique des conversations précédentes est toujours accessible via le bouton 📜. Comment puis-je vous aider ?", "bot");
                    
                    // Recharger les suggestions
                    loadSuggestions();
                }
            } catch (e) {
                console.error("Erreur lors de la création d'une nouvelle discussion:", e);
                addMessage("❌ Erreur lors de la création d'une nouvelle discussion.", "bot");
            }
        }
    });

    // Focus automatique sur l'input
    input.focus();
});
