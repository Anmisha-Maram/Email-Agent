import { useState, useEffect } from "react";
import { Link } from "react-router-dom";
import { getEmails } from "../api";

const FILTERS = ["all", "urgent", "informational", "noise"];

export default function Emails() {
  const [emails, setEmails] = useState([]);
  const [filter, setFilter] = useState("all");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    getEmails(filter === "all" ? null : filter)
      .then((r) => setEmails(r.data))
      .catch(() => setEmails([]))
      .finally(() => setLoading(false));
  }, [filter]);

  return (
    <div>
      <div className="page-header">
        <h1 className="page-title">Emails</h1>
        <span style={{ color: "#64748b", fontSize: "0.9rem" }}>{emails.length} emails</span>
      </div>

      <div className="filter-bar">
        {FILTERS.map((f) => (
          <button
            key={f}
            className={`btn btn-sm ${filter === f ? "btn-primary" : "btn-ghost"}`}
            onClick={() => setFilter(f)}
          >
            {f.charAt(0).toUpperCase() + f.slice(1)}
          </button>
        ))}
      </div>

      {loading ? (
        <div className="loading">Loading...</div>
      ) : emails.length === 0 ? (
        <div className="empty">No emails found. Run a briefing first.</div>
      ) : (
        <div className="email-list">
          {emails.map((e) => (
            <Link to={`/emails/${e.id}`} key={e.id} className="email-item">
              <div className="email-info">
                <div className="email-subject">{e.subject}</div>
                <div className="email-sender">
                  {e.is_vip && <span className="badge badge-vip" style={{ marginRight: "0.4rem" }}>VIP</span>}
                  {e.sender} &lt;{e.sender_email}&gt;
                </div>
                <div className="email-snippet">{e.snippet}</div>
              </div>
              <div className="email-meta">
                <span className={`badge badge-${e.priority_label}`}>{e.priority_label}</span>
                {e.requires_action && <span className="badge badge-action">Action</span>}
                <span style={{ fontSize: "0.75rem", color: "#64748b" }}>
                  {e.received_at ? new Date(e.received_at).toLocaleDateString() : ""}
                </span>
              </div>
            </Link>
          ))}
        </div>
      )}
    </div>
  );
}
