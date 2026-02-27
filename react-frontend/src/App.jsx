import React, { useState } from "react";
import { login, register, sendMessage, streamResponse } from "./api.js";

export default function App() {
  const [user, setUser] = useState(null);
  const [email, setEmail] = useState("");
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [isRegister, setIsRegister] = useState(false);

  const [conversationId, setConversationId] = useState(null);
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);

  const handleAuth = async (e) => {
    e.preventDefault();
    try {
      let data;
      if (isRegister) {
        data = await register(email, username, password);
      } else {
        data = await login(email, password);
      }
      setUser(data.user);
    } catch (err) {
      alert(err.message);
    }
  };

  const handleSend = async () => {
    if (!user || !input.trim()) return;
    const content = input.trim();
    setInput("");
    const userMsg = { sender: "user", content };
    setMessages((prev) => [...prev, userMsg]);
    setLoading(true);
    try {
      const res = await sendMessage(user.id, content, conversationId);
      setConversationId(res.conversation_id);
      let botContent = "";
      streamResponse(
        user.id,
        res.conversation_id,
        (chunk) => {
          botContent += chunk;
          setMessages((prev) => {
            const copy = [...prev];
            if (copy.length && copy[copy.length - 1].sender === "bot") {
              copy[copy.length - 1] = { sender: "bot", content: botContent };
            } else {
              copy.push({ sender: "bot", content: botContent });
            }
            return copy;
          });
        },
        () => setLoading(false)
      );
    } catch (err) {
      alert(err.message);
      setLoading(false);
    }
  };

  if (!user) {
    return (
      <div className="auth-container">
        <h1>Coding Helper – Gemini 3 Flash</h1>
        <form onSubmit={handleAuth} className="card">
          <h2>{isRegister ? "Create account" : "Sign in"}</h2>
          <label>
            Email
            <input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
            />
          </label>
          {isRegister && (
            <label>
              Username
              <input
                value={username}
                onChange={(e) => setUsername(e.target.value)}
              />
            </label>
          )}
          <label>
            Password
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
            />
          </label>
          <button type="submit">
            {isRegister ? "Register" : "Login"}
          </button>
          <p>
            {isRegister ? "Already have an account?" : "New here?"}{" "}
            <button
              type="button"
              className="link-button"
              onClick={() => setIsRegister(!isRegister)}
            >
              {isRegister ? "Sign in" : "Create one"}
            </button>
          </p>
        </form>
      </div>
    );
  }

  return (
    <div className="app">
      <aside className="sidebar">
        <h2>Coding Helper</h2>
        <p className="user-info">Signed in as {user.username}</p>
        <button
          className="secondary"
          onClick={() => {
            setConversationId(null);
            setMessages([]);
          }}
        >
          New conversation
        </button>
      </aside>
      <main className="chat">
        <div className="messages">
          {messages.map((m, idx) => (
            <div
              key={idx}
              className={
                m.sender === "user" ? "message user-message" : "message bot-message"
              }
            >
              <div className="bubble">{m.content}</div>
            </div>
          ))}
          {loading && (
            <div className="message bot-message">
              <div className="bubble typing">Thinking…</div>
            </div>
          )}
        </div>
        <div className="input-row">
          <textarea
            rows="2"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Ask a coding question, request code review, or debugging help…"
          />
          <button onClick={handleSend} disabled={loading || !input.trim()}>
            Send
          </button>
        </div>
      </main>
    </div>
  );
}

