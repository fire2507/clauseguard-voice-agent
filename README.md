# ClauseGuard

ClauseGuard is an AI contract review and negotiation practice app. You load or upload a contract (like a job offer or agreement), break it into clauses, and practice reviewing or negotiating it in real time.

## What It Does

- **Splits Contracts Into Clauses:** Breaks uploaded `.txt` or `.pdf` contracts—or the built-in sample offer—into separate clauses so you can focus on one part at a time.
- **Audit Mode:** Acts like a helpful reviewer that spots risky or one-sided terms (such as broad IP or side-project claims) and suggests cleaner replacement wording ("redlines").
- **Roleplay Mode:** Acts like a firm recruiter or counterparty so you can practice negotiating terms out loud or by text.
- **Tracks Leverage & Concessions:** Updates a negotiation leverage score (`0–100`), records risky concessions, and saves proposed redlines as you go.
- **Voice & Barge-In Support:** Uses browser speech to speak replies out loud and lets you interrupt ("Barge In") whenever you want to jump in.

## When & How to Use It

- **Before a Job Offer or Contract Review:** Test tricky clauses, spot traps early, and prepare clear redlines before signing.
- **Before Negotiation Calls or Interviews:** Practice pushing back in Roleplay Mode so you stay calm and avoid giving away leverage too quickly.
- **Step-by-Step Workflow:**
  1. Start the backend API and Streamlit UI.
  2. Click **Load Sample Offer** or upload a `.txt` / `.pdf` contract.
  3. Choose **Audit Mode** or **Roleplay Mode**.
  4. Ask questions, request redlines, or test replies, using **Barge In** to stop speech anytime.

## Tech Stack Used

- **Backend:** Python 3.11, FastAPI, Uvicorn, WebSockets, Pydantic, `pypdf`, `httpx`
- **Frontend:** Streamlit (with browser speech synthesis and audio input)
- **Testing & Tooling:** `pytest`, `pytest-asyncio`, Conda (`clauseguard` environment), Git & GitHub

## Project Summary (STAR)

- **Situation:** Reviewing contracts and practicing tough negotiations on your own is hard when you do not get instant feedback on risky clauses or weak concessions.
- **Task:** Build an interactive app that parses contracts into clauses, switches between coaching and negotiation roleplay, and tracks negotiation leverage in real time.
- **Action:** Built a FastAPI backend with clause parsing, Pydantic session state, streaming responses, and barge-in cancellation, paired with a Streamlit UI for live testing, redline tracking, and concession alerts.
- **Result:** Created a working end-to-end prototype with unit tests (`pytest`) and a fallback mode that runs locally without needing external API keys to get started.
