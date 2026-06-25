import os
import sqlite3
import json
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "boardroom.db")

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    
    # Sessions Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS sessions (
        session_id TEXT PRIMARY KEY,
        question TEXT NOT NULL,
        summary TEXT,
        pros TEXT, -- JSON array of strings
        cons TEXT, -- JSON array of strings
        risks TEXT, -- JSON array of strings
        recommendation TEXT,
        plan TEXT, -- JSON array of strings (next 30 days)
        confidence REAL,
        timestamp TEXT
    )
    """)
    
    # Agent Responses Table (Boardroom Debate Cards)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS agent_responses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        session_id TEXT NOT NULL,
        agent_name TEXT NOT NULL,
        response_text TEXT NOT NULL,
        timestamp TEXT,
        FOREIGN KEY (session_id) REFERENCES sessions(session_id) ON DELETE CASCADE
    )
    """)
    
    # Reports Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS reports (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        session_id TEXT NOT NULL,
        pdf_path TEXT NOT NULL,
        timestamp TEXT,
        FOREIGN KEY (session_id) REFERENCES sessions(session_id) ON DELETE CASCADE
    )
    """)
    
    conn.commit()
    conn.close()

def save_session(session_id: str, question: str, summary: str, pros: list, cons: list, risks: list, recommendation: str, plan: list, confidence: float):
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
    INSERT OR REPLACE INTO sessions (session_id, question, summary, pros, cons, risks, recommendation, plan, confidence, timestamp)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        session_id,
        question,
        summary,
        json.dumps(pros),
        json.dumps(cons),
        json.dumps(risks),
        recommendation,
        json.dumps(plan),
        confidence,
        datetime.now().isoformat()
    ))
    
    conn.commit()
    conn.close()

def save_agent_response(session_id: str, agent_name: str, response_text: str):
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
    INSERT INTO agent_responses (session_id, agent_name, response_text, timestamp)
    VALUES (?, ?, ?, ?)
    """, (
        session_id,
        agent_name,
        response_text,
        datetime.now().isoformat()
    ))
    
    conn.commit()
    conn.close()

def save_report(session_id: str, pdf_path: str):
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
    INSERT OR REPLACE INTO reports (session_id, pdf_path, timestamp)
    VALUES (?, ?, ?)
    """, (
        session_id,
        pdf_path,
        datetime.now().isoformat()
    ))
    
    conn.commit()
    conn.close()

def get_session(session_id: str):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM sessions WHERE session_id = ?", (session_id,))
    row = cursor.fetchone()
    conn.close()
    if row:
        data = dict(row)
        data['pros'] = json.loads(data['pros']) if data['pros'] else []
        data['cons'] = json.loads(data['cons']) if data['cons'] else []
        data['risks'] = json.loads(data['risks']) if data['risks'] else []
        data['plan'] = json.loads(data['plan']) if data['plan'] else []
        return data
    return None

def get_session_responses(session_id: str):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT agent_name, response_text, timestamp FROM agent_responses WHERE session_id = ? ORDER BY id ASC", (session_id,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def get_all_sessions():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT session_id, question, timestamp, confidence, recommendation FROM sessions ORDER BY timestamp DESC")
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def get_report_path(session_id: str):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT pdf_path FROM reports WHERE session_id = ?", (session_id,))
    row = cursor.fetchone()
    conn.close()
    return row['pdf_path'] if row else None
