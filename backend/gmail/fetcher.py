import base64
import email as email_lib
from datetime import datetime, timezone
from backend.gmail.auth import get_gmail_service

def fetch_emails(max_results=50, query="newer_than:1d"):
    service = get_gmail_service()
    results = service.users().messages().list(
        userId="me", maxResults=max_results, q=query
    ).execute()

    messages = results.get("messages", [])
    emails = []

    for msg in messages:
        data = service.users().messages().get(
            userId="me", id=msg["id"], format="full"
        ).execute()
        parsed = parse_message(data)
        if parsed:
            emails.append(parsed)

    return emails

def parse_message(data):
    headers = {h["name"]: h["value"] for h in data["payload"].get("headers", [])}
    sender_full = headers.get("From", "Unknown")
    subject = headers.get("Subject", "(no subject)")
    date_str = headers.get("Date", "")

    # Parse sender name and email
    if "<" in sender_full:
        name = sender_full.split("<")[0].strip().strip('"')
        email_addr = sender_full.split("<")[1].replace(">", "").strip()
    else:
        name = sender_full
        email_addr = sender_full

    # Parse date
    try:
        from email.utils import parsedate_to_datetime
        received_at = parsedate_to_datetime(date_str)
        if received_at.tzinfo is not None:
            received_at = received_at.astimezone(timezone.utc).replace(tzinfo=None)
    except Exception:
        received_at = datetime.utcnow()

    body = extract_body(data["payload"])

    return {
        "id": data["id"],
        "sender": name,
        "sender_email": email_addr,
        "subject": subject,
        "snippet": data.get("snippet", ""),
        "body": body[:2000],  # cap body length
        "received_at": received_at,
    }

def extract_body(payload):
    if "parts" in payload:
        for part in payload["parts"]:
            if part["mimeType"] == "text/plain":
                data = part["body"].get("data", "")
                if data:
                    return base64.urlsafe_b64decode(data).decode("utf-8", errors="ignore")
        # fallback to html
        for part in payload["parts"]:
            if part["mimeType"] == "text/html":
                data = part["body"].get("data", "")
                if data:
                    text = base64.urlsafe_b64decode(data).decode("utf-8", errors="ignore")
                    return text[:2000]
    else:
        data = payload.get("body", {}).get("data", "")
        if data:
            return base64.urlsafe_b64decode(data).decode("utf-8", errors="ignore")
    return ""
