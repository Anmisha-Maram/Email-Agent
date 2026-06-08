import os
import json
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage
from dotenv import load_dotenv

load_dotenv()

llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    api_key=os.getenv("GROQ_API_KEY"),
    temperature=0.3,
    max_tokens=4096,
)

SYSTEM_PROMPT = """You are an intelligent email analyst. Analyze emails and return structured JSON.

For each email, determine:
- priority_label: "urgent", "informational", or "noise"
- priority_score: 0.0 to 1.0 (1.0 = most urgent)
- requires_action: true/false
- reason: brief explanation of your classification
- draft_reply: if requires_action is true, provide a short draft reply. Otherwise null.

Signals for URGENT: deadlines, meetings, direct questions, financial matters, security alerts, emails from known important senders
Signals for INFORMATIONAL: newsletters you engage with, updates, notifications worth knowing
Signals for NOISE: mass marketing, automated notifications, spam-like content

Return ONLY valid JSON array, no markdown, no explanation."""

BATCH_SIZE = 10  # emails per LLM request to stay within token limits
SNIPPET_MAX_CHARS = 200  # truncate snippets to keep token usage predictable


def _analyze_batch(batch: list, sender_profiles: dict) -> list:
    """Send a single batch of emails to the LLM and return parsed results."""
    email_list = []
    for e in batch:
        vip = sender_profiles.get(e["sender_email"], {}).get("is_vip", False)
        snippet = (e["snippet"] or "")[:SNIPPET_MAX_CHARS]
        email_list.append({
            "id": e["id"],
            "sender": e["sender"],
            "sender_email": e["sender_email"],
            "subject": e["subject"],
            "snippet": snippet,
            "is_vip_sender": vip,
        })

    prompt = f"Analyze these {len(email_list)} emails:\n{json.dumps(email_list, indent=2)}"

    messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=prompt),
    ]

    response = llm.invoke(messages)
    content = response.content.strip()

    # Strip markdown if present
    if content.startswith("```"):
        content = content.split("```")[1]
        if content.startswith("json"):
            content = content[4:]
    content = content.strip()

    try:
        return json.loads(content)
    except json.JSONDecodeError:
        return [{"id": e["id"], "priority_label": "informational", "priority_score": 0.5,
                 "requires_action": False, "reason": "Analysis failed", "draft_reply": None}
                for e in batch]


def analyze_emails(emails: list, sender_profiles: dict = {}) -> list:
    if not emails:
        return []

    results = []
    for i in range(0, len(emails), BATCH_SIZE):
        batch = emails[i:i + BATCH_SIZE]
        batch_results = _analyze_batch(batch, sender_profiles)
        results.extend(batch_results)

    return results

def generate_briefing_summary(emails: list, anomalies: list = []) -> str:
    urgent = [e for e in emails if e.get("priority_label") == "urgent"]
    informational = [e for e in emails if e.get("priority_label") == "informational"]
    noise = [e for e in emails if e.get("priority_label") == "noise"]
    actionable = [e for e in emails if e.get("requires_action")]

    context = {
        "total": len(emails),
        "urgent": [{"subject": e.get("subject"), "sender": e.get("sender"), "reason": e.get("reason")} for e in urgent],
        "actionable": [{"subject": e.get("subject"), "sender": e.get("sender")} for e in actionable],
        "informational_count": len(informational),
        "noise_count": len(noise),
        "anomalies": anomalies,
    }

    prompt = f"""Based on this email analysis data, write a concise daily briefing in 3-5 sentences.
Be direct, mention the most important emails by name, and highlight anything requiring action.
Data: {json.dumps(context)}"""

    messages = [
        SystemMessage(content="You are a smart executive assistant writing a daily email briefing. Be concise and actionable."),
        HumanMessage(content=prompt),
    ]

    response = llm.invoke(messages)
    return response.content.strip()

def detect_anomalies(emails: list, historical_avg: float = 10.0) -> list:
    anomalies = []
    total = len(emails)

    if total > historical_avg * 2:
        anomalies.append(f"Unusual volume: received {total} emails (2x your average of {int(historical_avg)})")

    # Check for unusual senders
    senders = [e.get("sender_email", "") for e in emails]
    sender_counts = {}
    for s in senders:
        sender_counts[s] = sender_counts.get(s, 0) + 1

    for sender, count in sender_counts.items():
        if count > 5:
            anomalies.append(f"High volume from {sender}: {count} emails")

    return anomalies
