const API_BASE = "http://localhost:5000/api";

export async function register(email, username, password) {
  const res = await fetch(`${API_BASE}/auth/register`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, username, password })
  });
  if (!res.ok) throw new Error("Failed to register");
  return res.json();
}

export async function login(email, password) {
  const res = await fetch(`${API_BASE}/auth/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password })
  });
  if (!res.ok) throw new Error("Failed to login");
  return res.json();
}

export async function sendMessage(userId, content, conversationId) {
  const res = await fetch(`${API_BASE}/chat/send`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ user_id: userId, content, conversation_id: conversationId })
  });
  if (!res.ok) throw new Error("Failed to send message");
  return res.json();
}

export function streamResponse(userId, conversationId, onChunk, onDone) {
  const url = `${API_BASE}/chat/stream?user_id=${userId}&conversation_id=${conversationId}`;
  const ev = new EventSource(url);
  ev.onmessage = (e) => {
    if (e.data === "[DONE]") {
      ev.close();
      if (onDone) onDone();
    } else {
      onChunk(e.data);
    }
  };
  ev.onerror = () => {
    ev.close();
    if (onDone) onDone();
  };
  return ev;
}

