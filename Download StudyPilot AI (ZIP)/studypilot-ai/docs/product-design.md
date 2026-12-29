# Product design
Student → Streamlit UI → practice engine (JSON), progress tracker (SQLite), AI tutor (optional hosted/local model).

## Flows
Home → setup (section/domain/difficulty/count) → question/hint → answer/explanation → mistake reason → next → summary → progress.

## Adaptive rule
Start at medium; two correct with 0–1 hints each raises difficulty; two incorrect lowers it and stays in skill; three correct in skill recommends related practice. Bounds 1–3. The bank must contain suitable unused items; otherwise the current question sequence remains unchanged. Never represent this as College Board adaptive scoring.

## Privacy
Local pseudonymous accounts, salted password hashes, no student data in Git. Hosted tutor is optional and parent-managed. No public deployment until security and persistence review.
