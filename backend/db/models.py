from sqlalchemy import create_engine, Column, String, Integer, Float, DateTime, Text, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime

Base = declarative_base()
engine = create_engine("sqlite:///email_agent.db", connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine)

class Email(Base):
    __tablename__ = "emails"
    id = Column(String, primary_key=True)
    sender = Column(String)
    sender_email = Column(String)
    subject = Column(String)
    snippet = Column(Text)
    body = Column(Text)
    received_at = Column(DateTime)
    priority_score = Column(Float, default=0.0)
    priority_label = Column(String, default="informational")
    is_vip = Column(Boolean, default=False)
    requires_action = Column(Boolean, default=False)
    draft_reply = Column(Text, nullable=True)
    fetched_at = Column(DateTime, default=datetime.utcnow)

class Briefing(Base):
    __tablename__ = "briefings"
    id = Column(Integer, primary_key=True, autoincrement=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    summary = Column(Text)
    urgent_count = Column(Integer, default=0)
    informational_count = Column(Integer, default=0)
    noise_count = Column(Integer, default=0)
    anomalies = Column(Text, nullable=True)
    raw_json = Column(Text, nullable=True)

class SenderProfile(Base):
    __tablename__ = "sender_profiles"
    email = Column(String, primary_key=True)
    name = Column(String)
    email_count = Column(Integer, default=0)
    is_vip = Column(Boolean, default=False)
    avg_priority = Column(Float, default=0.0)
    last_seen = Column(DateTime, default=datetime.utcnow)

class UserFeedback(Base):
    __tablename__ = "user_feedback"
    id = Column(Integer, primary_key=True, autoincrement=True)
    email_id = Column(String)
    feedback = Column(String)  # "important", "noise", "vip"
    created_at = Column(DateTime, default=datetime.utcnow)

def init_db():
    Base.metadata.create_all(engine)
