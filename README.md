# Email Intelligence Agent

An AI-powered email agent that connects to your Gmail inbox, detects meaningful signals, and delivers a structured daily briefing automatically.

## Features

- Gmail OAuth integration
- AI-powered priority scoring (urgent / informational / noise)
- Sender relationship modeling with VIP contacts
- Anomaly detection (unusual email volume, spikes per sender)
- Draft reply suggestions for actionable emails
- Personalization via user feedback
- Daily automated briefing via scheduler
- React dashboard UI

## Tech Stack

- **Backend**: Python, FastAPI, LangChain, Groq (LLaMA 3.3)
- **Frontend**: React + Vite
- **Database**: SQLite
- **Scheduler**: APScheduler

## Setup

### 1. Clone the repo

```bash
git clone https://github.com/yourusername/email-agent.git
cd email-agent
```

### 2. Install Python dependencies

```bash
pip install -r requirements.txt
```

### 3. Install frontend dependencies

```bash
cd frontend
npm install
cd ..
```

### 4. Get your API keys

**Groq API Key** (free):
- Go to https://console.groq.com
- Create an API key

**Google OAuth credentials**:
- Go to https://console.cloud.google.com
- Create a project, enable Gmail API
- Create OAuth 2.0 Client ID (Desktop app)
- Download JSON and save as `credentials.json` in the project root
- Add your Gmail as a test user in OAuth consent screen

### 5. Configure environment

Create a `.env` file in the project root:

```
GROQ_API_KEY=your_groq_api_key_here
BRIEFING_HOUR=8
BRIEFING_MINUTE=0
```

### 6. Run the app

**Terminal 1 — Backend:**
```bash
python -m uvicorn backend.main:app --reload --port 8000
```

**Terminal 2 — Frontend:**
```bash
cd frontend
npm run dev
```

Open http://localhost:5173 in your browser.

### 7. First run

Click **"Run Now"** on the dashboard. A browser window will open for Google sign-in. After authenticating, the agent will fetch and analyze your inbox.

The daily briefing runs automatically at the time set in `.env` (default: 8:00 AM).

## Notes

- `credentials.json` and `token.pickle` are excluded from git — each user needs their own
- `.env` is excluded from git — never commit your API keys
- The SQLite database (`email_agent.db`) is created automatically on first run





<img width="1669" height="1229" alt="image" src="https://github.com/user-attachments/assets/c4f22999-19b6-40c0-baa0-a8f5980d4a30" />

<img width="1859" height="1328" alt="image" src="https://github.com/user-attachments/assets/1779da18-12a7-449d-a678-bf818745d383" />

<img width="854" height="650" alt="image" src="https://github.com/user-attachments/assets/1641e87d-0eca-4669-8742-39bd7ca9be0b" />





