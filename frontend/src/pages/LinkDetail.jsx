import React, { useEffect, useState } from "react";
import { useParams, useNavigate, Link } from "react-router-dom";
import client from "../api/client";
import ClicksOverTimeChart from "../components/ClicksOverTimeChart";
import DevicePieChart from "../components/DevicePieChart";
import CountryBarChart from "../components/CountryBarChart";

const s = {
  page: { minHeight: "100vh", background: "#f5f7fa" },
  nav: { background: "#fff", padding: "1rem 2rem", display: "flex", justifyContent: "space-between", alignItems: "center", boxShadow: "0 1px 4px rgba(0,0,0,0.06)" },
  logo: { fontWeight: 800, fontSize: "1.3rem", color: "#6366f1" },
  back: { color: "#6366f1", textDecoration: "none", fontWeight: 500 },
  main: { maxWidth: "960px", margin: "0 auto", padding: "2rem 1rem" },
  heading: { fontWeight: 700, fontSize: "1.4rem", marginBottom: "0.25rem" },
  sub: { color: "#666", marginBottom: "2rem", fontSize: "0.95rem" },
  statsRow: { display: "flex", gap: "1rem", marginBottom: "2rem", flexWrap: "wrap" },
  statCard: { background: "#fff", padding: "1.25rem 1.5rem", borderRadius: "12px", boxShadow: "0 2px 12px rgba(0,0,0,0.06)", flex: "1", minWidth: "140px" },
  statValue: { fontSize: "2rem", fontWeight: 800, color: "#6366f1" },
  statLabel: { color: "#666", fontSize: "0.85rem", marginTop: "0.25rem" },
  card: { background: "#fff", padding: "1.5rem", borderRadius: "12px", boxShadow: "0 2px 12px rgba(0,0,0,0.06)", marginBottom: "1.5rem" },
  cardTitle: { fontWeight: 700, marginBottom: "1rem", fontSize: "1rem" },
  grid: { display: "grid", gridTemplateColumns: "1fr 1fr", gap: "1.5rem" },
  rangeRow: { display: "flex", gap: "0.5rem", marginBottom: "1rem" },
  rangeBtn: { padding: "0.3rem 0.8rem", border: "1px solid #ddd", borderRadius: "6px", cursor: "pointer", fontSize: "0.85rem" },
  rangeBtnActive: { background: "#6366f1", color: "#fff", borderColor: "#6366f1" },
  referrerList: { listStyle: "none" },
  referrerItem: { display: "flex", justifyContent: "space-between", padding: "0.4rem 0", borderBottom: "1px solid #f0f0f0", fontSize: "0.9rem" },
  table: { width: "100%", borderCollapse: "collapse", fontSize: "0.88rem" },
  th: { padding: "0.6rem 0.75rem", textAlign: "left", background: "#f9f9f9", fontWeight: 600, color: "#666", borderBottom: "1px solid #eee" },
  td: { padding: "0.6rem 0.75rem", borderBottom: "1px solid #f0f0f0", color: "#333" },
};

const RANGES = ["1d", "7d", "30d", "90d"];
const COLUMNS = ["ip_address", "country", "city", "timezone", "device", "device_brand", "device_model", "referrer", "timestamp"];
const LABELS = { ip_address: "IP Address", country: "Country", city: "City", timezone: "Timezone", device: "Device", device_brand: "Brand", device_model: "Model", referrer: "Referrer", timestamp: "Timestamp" };

function formatLocalTime(utcStr) {
  if (!utcStr || utcStr === "unknown") return "unknown";
  return new Date(utcStr + "Z").toLocaleString();
}

export default function LinkDetail() {
  const { slug } = useParams();
  const navigate = useNavigate();
  const [link, setLink] = useState(null);
  const [analytics, setAnalytics] = useState(null);
  const [range, setRange] = useState("7d");
  const [sortCol, setSortCol] = useState("timestamp");
  const [sortDir, setSortDir] = useState("desc");

  useEffect(() => {
    client.get(`/api/links/${slug}`).then(r => setLink(r.data)).catch(() => navigate("/dashboard"));
  }, [slug, navigate]);

  useEffect(() => {
    client.get(`/api/links/${slug}/analytics?range=${range}`).then(r => setAnalytics(r.data));
  }, [slug, range]);

  if (!link || !analytics) return <div style={{ textAlign: "center", padding: "4rem", color: "#999" }}>Loading...</div>;

  return (
    <div style={s.page}>
      <nav style={s.nav}>
        <div style={s.logo}>LinkVault</div>
        <Link to="/dashboard" style={s.back}>← Back to Dashboard</Link>
      </nav>
      <main style={s.main}>
        <div style={s.heading}>/{link.slug}</div>
        <div style={s.sub}>
          <a href={link.target_url} target="_blank" rel="noreferrer" style={{ color: "#6366f1" }}>{link.target_url}</a>
          &nbsp;· Status: {link.status} · Created {new Date(link.created_at).toLocaleDateString()}
        </div>

        <div style={s.statsRow}>
          <div style={s.statCard}><div style={s.statValue}>{analytics.total_clicks}</div><div style={s.statLabel}>Total Clicks</div></div>
          <div style={s.statCard}><div style={s.statValue}>{analytics.unique_ips}</div><div style={s.statLabel}>Unique Visitors</div></div>
          <div style={s.statCard}><div style={s.statValue}>{analytics.top_countries[0]?.name || "—"}</div><div style={s.statLabel}>Top Country</div></div>
          <div style={s.statCard}><div style={s.statValue}>{analytics.device_split[0]?.name || "—"}</div><div style={s.statLabel}>Top Device</div></div>
        </div>

        <div style={s.rangeRow}>
          {RANGES.map(r => (
            <button key={r} style={{ ...s.rangeBtn, ...(range === r ? s.rangeBtnActive : {}) }} onClick={() => setRange(r)}>{r}</button>
          ))}
        </div>

        <div style={s.card}>
          <div style={s.cardTitle}>Clicks Over Time</div>
          <ClicksOverTimeChart data={analytics.clicks_over_time} />
        </div>

        <div style={s.grid}>
          <div style={s.card}>
            <div style={s.cardTitle}>Device Breakdown</div>
            <DevicePieChart data={analytics.device_split} />
          </div>
          <div style={s.card}>
            <div style={s.cardTitle}>Top Countries</div>
            <CountryBarChart data={analytics.top_countries} />
          </div>
        </div>

        <div style={s.card}>
          <div style={s.cardTitle}>Top Referrers</div>
          {analytics.top_referrers.length === 0 ? (
            <div style={{ color: "#999" }}>No referrer data yet</div>
          ) : (
            <ul style={s.referrerList}>
              {analytics.top_referrers.map((r, i) => (
                <li key={i} style={s.referrerItem}><span>{r.name}</span><strong>{r.count} clicks</strong></li>
              ))}
            </ul>
          )}
        </div>

        <div style={s.card}>
          <div style={s.cardTitle}>Clickers</div>
          {analytics.clickers.length === 0 ? (
            <div style={{ color: "#999" }}>No clicks yet</div>
          ) : (
            <div style={{ overflowX: "auto" }}>
              <table style={s.table}>
                <thead>
                  <tr>
                    {COLUMNS.map(col => (
                      <th key={col} style={{ ...s.th, cursor: "pointer", userSelect: "none" }} onClick={() => {
                        if (sortCol === col) setSortDir(d => d === "asc" ? "desc" : "asc");
                        else { setSortCol(col); setSortDir("asc"); }
                      }}>
                        {LABELS[col]} {sortCol === col ? (sortDir === "asc" ? "↑" : "↓") : "↕"}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {[...analytics.clickers]
                    .sort((a, b) => {
                      const av = a[sortCol] || "";
                      const bv = b[sortCol] || "";
                      return sortDir === "asc" ? av.localeCompare(bv) : bv.localeCompare(av);
                    })
                    .map((c, i) => (
                      <tr key={i}>
                        <td style={s.td}>{c.ip_address}</td>
                        <td style={s.td}>{c.country}</td>
                        <td style={s.td}>{c.city}</td>
                        <td style={s.td}>{c.timezone}</td>
                        <td style={s.td}>{c.device}</td>
                        <td style={s.td}>{c.device_brand}</td>
                        <td style={s.td}>{c.device_model}</td>
                        <td style={s.td}>{c.referrer}</td>
                        <td style={s.td}>{formatLocalTime(c.timestamp)}</td>
                      </tr>
                    ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </main>
    </div>
  );
}
