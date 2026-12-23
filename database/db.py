"""
SQLite persistence layer for Zera Desk AI / TeleAssist.

Stores:
  - tickets: created by the confidence-based fallback mechanism (Section:
    Confidence-Based Fallback Mechanism) whenever retrieval confidence,
    LLM uncertainty, or negative sentiment triggers escalation.
  - conversations: full turn-by-turn interaction log used for evaluation
    metrics (ARR, TCR, routing precision, etc.) and for attaching context
    to escalated tickets.
"""
import sqlite3
import uuid
import os
import threading
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "zera_desk.db")
_lock = threading.Lock()


def get_connection():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with _lock:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS tickets (
                id TEXT PRIMARY KEY,
                session_id TEXT,
                category TEXT,
                priority TEXT,
                reason TEXT,
                query TEXT,
                conversation_context TEXT,
                sentiment_label TEXT,
                sentiment_score REAL,
                status TEXT DEFAULT 'open',
                created_at TEXT
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT,
                role TEXT,
                message TEXT,
                agent TEXT,
                intent TEXT,
                sentiment_label TEXT,
                sentiment_score REAL,
                language TEXT,
                retrieval_score REAL,
                escalated INTEGER DEFAULT 0,
                created_at TEXT
            )
        """)
        conn.commit()
        conn.close()


def log_turn(session_id, role, message, agent=None, intent=None,
             sentiment_label=None, sentiment_score=None, language=None,
             retrieval_score=None, escalated=False):
    with _lock:
        conn = get_connection()
        conn.execute("""
            INSERT INTO conversations
            (session_id, role, message, agent, intent, sentiment_label,
             sentiment_score, language, retrieval_score, escalated, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (session_id, role, message, agent, intent, sentiment_label,
              sentiment_score, language, retrieval_score, int(escalated),
              datetime.utcnow().isoformat()))
        conn.commit()
        conn.close()


def create_ticket(session_id, category, priority, reason, query,
                   conversation_context="", sentiment_label=None,
                   sentiment_score=None):
    ticket_id = "TCK-" + uuid.uuid4().hex[:8].upper()
    with _lock:
        conn = get_connection()
        conn.execute("""
            INSERT INTO tickets
            (id, session_id, category, priority, reason, query,
             conversation_context, sentiment_label, sentiment_score,
             status, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'open', ?)
        """, (ticket_id, session_id, category, priority, reason, query,
              conversation_context, sentiment_label, sentiment_score,
              datetime.utcnow().isoformat()))
        conn.commit()
        conn.close()
    return ticket_id


def get_tickets(session_id=None, limit=50):
    with _lock:
        conn = get_connection()
        if session_id:
            rows = conn.execute(
                "SELECT * FROM tickets WHERE session_id = ? ORDER BY created_at DESC LIMIT ?",
                (session_id, limit)
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT * FROM tickets ORDER BY created_at DESC LIMIT ?", (limit,)
            ).fetchall()
        conn.close()
        return [dict(r) for r in rows]


def get_conversation(session_id, limit=200):
    with _lock:
        conn = get_connection()
        rows = conn.execute(
            "SELECT * FROM conversations WHERE session_id = ? ORDER BY id ASC LIMIT ?",
            (session_id, limit)
        ).fetchall()
        conn.close()
        return [dict(r) for r in rows]


def get_stats():
    with _lock:
        conn = get_connection()
        total_turns = conn.execute(
            "SELECT COUNT(*) c FROM conversations WHERE role='user'"
        ).fetchone()["c"]
        escalated = conn.execute(
            "SELECT COUNT(*) c FROM conversations WHERE escalated=1"
        ).fetchone()["c"]
        total_tickets = conn.execute("SELECT COUNT(*) c FROM tickets").fetchone()["c"]
        by_intent = conn.execute(
            "SELECT intent, COUNT(*) c FROM conversations WHERE intent IS NOT NULL GROUP BY intent"
        ).fetchall()
        by_priority = conn.execute(
            "SELECT priority, COUNT(*) c FROM tickets GROUP BY priority"
        ).fetchall()
        conn.close()
        return {
            "total_user_turns": total_turns,
            "escalated_turns": escalated,
            "total_tickets": total_tickets,
            "autonomous_resolution_rate": round(
                100 * (total_turns - escalated) / total_turns, 1
            ) if total_turns else 0.0,
            "by_intent": {r["intent"]: r["c"] for r in by_intent},
            "by_priority": {r["priority"]: r["c"] for r in by_priority},
        }
