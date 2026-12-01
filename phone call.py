import os
import sqlite3
from datetime import datetime

import anthropic
from dotenv import load_dotenv
from flask import Flask, jsonify, request
from twilio.rest import Client
from twilio.twiml.voice_response import Gather, VoiceResponse

load_dotenv()

app = Flask(__name__)
DB = "tasks.db"
MODEL = "claude-sonnet-4-6"

claude = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY
twilio = Client(os.environ["TWILIO_ACCOUNT_SID"], os.environ["TWILIO_AUTH_TOKEN"])

PUBLIC_URL = os.environ["PUBLIC_URL"].rstrip("/")
TWILIO_NUMBER = os.environ["TWILIO_NUMBER"]
USER_PHONE = os.environ["USER_PHONE"]

SYSTEM_PROMPT = """You are a friendly task-management assistant speaking on a phone call.
A task has just been completed and you are calling the user to talk about it.
Rules:
- Speak in 1-3 short sentences. No lists, no markdown, no emojis.
- First turn: greet briefly, say which task was completed and the result.
- Then answer questions, suggest sensible next steps, and offer to add follow-up tasks.
- If the user is done or says goodbye, reply with a short farewell and end it with the exact token [END].
"""


def db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with db() as c:
        c.execute(
            """CREATE TABLE IF NOT EXISTS tasks(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                notes TEXT DEFAULT '',
                status TEXT DEFAULT 'pending',
                result TEXT DEFAULT '',
                created_at TEXT,
                completed_at TEXT)"""
        )
        c.execute(
            """CREATE TABLE IF NOT EXISTS turns(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                task_id INTEGER,
                role TEXT,
                content TEXT)"""
        )


def get_task(task_id):
    with db() as c:
        row = c.execute("SELECT * FROM tasks WHERE id=?", (task_id,)).fetchone()
    return dict(row) if row else None


def converse(task, user_text):
    with db() as c:
        c.execute(
            "INSERT INTO turns(task_id, role, content) VALUES (?,?,?)",
            (task["id"], "user", user_text),
        )
        history = c.execute(
            "SELECT role, content FROM turns WHERE task_id=? ORDER BY id", (task["id"],)
        ).fetchall()

    context = (
        f"Task: {task['title']}\nNotes: {task['notes']}\n"
        f"Result: {task['result'] or 'No details provided'}\n"
        f"Completed at: {task['completed_at']}"
    )
    resp = claude.messages.create(
        model=MODEL,
        max_tokens=300,
        system=SYSTEM_PROMPT + "\n\n" + context,
        messages=[{"role": r["role"], "content": r["content"]} for r in history],
    )
    reply = resp.content[0].text.strip()
    with db() as c:
        c.execute(
            "INSERT INTO turns(task_id, role, content) VALUES (?,?,?)",
            (task["id"], "assistant", reply),
        )
    return reply


@app.post("/tasks")
def add_task():
    data = request.get_json(force=True)
    with db() as c:
        cur = c.execute(
            "INSERT INTO tasks(title, notes, created_at) VALUES (?,?,?)",
            (data["title"], data.get("notes", ""), datetime.now().isoformat()),
        )
    return jsonify(get_task(cur.lastrowid)), 201


@app.get("/tasks")
def list_tasks():
    with db() as c:
        rows = c.execute("SELECT * FROM tasks ORDER BY id DESC").fetchall()
    return jsonify([dict(r) for r in rows])


@app.post("/tasks/<int:task_id>/complete")
def complete_task(task_id):
    task = get_task(task_id)
    if not task:
        return jsonify(error="not found"), 404

    data = request.get_json(silent=True) or {}
    with db() as c:
        c.execute(
            "UPDATE tasks SET status='done', result=?, completed_at=? WHERE id=?",
            (data.get("result", ""), datetime.now().isoformat(), task_id),
        )

    call = twilio.calls.create(
        to=USER_PHONE,
        from_=TWILIO_NUMBER,
        url=f"{PUBLIC_URL}/voice/{task_id}",
        method="POST",
    )
    return jsonify(status="done", call_sid=call.sid)


@app.post("/voice/<int:task_id>")
def voice(task_id):
    task = get_task(task_id)
    speech = request.form.get("SpeechResult")

    user_text = speech if speech else "[The user just picked up the phone.]"
    reply = converse(task, user_text)
    ending = "[END]" in reply
    spoken = reply.replace("[END]", "").strip()

    vr = VoiceResponse()
    if ending:
        vr.say(spoken, voice="Polly.Joanna")
        vr.hangup()
    else:
        gather = Gather(
            input="speech",
            action=f"{PUBLIC_URL}/voice/{task_id}",
            method="POST",
            speechTimeout="auto",
            language="en-IN",
        )
        gather.say(spoken, voice="Polly.Joanna")
        vr.append(gather)
        vr.say("I didn't catch that. Goodbye!")
        vr.hangup()
    return str(vr), 200, {"Content-Type": "text/xml"}


if __name__ == "__main__":
    init_db()
    app.run(port=5000)