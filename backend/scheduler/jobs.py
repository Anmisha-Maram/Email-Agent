import os
from apscheduler.schedulers.background import BackgroundScheduler
from dotenv import load_dotenv

load_dotenv()

scheduler = BackgroundScheduler()

def start_scheduler():
    from backend.agent.workflow import run_daily_briefing

    hour = int(os.getenv("BRIEFING_HOUR", 8))
    minute = int(os.getenv("BRIEFING_MINUTE", 0))

    scheduler.add_job(
        run_daily_briefing,
        trigger="cron",
        hour=hour,
        minute=minute,
        id="daily_briefing",
        replace_existing=True,
    )
    scheduler.start()
    print(f"[Scheduler] Daily briefing scheduled at {hour:02d}:{minute:02d}")

def stop_scheduler():
    if scheduler.running:
        scheduler.shutdown()
