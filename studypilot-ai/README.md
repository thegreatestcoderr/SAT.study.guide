# StudyPilot AI

An original SAT-style practice app for students, with local accounts, explanations, mistake tracking, a transparent adaptive heuristic, and optional AI hints. **Not affiliated with or endorsed by College Board. Not an official SAT score or adaptive algorithm.**

## Setup (Python 3.12+)

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
cp .env.example .env
streamlit run app.py
```

Create an account in the app. Progress is saved in `data/progress.sqlite` locally. Run `pytest -q` for tests.

## Architecture
Student → Streamlit → practice/scoring/adaptive engine → original JSON question bank; Streamlit → SQLite progress; optional tutor → parent-managed hosted API or local Ollama, with stored-hint fallback.

## Features
- Reading and Writing or Math; original multiple-choice questions
- Filters, hints, explanations, scoring, local user accounts
- SQLite attempts, skill mastery, mistake reasons, session trends
- Short adaptive heuristic, with difficulty-change rationale
- Sample timed simulation (not a full official-length test)
- Optional OpenAI or Ollama integration; API keys are never committed

## Limitations, privacy, and safety
- Sample bank is small and includes templated questions; some reading questions repeat. Expand and review before publishing.
- The adaptive rule is transparent and is not the College Board algorithm.
- Local SQLite and local accounts are **not suitable for public multi-user cloud deployment** without stronger authentication, per-user data controls, hosted persistent database, and privacy review.
- AI output may be incorrect and can occasionally reveal an answer despite instructions. Stored explanations are authoritative. Hosted AI sends the question and selected answer to the configured provider; obtain parental approval.
- Do not enter real names or sensitive student data. Do not commit `.env` or SQLite files.

## Screenshots and demo
Run `streamlit run app.py` locally to view the app. Add reviewed screenshots in `docs/` before publishing.

## Testing
`pytest -q`; review `.env` exclusion with `git status --ignored`; test fresh installation and parent usability before any deployment.

## Roadmap
Image-based math input/OCR, voice tutor, embeddings/semantic search, native mobile app, real full-length simulation, cloud database, hardened accounts, broader question bank, accessibility and parent usability testing.

## Deployment
Streamlit Community Cloud is optional and **not recommended yet** because local SQLite persistence and account security need production redesign. See release checklist.
