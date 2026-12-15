"""Team availability dashboard: Flask API backed by SQLite."""
import sqlite3
from pathlib import Path

from flask import Flask, g, jsonify, render_template, request

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_DB = BASE_DIR / "team.db"

SAMPLE_MEMBERS = [
    ("Amina Otieno", "Product Designer", True),
    ("Brian Kiptoo", "Backend Engineer", False),
    ("Cynthia Wanjiru", "Frontend Engineer", True),
    ("David Mwangi", "Data Analyst", True),
    ("Esther Achieng", "QA Engineer", False),
    ("Felix Kamau", "DevOps Engineer", True),
    ("Grace Njeri", "Project Manager", False),
]


def connect(db_path):
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path):
    """Create the members table and seed sample data on first run."""
    conn = connect(db_path)
    try:
        conn.execute(
            """CREATE TABLE IF NOT EXISTS members (
                   id        INTEGER PRIMARY KEY AUTOINCREMENT,
                   name      TEXT    NOT NULL,
                   role      TEXT    NOT NULL,
                   available INTEGER NOT NULL DEFAULT 0
                                     CHECK (available IN (0, 1))
               )"""
        )
        if conn.execute("SELECT COUNT(*) FROM members").fetchone()[0] == 0:
            conn.executemany(
                "INSERT INTO members (name, role, available) VALUES (?, ?, ?)",
                [(name, role, int(avail)) for name, role, avail in SAMPLE_MEMBERS],
            )
        conn.commit()
    finally:
        conn.close()


def row_to_member(row):
    return {
        "id": row["id"],
        "name": row["name"],
        "role": row["role"],
        "available": bool(row["available"]),
    }


def create_app(db_path=DEFAULT_DB):
    app = Flask(__name__)
    init_db(db_path)

    def get_db():
        if "db" not in g:
            g.db = connect(db_path)
        return g.db

    @app.teardown_appcontext
    def close_db(_exc):
        db = g.pop("db", None)
        if db is not None:
            db.close()

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.get("/members")
    def list_members():
        rows = get_db().execute(
            "SELECT id, name, role, available FROM members ORDER BY id"
        ).fetchall()
        return jsonify([row_to_member(r) for r in rows])

    @app.patch("/members/<int:member_id>")
    def update_member(member_id):
        data = request.get_json(silent=True)
        if not isinstance(data, dict) or not isinstance(data.get("available"), bool):
            return jsonify(error='Body must be JSON like {"available": true}'), 400

        db = get_db()
        cur = db.execute(
            "UPDATE members SET available = ? WHERE id = ?",
            (int(data["available"]), member_id),
        )
        db.commit()
        if cur.rowcount == 0:
            return jsonify(error="Member not found"), 404

        row = db.execute(
            "SELECT id, name, role, available FROM members WHERE id = ?",
            (member_id,),
        ).fetchone()
        return jsonify(row_to_member(row))

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
