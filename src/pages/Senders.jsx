import { useState, useEffect } from "react";
import { getSenders, setVIP } from "../api";

export default function Senders() {
  const [senders, setSenders] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    getSenders()
      .then((r) => setSenders(r.data))
      .catch(() => setSenders([]))
      .finally(() => setLoading(false));
  }, []);

  async function toggleVIP(sender) {
    await setVIP(sender.email, !sender.is_vip);
    setSenders((prev) =>
      prev.map((s) => s.email === sender.email ? { ...s, is_vip: !s.is_vip } : s)
    );
  }

  return (
    <div>
      <div className="page-header">
        <h1 className="page-title">Sender Profiles</h1>
      </div>

      {loading ? (
        <div className="loading">Loading...</div>
      ) : senders.length === 0 ? (
        <div className="empty">No sender data yet. Run a briefing first.</div>
      ) : (
        <div className="card" style={{ padding: 0, overflow: "hidden" }}>
          <table style={{ width: "100%", borderCollapse: "collapse", fontSize: "0.9rem" }}>
            <thead>
              <tr style={{ background: "#131620", color: "#64748b" }}>
                <th style={{ padding: "0.8rem 1rem", textAlign: "left" }}>Sender</th>
                <th style={{ padding: "0.8rem 1rem", textAlign: "center" }}>Emails</th>
                <th style={{ padding: "0.8rem 1rem", textAlign: "center" }}>Avg Priority</th>
                <th style={{ padding: "0.8rem 1rem", textAlign: "center" }}>Last Seen</th>
                <th style={{ padding: "0.8rem 1rem", textAlign: "center" }}>VIP</th>
              </tr>
            </thead>
            <tbody>
              {senders.map((s) => (
                <tr key={s.email} style={{ borderTop: "1px solid #2d3148" }}>
                  <td style={{ padding: "0.8rem 1rem" }}>
                    <div style={{ fontWeight: 600 }}>{s.name || s.email}</div>
                    <div style={{ fontSize: "0.78rem", color: "#64748b" }}>{s.email}</div>
                  </td>
                  <td style={{ padding: "0.8rem 1rem", textAlign: "center" }}>{s.email_count}</td>
                  <td style={{ padding: "0.8rem 1rem", textAlign: "center" }}>
                    <span style={{ color: s.avg_priority > 0.6 ? "#f87171" : s.avg_priority > 0.3 ? "#60a5fa" : "#64748b" }}>
                      {(s.avg_priority * 100).toFixed(0)}%
                    </span>
                  </td>
                  <td style={{ padding: "0.8rem 1rem", textAlign: "center", color: "#64748b", fontSize: "0.82rem" }}>
                    {s.last_seen ? new Date(s.last_seen).toLocaleDateString() : "-"}
                  </td>
                  <td style={{ padding: "0.8rem 1rem", textAlign: "center" }}>
                    <button
                      className={`btn btn-sm ${s.is_vip ? "btn-primary" : "btn-ghost"}`}
                      onClick={() => toggleVIP(s)}
                    >
                      {s.is_vip ? "⭐ VIP" : "Set VIP"}
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
