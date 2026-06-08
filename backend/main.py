import json
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

from backend.db.models import init_db, SessionLocal, Briefing, Email, SenderProfile, UserFeedback
from backend.scheduler.jobs import start_scheduler, stop_scheduler
from backend.agent.workflow import run_daily_briefing

app = FastAPI(title="Email Intelligence Agent")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def startup():
    init_db()
    start_scheduler()

@app.on_event("shutdown")
def shutdown():
    stop_scheduler()

@app.get("/")
def root():
    return {"status": "Email Intelligence Agent running"}

@app.post("/api/run-briefing")
def trigger_briefing(background_tasks: BackgroundTasks):
    background_tasks.add_task(run_daily_briefing)
    return {"message": "Briefing started in background"}

@app.post("/api/run-briefing/sync")
def trigger_briefing_sync():
    try:
        result = run_daily_briefing()
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/briefings")
def get_briefings(limit: int = 10):
    db = SessionLocal()
    try:
        briefings = db.query(Briefing).order_by(Briefing.created_at.desc()).limit(limit).all()
        return [
            {
                "id": b.id,
                "created_at": b.created_at.isoformat(),
                "summary": b.summary,
                "urgent_count": b.urgent_count,
                "informational_count": b.informational_count,
                "noise_count": b.noise_count,
                "anomalies": json.loads(b.anomalies) if b.anomalies else [],
            }
            for b in briefings
        ]
    finally:
        db.close()

@app.get("/api/briefings/{briefing_id}")
def get_briefing(briefing_id: int):
    db = SessionLocal()
    try:
        b = db.query(Briefing).filter(Briefing.id == briefing_id).first()
        if not b:
            raise HTTPException(status_code=404, detail="Briefing not found")
        return {
            "id": b.id,
            "created_at": b.created_at.isoformat(),
            "summary": b.summary,
            "urgent_count": b.urgent_count,
            "informational_count": b.informational_count,
            "noise_count": b.noise_count,
            "anomalies": json.loads(b.anomalies) if b.anomalies else [],
            "emails": json.loads(b.raw_json) if b.raw_json else [],
        }
    finally:
        db.close()

@app.get("/api/emails")
def get_emails(priority: str = None, limit: int = 50):
    db = SessionLocal()
    try:
        q = db.query(Email).order_by(Email.priority_score.desc())
        if priority:
            q = q.filter(Email.priority_label == priority)
        emails = q.limit(limit).all()
        return [
            {
                "id": e.id,
                "sender": e.sender,
                "sender_email": e.sender_email,
                "subject": e.subject,
                "snippet": e.snippet,
                "received_at": e.received_at.isoformat() if e.received_at else None,
                "priority_score": e.priority_score,
                "priority_label": e.priority_label,
                "is_vip": e.is_vip,
                "requires_action": e.requires_action,
                "draft_reply": e.draft_reply,
            }
            for e in emails
        ]
    finally:
        db.close()

@app.get("/api/emails/{email_id}")
def get_email(email_id: str):
    db = SessionLocal()
    try:
        e = db.query(Email).filter(Email.id == email_id).first()
        if not e:
            raise HTTPException(status_code=404, detail="Email not found")
        return {
            "id": e.id,
            "sender": e.sender,
            "sender_email": e.sender_email,
            "subject": e.subject,
            "snippet": e.snippet,
            "body": e.body,
            "received_at": e.received_at.isoformat() if e.received_at else None,
            "priority_score": e.priority_score,
            "priority_label": e.priority_label,
            "is_vip": e.is_vip,
            "requires_action": e.requires_action,
            "draft_reply": e.draft_reply,
        }
    finally:
        db.close()

class FeedbackRequest(BaseModel):
    email_id: str
    feedback: str  # "important", "noise", "vip"

@app.post("/api/feedback")
def submit_feedback(req: FeedbackRequest):
    db = SessionLocal()
    try:
        fb = UserFeedback(email_id=req.email_id, feedback=req.feedback)
        db.add(fb)

        # Apply feedback immediately
        email = db.query(Email).filter(Email.id == req.email_id).first()
        if email:
            if req.feedback == "vip":
                profile = db.query(SenderProfile).filter(SenderProfile.email == email.sender_email).first()
                if profile:
                    profile.is_vip = True
            elif req.feedback == "important":
                email.priority_label = "urgent"
                email.priority_score = 0.9
            elif req.feedback == "noise":
                email.priority_label = "noise"
                email.priority_score = 0.1

        db.commit()
        return {"message": "Feedback saved"}
    finally:
        db.close()

@app.get("/api/senders")
def get_senders():
    db = SessionLocal()
    try:
        senders = db.query(SenderProfile).order_by(SenderProfile.email_count.desc()).limit(20).all()
        return [
            {
                "email": s.email,
                "name": s.name,
                "email_count": s.email_count,
                "is_vip": s.is_vip,
                "avg_priority": s.avg_priority,
                "last_seen": s.last_seen.isoformat() if s.last_seen else None,
            }
            for s in senders
        ]
    finally:
        db.close()

class VIPRequest(BaseModel):
    email: str
    is_vip: bool

@app.post("/api/senders/vip")
def set_vip(req: VIPRequest):
    db = SessionLocal()
    try:
        profile = db.query(SenderProfile).filter(SenderProfile.email == req.email).first()
        if profile:
            profile.is_vip = req.is_vip
            db.commit()
        return {"message": "Updated"}
    finally:
        db.close()
