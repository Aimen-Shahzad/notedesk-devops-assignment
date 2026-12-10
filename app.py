import os
from pathlib import Path

import psycopg
from flask import Flask, redirect, render_template, request, url_for

app = Flask(__name__)


def get_connection():
    return psycopg.connect(
        host=os.environ["DB_HOST"],
        dbname=os.environ["DB_NAME"],
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        connect_timeout=5,
    )


@app.cli.command("init-db")
def init_db():
    schema_sql = Path(__file__).with_name("schema.sql").read_text(encoding="utf-8")
    with get_connection() as conn:
        conn.execute(schema_sql)


@app.get("/")
def index():
    with get_connection() as conn:
        notes = conn.execute(
            "SELECT id, course, title, reviewed FROM notes ORDER BY id DESC"
        ).fetchall()
    return render_template("index.html", notes=notes)


@app.post("/notes")
def create_note():
    course = request.form.get("course", "").strip().upper() or "GENERAL"
    title = request.form.get("title", "").strip()
    if not 1 <= len(title) <= 140:
        return "Note title must be between 1 and 140 characters.", 400
    if len(course) > 24:
        return "Course code must be at most 24 characters.", 400
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO notes (course, title) VALUES (%s, %s)",
            (course, title),
        )
    return redirect(url_for("index"), code=303)


@app.post("/notes/<int:note_id>/review")
def mark_reviewed(note_id):
    with get_connection() as conn:
        conn.execute("UPDATE notes SET reviewed = TRUE WHERE id = %s", (note_id,))
    return redirect(url_for("index"), code=303)


@app.get("/health")
def health():
    try:
        with get_connection() as conn:
            conn.execute("SELECT 1 FROM notes LIMIT 1")
    except psycopg.Error:
        return {"status": "unavailable", "database": "disconnected"}, 503
    return {"status": "ok", "database": "connected"}
