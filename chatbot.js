document.addEventListener("DOMContentLoaded", () => {

    const chatButton = document.createElement("button");
    chatButton.id = "chatToggle";
    chatButton.textContent = "💬";
    chatButton.title = "DiabetesCare AI";

    const chatBox = document.createElement("div");
    chatBox.id = "chatBox";

    chatBox.innerHTML = `
        <div class="chat-header">
            <div>
                <strong>💙 DiabetesCare AI</strong>
                <small>Diabetes Information Assistant</small>
            </div>
            <button id="chatClose" type="button">×</button>
        </div>

        <div id="chatMessages" class="chat-messages">
            <div class="bot-message">
                Hello! I'm DiabetesCare AI. Ask me anything about diabetes.
            </div>
        </div>

        <form id="chatForm" class="chat-input-area">
            <input
                type="text"
                id="chatInput"
                placeholder="Ask about diabetes..."
                maxlength="1000"
                required
            >
            <button type="submit" id="chatSend">➤</button>
        </form>
    `;

    document.body.appendChild(chatButton);
    document.body.appendChild(chatBox);

    const chatMessages = document.getElementById("chatMessages");
    const chatInput = document.getElementById("chatInput");
    const chatForm = document.getElementById("chatForm");

    chatButton.addEventListener("click", () => {
        chatBox.classList.toggle("open");
    });

    document.getElementById("chatClose").addEventListener("click", () => {
        chatBox.classList.remove("open");
    });

    function addMessage(message, type) {
        const div = document.createElement("div");
        div.className = type === "user" ? "user-message" : "bot-message";
        div.textContent = message;
        chatMessages.appendChild(div);
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }

    chatForm.addEventListener("submit", async (event) => {
        event.preventDefault();

        const message = chatInput.value.trim();

        if (!message) return;

        addMessage(message, "user");
        chatInput.value = "";

        const loading = document.createElement("div");
        loading.className = "bot-message";
        loading.textContent = "Thinking...";
        chatMessages.appendChild(loading);

        const sendButton = document.getElementById("chatSend");
        sendButton.disabled = true;

        try {
            const response = await fetch("/api/chat", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({ message })
            });

            const data = await response.json();

            loading.remove();

            if (!response.ok) {
                throw new Error(data.detail || "Unable to get a response.");
            }

            addMessage(data.reply, "bot");

        } catch (error) {
            loading.textContent = error.message;
        } finally {
            sendButton.disabled = false;
            chatInput.focus();
        }
    });

});