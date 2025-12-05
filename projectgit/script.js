const chatContainer = document.getElementById("chat-container");
const chatForm = document.getElementById("chat-form");
const userInput = document.getElementById("user-input");

let isWaitingForResponse = false;

// Helper: add a message bubble
function addMessage(role, text) {
  const row = document.createElement("div");
  row.classList.add("message-row", role === "user" ? "user" : "bot");

  const bubble = document.createElement("div");
  bubble.classList.add("message-bubble");
  bubble.textContent = text;

  row.appendChild(bubble);
  chatContainer.appendChild(row);
  chatContainer.scrollTop = chatContainer.scrollHeight;
}

// Typing indicator
let typingRow = null;

function showTyping() {
  if (typingRow) return;
  typingRow = document.createElement("div");
  typingRow.classList.add("message-row", "bot");
  const span = document.createElement("span");
  span.classList.add("typing");
  span.textContent = "Assistant is typing...";
  typingRow.appendChild(span);
  chatContainer.appendChild(typingRow);
  chatContainer.scrollTop = chatContainer.scrollHeight;
}

function hideTyping() {
  if (typingRow) {
    chatContainer.removeChild(typingRow);
    typingRow = null;
  }
}

// Handle form submit
chatForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  if (isWaitingForResponse) return;

  const text = userInput.value.trim();
  if (!text) return;

  // Show user message
  addMessage("user", text);
  userInput.value = "";

  // Call backend
  isWaitingForResponse = true;
  showTyping();

  try {
    const response = await fetch("/api/chat", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ message: text }),
    });

    const data = await response.json();
    hideTyping();
    isWaitingForResponse = false;

    if (response.ok && data && data.reply) {
      addMessage("bot", data.reply);
    } else {
      addMessage(
        "bot",
        "Sorry, something went wrong while contacting the AI assistant."
      );
      console.error("Error response:", data);
    }
  } catch (err) {
    hideTyping();
    isWaitingForResponse = false;
    addMessage(
      "bot",
      "Network error. Please check if the backend server is running."
    );
    console.error(err);
  }
});
