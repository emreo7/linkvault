import React, { useEffect, useState, useCallback } from "react";
import { useNavigate, Link } from "react-router-dom";
import client from "../api/client";
import CreateLinkForm from "../components/CreateLinkForm";

const STATUS_COLORS = { ACTIVE: "#16a34a", PENDING: "#d97706", BLOCKED: "#dc2626", EXPIRED: "#6b7280" };

const s = {
  page: { minHeight: "100vh", background: "#f5f7fa" },
  nav: { background: "#fff", padding: "1rem 2rem", display: "flex", justifyContent: "space-between", alignItems: "center", boxShadow: "0 1px 4px rgba(0,0,0,0.06)" },
  logo: { fontWeight: 800, fontSize: "1.3rem", color: "#6366f1" },
  logout: { padding: "0.4rem 1rem", background: "none", border: "1px solid #ddd", borderRadius: "8px", cursor: "pointer" },
  main: { maxWidth: "900px", margin: "0 auto", padding: "2rem 1rem" },
  heading: { fontWeight: 700, fontSize: "1.5rem", marginBottom: "1.5rem" },
  table: { width: "100%", borderCollapse: "collapse", background: "#fff", borderRadius: "12px", overflow: "hidden", boxShadow: "0 2px 12px rgba(0,0,0,0.06)" },
  th: { padding: "0.75rem 1rem", textAlign: "left", background: "#f9f9f9", fontWeight: 600, fontSize: "0.85rem", color: "#666", borderBottom: "1px solid #eee" },
  td: { padding: "0.75rem 1rem", borderBottom: "1px solid #f0f0f0", fontSize: "0.95rem" },
  slug: { color: "#6366f1", fontWeight: 600, textDecoration: "none" },
  badge: { padding: "0.2rem 0.6rem", borderRadius: "999px", fontSize: "0.75rem", fontWeight: 600, color: "#fff" },
  empty: { textAlign: "center", padding: "3rem", color: "#999" },
};

export default function Dashboard() {
  const navigate = useNavigate();
  const [links, setLinks] = useState([]);
  const [loading, setLoading] = useState(true);

  const fetchLinks = useCallback(async () => {
    try {
      const res = await client.get("/api/links");
      setLinks(res.data);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => { fetchLinks(); }, [fetchLinks]);

  function logout() {
    localStorage.removeItem("token");
    navigate("/login");
  }

  return (
    <div style={s.page}>
      <nav style={s.nav}>
        <div style={s.logo}>LinkVault</div>
        <button style={s.logout} onClick={logout}>Logout</button>
      </nav>
      <main style={s.main}>
        <div style={s.heading}>My Links</div>
        <CreateLinkForm onCreated={fetchLinks} />
        {loading ? (
          <div style={s.empty}>Loading...</div>
        ) : links.length === 0 ? (
          <div style={s.empty}>No links yet. Create your first one above!</div>
        ) : (
          <table style={s.table}>
            <thead>
              <tr>
                <th style={s.th}>Slug</th>
                <th style={s.th}>Target URL</th>
                <th style={s.th}>Status</th>
                <th style={s.th}>Clicks</th>
                <th style={s.th}>Created</th>
              </tr>
            </thead>
            <tbody>
              {links.map(link => (
                <tr key={link.id}>
                  <td style={s.td}>
                    <Link to={`/links/${link.slug}`} style={s.slug}>/{link.slug}</Link>
                  </td>
                  <td style={{ ...s.td, maxWidth: "250px", overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>
                    <a href={link.target_url} target="_blank" rel="noreferrer" style={{ color: "#333" }}>{link.target_url}</a>
                  </td>
                  <td style={s.td}>
                    <span style={{ ...s.badge, background: STATUS_COLORS[link.status] || "#999" }}>{link.status}</span>
                  </td>
                  <td style={s.td}>{link.click_count ?? 0}</td>
                  <td style={s.td}>{new Date(link.created_at).toLocaleDateString()}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </main>
    </div>
  );
}
