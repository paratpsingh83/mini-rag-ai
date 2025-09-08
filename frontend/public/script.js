const chatBox = document.getElementById("chat-box");
const input = document.getElementById("query-input");
const sendBtn = document.getElementById("send-btn");
const clearBtn = document.getElementById("clear-btn");
const historyList = document.getElementById("history-list");
const toggleTheme = document.getElementById("toggle-theme");
const refreshBtn = document.getElementById("refresh-btn");
const voiceBtn = document.getElementById("voice-btn");
const boostCheckbox = document.getElementById("boost");

let history = JSON.parse(localStorage.getItem("history")) || [];

// Render messages
function addMessage(text, sender = "bot") {
  const div = document.createElement("div");
  div.className = `message ${sender}`;

  if (sender === "bot") {
    div.innerHTML = marked.parse(text); // ✅ Markdown rendering
  } else {
    div.textContent = text;
  }

  chatBox.appendChild(div);
  chatBox.scrollTop = chatBox.scrollHeight;
}

// Render history
function renderHistory() {
  historyList.innerHTML = "";
  history.forEach((h) => {
    const li = document.createElement("li");
    li.textContent = h;
    li.onclick = () => (input.value = h);
    historyList.appendChild(li);
  });
}

// Send query
async function sendQuery() {
  const query = input.value.trim();
  if (!query) return;
  addMessage(query, "user");
  history.push(query);
  localStorage.setItem("history", JSON.stringify(history));
  renderHistory();

  try {
    const res = await fetch("/ask", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ query, top_k: boostCheckbox.checked ? 5 : 3 }),
    });
    const data = await res.json();

    addMessage(data.answer || "⚠️ Error", "bot");
  } catch {
    addMessage("⚠️ Backend not reachable", "bot");
  }
  input.value = "";
}

// Theme toggle
toggleTheme.onclick = () => {
  document.body.classList.toggle("light");
  toggleTheme.textContent = document.body.classList.contains("light")
    ? "☀️"
    : "🌙";
  localStorage.setItem(
    "theme",
    document.body.classList.contains("light") ? "light" : "dark"
  );
};

// Load theme
if (localStorage.getItem("theme") === "light") {
  document.body.classList.add("light");
  toggleTheme.textContent = "☀️";
}

// Refresh corpus
refreshBtn.onclick = async () => {
  await fetch("/ingest", { method: "POST" });
  addMessage("📚 Corpus re-ingested!", "bot");
};

// Clear chat
clearBtn.onclick = () => {
  chatBox.innerHTML = "";
  history = [];
  localStorage.removeItem("history");
  renderHistory();
};

// Voice input
voiceBtn.onclick = () => {
  const recognition = new (window.SpeechRecognition ||
    window.webkitSpeechRecognition)();
  recognition.lang = "en-US";
  recognition.start();
  recognition.onresult = (e) => {
    input.value = e.results[0][0].transcript;
  };
};

sendBtn.onclick = sendQuery;
input.addEventListener("keypress", (e) => {
  if (e.key === "Enter") sendQuery();
});

renderHistory();
