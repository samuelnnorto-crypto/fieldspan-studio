"""Fieldspan | public studio site, project intake and a private lead desk."""

from __future__ import annotations

import os
import re
import secrets
import sqlite3
import threading
import time
from collections import deque
from datetime import datetime, timedelta, timezone
from functools import wraps
from io import BytesIO
from pathlib import Path

import xlsxwriter
from flask import abort, g, jsonify, render_template, request, send_file, session
from local_app import make_app, serve_app
from studio import BUDGETS, PROJECTS, SERVICES, STAGES

ROOT = Path(__file__).resolve().parent
SCHEMA = """
CREATE TABLE IF NOT EXISTS leads (
  ref TEXT PRIMARY KEY, created TEXT NOT NULL, sample INTEGER NOT NULL DEFAULT 0,
  name TEXT NOT NULL, email TEXT NOT NULL, company TEXT NOT NULL, service TEXT NOT NULL,
  location TEXT NOT NULL, budget TEXT NOT NULL, details TEXT NOT NULL,
  stage TEXT NOT NULL DEFAULT 'New', notes TEXT NOT NULL DEFAULT '',
  version INTEGER NOT NULL DEFAULT 1, request_id TEXT UNIQUE
);
CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT NOT NULL);
"""
SERVICES_LIST = [s[0] for s in SERVICES]


def now():
    return datetime.now(timezone.utc).replace(microsecond=0)


def database():
    if "db" not in g:
        from flask import current_app

        g.db = sqlite3.connect(current_app.config["DATABASE"], timeout=6)
        g.db.row_factory = sqlite3.Row
    return g.db


def init_db(seed):
    db = database()
    db.executescript(SCHEMA)
    with db:
        first = db.execute("INSERT OR IGNORE INTO settings VALUES ('featured','headland')").rowcount
        if first and seed:
            samples = [
                (
                    "Maya Chen",
                    "Reed Workshop",
                    2,
                    "Olympia, WA",
                    3,
                    "New",
                    "We’re planning a timber community room with a 14 m clear span. Could you outline a concept study for our first design review?",
                ),
                (
                    "Owen Park",
                    "Grove Trail Trust",
                    1,
                    "Bend, OR",
                    4,
                    "Reviewing",
                    "We need an options review for a walking bridge. One riverbank has very limited access for lifting equipment.",
                ),
                (
                    "Ada Brooks",
                    "Tern Architects",
                    0,
                    "Tofino, BC",
                    3,
                    "Quoted",
                    "Please provide a fee proposal for a two-storey house on sloping terrain. We can provide a survey and sections.",
                ),
                (
                    "Ravi Lane",
                    "Dune Co-op",
                    3,
                    "Astoria, OR",
                    2,
                    "Won",
                    "We are adapting an old warehouse into shared workshops and need to understand floor loading and openings.",
                ),
            ]
            for i, (name, company, svc, loc, budget, stage, brief) in enumerate(samples):
                db.execute(
                    """INSERT INTO leads
                   (ref,created,sample,name,email,company,service,location,budget,details,stage)
                   VALUES (?,?,1,?,?,?,?,?,?,?,?)""",
                    (
                        f"FS-DEMO-0{i + 1}",
                        (now() - timedelta(days=i + 1)).isoformat(),
                        name,
                        name.split()[0].lower() + "@example.com",
                        company,
                        SERVICES_LIST[svc],
                        loc,
                        BUDGETS[budget],
                        brief,
                        stage,
                    ),
                )


def owner(func):
    @wraps(func)
    def authorized(*args, **kwargs):
        if not session.get("owner"):
            abort(401, "Sign in to the studio desk.")
        return func(*args, **kwargs)

    return authorized


def payload():
    value = request.get_json(silent=True)
    if not isinstance(value, dict):
        abort(400, "A form object is required.")
    return value


def field(data, name, maximum, minimum=0):
    value = data.get(name, "")
    if not isinstance(value, str) or any(ord(c) < 32 and c not in "\r\n\t" for c in value):
        abort(422, f"Check the {name} field.")
    value = value.strip()
    if not minimum <= len(value) <= maximum:
        abort(422, f"Enter {minimum} to {maximum} characters for {name}.")
    return value


def featured():
    return database().execute("SELECT value FROM settings WHERE key='featured'").fetchone()[0]


def all_leads():
    return [
        dict(row)
        for row in database().execute(
            """SELECT ref,created,sample,name,email,company,service,location,budget,
                  details,stage,notes,version FROM leads ORDER BY created DESC, rowid DESC"""
        )
    ]


def create_app(test_config=None):
    app = make_app("fieldspan", ROOT, 1)
    app.config.update(
        DATABASE=ROOT / "instance" / "studio.sqlite3",
        OWNER_KEY=os.environ.get("FIELDSPAN_KEY") or secrets.token_hex(5),
        DEMO_DATA=True,
        PERMANENT_SESSION_LIFETIME=timedelta(hours=2),
    )
    app.config.update(test_config or {})
    Path(app.config["DATABASE"]).parent.mkdir(exist_ok=True, parents=True)
    attempts = deque()
    gate = threading.Lock()

    @app.teardown_appcontext
    def close_db(_error):
        if (db := g.pop("db", None)) is not None:
            db.close()

    with app.app_context():
        init_db(app.config["DEMO_DATA"])

    @app.get("/")
    def home():
        first = featured()
        return render_template(
            "home.html",
            projects=sorted(PROJECTS, key=lambda p: p["id"] != first),
            services=SERVICES,
            budgets=BUDGETS,
        )

    @app.get("/work/<slug>")
    def work(slug):
        for i, project in enumerate(PROJECTS):
            if project["id"] == slug:
                return render_template(
                    "case.html",
                    project=project,
                    next=PROJECTS[(i + 1) % len(PROJECTS)],
                    services=SERVICES,
                    budgets=BUDGETS,
                )
        abort(404, "No such project.")

    @app.post("/api/inquiries")
    def create():
        data = payload()
        record = {
            k: field(data, k, hi, lo)
            for k, lo, hi in [
                ("name", 2, 90),
                ("email", 5, 190),
                ("company", 0, 120),
                ("service", 1, 80),
                ("location", 0, 120),
                ("budget", 1, 60),
                ("details", 15, 2500),
                ("request_id", 16, 64),
            ]
        }
        if not re.fullmatch(r"[^@\s<>]+@[^@\s<>]+\.[^@\s<>.]{2,}", record["email"]):
            abort(422, "Enter a valid email address.")
        if record["service"] not in SERVICES_LIST or record["budget"] not in BUDGETS:
            abort(422, "Choose a service and a budget range.")
        if not re.fullmatch(r"[0-9A-Za-z-]+", record["request_id"]):
            abort(422, "Refresh the page before submitting.")
        record.update(ref="FS-" + secrets.token_hex(4).upper(), created=now().isoformat())
        db = database()
        with db:
            db.execute(
                """INSERT INTO leads
                (ref,created,name,email,company,service,location,budget,details,request_id)
                VALUES (:ref,:created,:name,:email,:company,:service,:location,:budget,:details,:request_id)
                ON CONFLICT(request_id) DO NOTHING""",
                record,
            )
            ref = db.execute(
                "SELECT ref FROM leads WHERE request_id=?", (record["request_id"],)
            ).fetchone()[0]
        return jsonify(reference=ref), 201

    @app.get("/admin")
    def admin():
        return render_template(
            "admin.html", stages=STAGES, projects=PROJECTS, signed=session.get("owner")
        )

    @app.post("/api/login")
    def login():
        key = field(payload(), "key", 200)
        with gate:
            t = time.monotonic()
            while attempts and attempts[0] < t - 60:
                attempts.popleft()
            if len(attempts) >= 8:
                abort(429, "Try again after one minute.")
            if not secrets.compare_digest(key.encode(), app.config["OWNER_KEY"].encode()):
                attempts.append(t)
                abort(401, "Check the access code in the server window.")
            attempts.clear()
        session.clear()
        session.permanent = True
        session["owner"] = True
        return jsonify(ok=True)

    @app.post("/api/logout")
    def logout():
        session.clear()
        return jsonify(ok=True)

    @app.get("/api/desk")
    @owner
    def desk():
        return jsonify(leads=all_leads(), featured=featured())

    @app.put("/api/featured")
    @owner
    def feature():
        slug = field(payload(), "id", 50)
        if slug not in {p["id"] for p in PROJECTS}:
            abort(422, "Choose a project.")
        db = database()
        with db:
            db.execute("UPDATE settings SET value=? WHERE key='featured'", (slug,))
        return jsonify(featured=slug)

    @app.patch("/api/leads/<ref>")
    @owner
    def update(ref):
        data = payload()
        stage, notes = field(data, "stage", 32), field(data, "notes", 4000)
        if (
            stage not in STAGES
            or type(data.get("version")) is not int
            or not 0 < data["version"] < 2**31
        ):
            abort(422, "Check the stage and revision.")
        db = database()
        with db:
            if not db.execute(
                """UPDATE leads SET stage=?, notes=?, version=version+1
                   WHERE ref=? AND version=?""",
                (stage, notes, ref, data["version"]),
            ).rowcount:
                abort(409, "This inquiry changed in another tab. Refresh before saving.")
        return jsonify(ok=True)

    @app.get("/api/inquiries.xlsx")
    @owner
    def export():
        rows = all_leads()
        out = BytesIO()
        with xlsxwriter.Workbook(
            out, {"in_memory": True, "strings_to_formulas": False, "strings_to_urls": False}
        ) as book:
            sheet = book.add_worksheet("Inquiries")
            title = book.add_format(
                {"bold": True, "bg_color": "#172320", "font_color": "#FFBC70", "valign": "vcenter"}
            )
            cell = book.add_format({"valign": "top", "text_wrap": True})
            cols = [
                "ref",
                "created",
                "sample",
                "stage",
                "name",
                "email",
                "company",
                "service",
                "location",
                "budget",
                "details",
                "notes",
            ]
            sheet.write_row(
                0,
                0,
                [
                    "Reference",
                    "Created (UTC)",
                    "Source",
                    "Stage",
                    "Contact",
                    "Email",
                    "Practice",
                    "Scope",
                    "Location",
                    "Budget (USD)",
                    "Brief",
                    "Private notes",
                ],
                title,
            )
            for j, w in enumerate([19, 29, 14, 16, 22, 35, 26, 26, 23, 24, 60, 54]):
                sheet.set_column(j, j, w)
            sheet.set_row(0, 26)
            for i, row in enumerate(rows, 1):
                row["sample"] = "Demo" if row["sample"] else "Local form"
                sheet.set_row(i, 75)
                sheet.write_row(i, 0, [row[k] for k in cols], cell)
            sheet.autofilter(0, 0, len(rows), len(cols) - 1)
            sheet.freeze_panes(1, 1)
        out.seek(0)
        return send_file(out, as_attachment=True, download_name="fieldspan-inquiries.xlsx")

    return app


if __name__ == "__main__":
    app = create_app()

    def welcome(url):
        print(
            f"  Studio desk:  {url}admin\n  Access code:  {app.config['OWNER_KEY']}\n", flush=True
        )

    serve_app(app, 5841, welcome)
