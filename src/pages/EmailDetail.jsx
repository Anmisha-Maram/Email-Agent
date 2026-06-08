import { useState, useEffect } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { getEmail, submitFeedback } from "../api";

export default function EmailDetail() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [email, setEmail] = useState(null);
  const [loading, setLoading] = useState(true);
  const [feedbackDone, setFeedbackDone] = useState(null);

  useEffect(() => {
    getEmail(id)
      .then((r) => setEmail(r.data))
      .catch(() => setEmail(null))
      .finally(() => setLoading(false));
  }, [id]);

  async function handleFeedback(type) {
    await submitFeedback(id, type);
    setFeedbackDone(type);
  }

  if (loading) return <div className="loading">Loading...</div>;
  if (!email) return <div className="empty">Email not found.</div>;

  return (
    <div>
      <button className="btn btn-ghost btn-sm" onClick={() => navigate(-1)} style={{ marginBottom: "1rem" }}>
        ← Back
      </button>

      <div className="card">
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", flexWrap: "wrap", gap: "0.5rem" }}>
          <h2 style={{ fontSize: "1.2rem", fontWeight: 700 }}>{email.subject}</h2>
          <div style={{ display: "flex", gap: "0.5rem" }}>
            <span className={`badge badge-${email.priority_label}`}>{email.priority_label}</span>
            {email.is_vip && <span className="badge badge-vip">VIP</span>}
            {email.requires_action && <span className="badge badge-action">Needs Action</span>}
          </div>
        </div>

        <div style={{ marginTop: "0.8rem", color: "#94a3b8", fontSize: "0.9rem" }}>
          <strong>From:</strong> {email.sender} &lt;{email.sender_email}&gt;
        </div>
        <div style={{ color: "#64748b", fontSize: "0.85rem", marginTop: "0.2rem" }}>
          {email.received_at ? new Date(email.received_at).toLocaleString() : ""}
        </div>

        <div style={{ marginTop: "1rem", fontSize: "0.9rem", lineHeight: 1.7, color: "#cbd5e1", borderTop: "1px solid #2d3148", paddingTop: "1rem", whiteSpace: "pre-wrap" }}>
          {email.body || email.snippet}
        </div>
      </div>

      {email.draft_reply && (
        <div className="card">
          <div className="section-title">✉ Suggested Reply</div>
          <div className="draft-reply">{email.draft_reply}</div>
        </div>
      )}

      <div className="card">
        <div className="section-title">Give Feedback</div>
        <div style={{ fontSize: "0.85rem", color: "#64748b", marginBottom: "0.8rem" }}>
          Help the agent learn your preferences
        </div>
        {feedbackDone ? (
          <div style={{ color: "#34d399", fontSize: "0.9rem" }}>Feedback saved: {feedbackDone}</div>
        ) : (
          <div className="feedback-bar">
            <button className="btn btn-sm btn-ghost" onClick={() => handleFeedback("important")}>
              🔴 Mark Important
            </button>
            <button className="btn btn-sm btn-ghost" onClick={() => handleFeedback("noise")}>
              🔇 Mark as Noise
            </button>
            <button className="btn btn-sm btn-ghost" onClick={() => handleFeedback("vip")}>
              ⭐ VIP Sender
            </button>
          </div>
        )}
      </div>
    </div>
  );
}
