import sqlite3
from datetime import datetime, timezone
from pathlib import Path

REASONS = ['concept not known', 'misread question', 'calculation error', 'rushed', 'guessed', 'changed correct answer', 'other']

def connect(path='data/progress.sqlite'):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path, check_same_thread=False)
    db.execute('PRAGMA foreign_keys=ON')
    db.executescript('''
    CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, username TEXT UNIQUE NOT NULL, password_hash TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS sessions (id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id), started_at TEXT NOT NULL, finished_at TEXT, section TEXT, mode TEXT);
    CREATE TABLE IF NOT EXISTS attempts (id INTEGER PRIMARY KEY, session_id INTEGER NOT NULL REFERENCES sessions(id), timestamp TEXT NOT NULL, question_id TEXT NOT NULL, skill TEXT NOT NULL, difficulty INTEGER NOT NULL, correct INTEGER NOT NULL, selected_answer INTEGER NOT NULL, hints_used INTEGER NOT NULL, time_spent REAL, mistake_reason TEXT);
    CREATE TABLE IF NOT EXISTS mistakes (id INTEGER PRIMARY KEY, attempt_id INTEGER UNIQUE REFERENCES attempts(id), reason TEXT NOT NULL, notes TEXT DEFAULT '');
    CREATE TABLE IF NOT EXISTS skill_mastery (user_id INTEGER REFERENCES users(id), skill TEXT NOT NULL, correct INTEGER DEFAULT 0, total INTEGER DEFAULT 0, PRIMARY KEY(user_id, skill));
    ''')
    db.commit()
    return db

def record_attempt(db, session_id, user_id, question, selected, correct, hints, seconds, reason=None):
    now = datetime.now(timezone.utc).isoformat()
    cur = db.execute('INSERT INTO attempts(session_id,timestamp,question_id,skill,difficulty,correct,selected_answer,hints_used,time_spent,mistake_reason) VALUES(?,?,?,?,?,?,?,?,?,?)', (session_id,now,question.id,question.skill,question.difficulty,int(correct),selected,hints,seconds,reason))
    if not correct:
        db.execute('INSERT INTO mistakes(attempt_id,reason) VALUES(?,?)', (cur.lastrowid,reason or 'other'))
    db.execute('INSERT INTO skill_mastery(user_id,skill,correct,total) VALUES(?,?,?,1) ON CONFLICT(user_id,skill) DO UPDATE SET correct=correct+excluded.correct,total=total+1', (user_id,question.skill,int(correct)))
    db.commit()
