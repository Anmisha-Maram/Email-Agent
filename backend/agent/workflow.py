import json
from datetime import datetime
from backend.gmail.fetcher import fetch_emails
from backend.agent.analyzer import analyze_emails, generate_briefing_summary, detect_anomalies
from backend.db.models import SessionLocal, Email, Briefing, SenderProfile, init_db

def run_daily_briefing(query="newer_than:1d"):
    init_db()
    db = SessionLocal()

    try:
        # 1. Fetch emails
        print("[Agent] Fetching emails...")
        raw_emails = fetch_emails(max_results=10, query=query)
        print(f"[Agent] Fetched {len(raw_emails)} emails")

        if not raw_emails:
            return {"message": "No emails found", "briefing": None}

        # 2. Load sender profiles for VIP context
        sender_profiles = {}
        profiles = db.query(SenderProfile).all()
        for p in profiles:
            sender_profiles[p.email] = {"is_vip": p.is_vip, "email_count": p.email_count}

        # 3. Analyze with AI
        print("[Agent] Analyzing emails with AI...")
        analysis_results = analyze_emails(raw_emails, sender_profiles)

        # 4. Merge analysis back into emails
        analysis_map = {r["id"]: r for r in analysis_results}
        enriched_emails = []
        for e in raw_emails:
            a = analysis_map.get(e["id"], {})
            enriched = {**e, **a}
            enriched_emails.append(enriched)

        # 5. Detect anomalies
        historical_avg = db.query(Email).count() / max(1, 7)  # rough weekly avg
        anomalies = detect_anomalies(enriched_emails, historical_avg)

        # 6. Generate summary
        print("[Agent] Generating briefing summary...")
        summary = generate_briefing_summary(enriched_emails, anomalies)

        # 7. Save emails to DB
        for e in enriched_emails:
            existing = db.query(Email).filter(Email.id == e["id"]).first()
            if not existing:
                db_email = Email(
                    id=e["id"],
                    sender=e.get("sender", ""),
                    sender_email=e.get("sender_email", ""),
                    subject=e.get("subject", ""),
                    snippet=e.get("snippet", ""),
                    body=e.get("body", ""),
                    received_at=e.get("received_at", datetime.utcnow()),
                    priority_score=e.get("priority_score", 0.5),
                    priority_label=e.get("priority_label", "informational"),
                    is_vip=e.get("is_vip_sender", False),
                    requires_action=e.get("requires_action", False),
                    draft_reply=e.get("draft_reply"),
                )
                db.add(db_email)

            # Update sender profile
            sender_email = e.get("sender_email", "")
            if sender_email:
                profile = db.query(SenderProfile).filter(SenderProfile.email == sender_email).first()
                if profile:
                    profile.email_count += 1
                    profile.last_seen = datetime.utcnow()
                    old_avg = profile.avg_priority
                    profile.avg_priority = (old_avg + e.get("priority_score", 0.5)) / 2
                else:
                    profile = SenderProfile(
                        email=sender_email,
                        name=e.get("sender", ""),
                        email_count=1,
                        avg_priority=e.get("priority_score", 0.5),
                    )
                    db.add(profile)

        # 8. Save briefing
        urgent_count = sum(1 for e in enriched_emails if e.get("priority_label") == "urgent")
        info_count = sum(1 for e in enriched_emails if e.get("priority_label") == "informational")
        noise_count = sum(1 for e in enriched_emails if e.get("priority_label") == "noise")

        briefing = Briefing(
            summary=summary,
            urgent_count=urgent_count,
            informational_count=info_count,
            noise_count=noise_count,
            anomalies=json.dumps(anomalies),
            raw_json=json.dumps([{
                "id": e["id"],
                "subject": e.get("subject"),
                "sender": e.get("sender"),
                "sender_email": e.get("sender_email"),
                "priority_label": e.get("priority_label"),
                "priority_score": e.get("priority_score"),
                "requires_action": e.get("requires_action"),
                "reason": e.get("reason"),
                "draft_reply": e.get("draft_reply"),
                "received_at": e.get("received_at", datetime.utcnow()).isoformat(),
            } for e in enriched_emails]),
        )
        db.add(briefing)
        db.commit()

        print(f"[Agent] Briefing complete. Urgent: {urgent_count}, Info: {info_count}, Noise: {noise_count}")

        return {
            "briefing_id": briefing.id,
            "summary": summary,
            "urgent_count": urgent_count,
            "informational_count": info_count,
            "noise_count": noise_count,
            "anomalies": anomalies,
            "emails": json.loads(briefing.raw_json),
        }

    finally:
        db.close()
