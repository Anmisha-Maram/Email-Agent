import { useState, useEffect } from "react";
import { Link } from "react-router-dom";
import { getBriefings, runBriefing } from "../api";

export default function Dashboard() {
  const [briefings, setBriefings] = useState([]);
  const [loading, setLoading] = useState(true);
  const [running, setRunning] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchBriefings();
  }, []);

  async function fetchBriefings() {
    try {
      const res = await getBriefings();
      setBriefings(res.data);
    } catch (e) {
      setError("Failed to load briefings");
    } finally {
      setLoading(false);
    }
  }

  async function handleRun() {
    setRunning(true);
    setError(null);
    try {
      await runBriefing();
      await fetchBriefings();
    } catch (e) {
      setError(e.response?.data?.detail || "Failed to run briefing");
    } finally {
      setRunning(false);
    }
  }

  const latest = briefings[0];

  return (
    <div>
      <div className="page-header">
        <h1 className="page-title">Daily Briefing</h1>
        <button className="btn btn-primary" onClick={handleRun} disabled={running}>
          {running ? "Running..." : "▶ Run Now"}
        </button>
      </div>

      {error && (
        <div className="card" style={{ borderColor: "#f87171", color: "#fca5a5", marginBottom: "1rem" }}>
          {error}
        </div>
      )}

      {loading ? (
        <div className="loading">Loading...</div>
      ) : !latest ? (
        <div className="empty">
          No briefings yet. Click "Run Now" to analyze your inbox.
        </div>
      ) : (
        <>
          <div className="card">
            <div className="section-title">Latest Summary</div>
            <div className="summary-text">{latest.summary}</div>
            <div className="stats-grid" style={{ marginTop: "1rem" }}>
              <div className="stat-card">
                <div className="stat-number" style={{ color: "#f87171" }}>{latest.urgent_count}</div>
                <div className="stat-label">Urgent</div>
              </div>
              <div className="stat-card">
                <div className="stat-number" style={{ color: "#60a5fa" }}>{latest.informational_count}</div>
                <div className="stat-label">Informational</div>
              </div>
              <div className="stat-card">
                <div className="stat-number" style={{ color: "#64748b" }}>{latest.noise_count}</div>
                <div className="stat-label">Noise</div>
              </div>
            </div>
            {latest.anomalies?.length > 0 && (
              <div style={{ marginTop: "1rem" }}>
                <div className="section-title">⚠ Anomalies Detected</div>
                <ul className="anomaly-list">
                  {latest.anomalies.map((a, i) => <li key={i}>{a}</li>)}
                </ul>
              </div>
            )}
            <div style={{ marginTop: "0.8rem", fontSize: "0.8rem", color: "#64748b" }}>
              Generated: {new Date(latest.created_at).toLocaleString()}
            </div>
          </div>

          {briefings.length > 1 && (
            <div className="card">
              <div className="section-title">Previous Briefings</div>
              {briefings.slice(1).map((b) => (
                <div key={b.id} style={{ padding: "0.7rem 0", borderBottom: "1px solid #2d3148" }}>
                  <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                    <span style={{ fontSize: "0.85rem", color: "#94a3b8" }}>
                      {new Date(b.created_at).toLocaleString()}
                    </span>
                    <div style={{ display: "flex", gap: "0.5rem" }}>
                      <span className="badge badge-urgent">{b.urgent_count} urgent</span>
                      <span className="badge badge-informational">{b.informational_count} info</span>
                    </div>
                  </div>
                  <div style={{ fontSize: "0.85rem", color: "#64748b", marginTop: "0.3rem" }}>
                    {b.summary?.slice(0, 120)}...
                  </div>
                </div>
              ))}
            </div>
          )}
        </>
      )}
    </div>
  );
}
