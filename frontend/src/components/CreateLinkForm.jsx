import React, { useState } from "react";
import client from "../api/client";

const s = {
  form: { background: "#fff", padding: "1.5rem", borderRadius: "12px", boxShadow: "0 2px 12px rgba(0,0,0,0.06)", marginBottom: "2rem" },
  title: { fontWeight: 700, fontSize: "1.1rem", marginBottom: "1rem" },
  row: { display: "flex", gap: "0.75rem", flexWrap: "wrap" },
  input: { flex: 1, minWidth: "200px", padding: "0.6rem 0.8rem", border: "1px solid #ddd", borderRadius: "8px", fontSize: "1rem" },
  button: { padding: "0.6rem 1.5rem", background: "#6366f1", color: "#fff", border: "none", borderRadius: "8px", fontWeight: 600, cursor: "pointer" },
  status: { marginTop: "0.75rem", fontSize: "0.9rem" },
  pending: { color: "#d97706" },
  active: { color: "#16a34a" },
  blocked: { color: "#dc2626" },
  error: { color: "#dc2626" },
};

export default function CreateLinkForm({ onCreated }) {
  const [url, setUrl] = useState("");
  const [customSlug, setCustomSlug] = useState("");
  const [status, setStatus] = useState(null);
  const [error, setError] = useState("");

  async function handleSubmit(e) {
    e.preventDefault();
    setError("");
    setStatus(null);
    try {
      const res = await client.post("/api/links", {
        url,
        custom_slug: customSlug || undefined,
      });
      setStatus(res.data);
      setUrl("");
      setCustomSlug("");
      if (onCreated) onCreated();
    } catch (err) {
      setError(err.response?.data?.detail || "Failed to create link");
    }
  }

  return (
    <div style={s.form}>
      <div style={s.title}>Shorten a URL</div>
      <form onSubmit={handleSubmit}>
        <div style={s.row}>
          <input style={s.input} type="url" placeholder="https://example.com/long-url" value={url} onChange={e => setUrl(e.target.value)} required />
          <input style={s.input} type="text" placeholder="custom-slug (optional)" value={customSlug} onChange={e => setCustomSlug(e.target.value)} />
          <button style={s.button} type="submit">Shorten</button>
        </div>
      </form>
      {error && <div style={{ ...s.status, ...s.error }}>{error}</div>}
      {status && (
        <div style={s.status}>
          Created: <strong>/{status.slug}</strong>
          &nbsp;— Status: <span style={s[status.status?.toLowerCase()] || {}}>{status.status}</span>
          {status.status === "PENDING" && " (scanning for malicious content...)"}
        </div>
      )}
    </div>
  );
}
