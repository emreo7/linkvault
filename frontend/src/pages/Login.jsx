import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import client from "../api/client";

const styles = {
  container: { minHeight: "100vh", display: "flex", alignItems: "center", justifyContent: "center" },
  card: { background: "#fff", padding: "2rem", borderRadius: "12px", boxShadow: "0 4px 24px rgba(0,0,0,0.08)", width: "100%", maxWidth: "400px" },
  title: { fontSize: "1.8rem", fontWeight: 700, marginBottom: "0.25rem", color: "#1a1a2e" },
  subtitle: { color: "#666", marginBottom: "1.5rem" },
  tabs: { display: "flex", gap: "1rem", marginBottom: "1.5rem" },
  tab: { padding: "0.5rem 1rem", border: "none", background: "none", cursor: "pointer", borderBottom: "2px solid transparent", fontSize: "1rem" },
  activeTab: { borderBottomColor: "#6366f1", color: "#6366f1", fontWeight: 600 },
  field: { marginBottom: "1rem" },
  label: { display: "block", marginBottom: "0.25rem", fontWeight: 500, fontSize: "0.9rem" },
  input: { width: "100%", padding: "0.6rem 0.8rem", border: "1px solid #ddd", borderRadius: "8px", fontSize: "1rem", outline: "none" },
  button: { width: "100%", padding: "0.75rem", background: "#6366f1", color: "#fff", border: "none", borderRadius: "8px", fontSize: "1rem", fontWeight: 600, cursor: "pointer" },
  error: { color: "#e53e3e", marginBottom: "1rem", fontSize: "0.9rem" },
};

export default function Login() {
  const navigate = useNavigate();
  const [mode, setMode] = useState("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");

  async function handleSubmit(e) {
    e.preventDefault();
    setError("");
    try {
      if (mode === "login") {
        const form = new URLSearchParams();
        form.append("username", email);
        form.append("password", password);
        const res = await client.post("/api/auth/login", form, {
          headers: { "Content-Type": "application/x-www-form-urlencoded" },
        });
        localStorage.setItem("token", res.data.access_token);
        navigate("/dashboard");
      } else {
        await client.post("/api/auth/register", { email, password });
        setMode("login");
        setError("Registered! Please log in.");
      }
    } catch (err) {
      setError(err.response?.data?.detail || "Something went wrong");
    }
  }

  return (
    <div style={styles.container}>
      <div style={styles.card}>
        <div style={styles.title}>LinkVault</div>
        <div style={styles.subtitle}>URL shortener with analytics</div>
        <div style={styles.tabs}>
          <button style={{ ...styles.tab, ...(mode === "login" ? styles.activeTab : {}) }} onClick={() => setMode("login")}>Login</button>
          <button style={{ ...styles.tab, ...(mode === "register" ? styles.activeTab : {}) }} onClick={() => setMode("register")}>Register</button>
        </div>
        {error && <div style={styles.error}>{error}</div>}
        <form onSubmit={handleSubmit}>
          <div style={styles.field}>
            <label style={styles.label}>Email</label>
            <input style={styles.input} type="email" value={email} onChange={e => setEmail(e.target.value)} required />
          </div>
          <div style={styles.field}>
            <label style={styles.label}>Password</label>
            <input style={styles.input} type="password" value={password} onChange={e => setPassword(e.target.value)} required />
          </div>
          <button style={styles.button} type="submit">
            {mode === "login" ? "Login" : "Create Account"}
          </button>
        </form>
      </div>
    </div>
  );
}
