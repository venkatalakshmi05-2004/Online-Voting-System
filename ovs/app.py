
from flask import (
    Flask, render_template, request, redirect,
    url_for, session, flash, jsonify
)
import sqlite3
from functools import wraps
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
from pathlib import Path

app = Flask(__name__)

app.secret_key = "change-this-secret-key-before-use"

DATABASE = "voting.db"
ECI_PORTAL = "https://voters.eci.gov.in/"


def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            mobile TEXT,
            voter_id TEXT NOT NULL UNIQUE,
            dob TEXT,
            gender TEXT,
            state TEXT,
            district TEXT,
            address TEXT,
            password_hash TEXT NOT NULL,
            profile_image TEXT,
            has_voted INTEGER DEFAULT 0,
            created_at TEXT NOT NULL
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS candidates (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            party TEXT NOT NULL,
            symbol TEXT,
            image TEXT,
            description TEXT,
            votes INTEGER DEFAULT 0
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS votes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            voter_id INTEGER NOT NULL,
            candidate_id INTEGER NOT NULL,
            election_id INTEGER NOT NULL,
            created_at TEXT NOT NULL,
            UNIQUE(voter_id, election_id),
            FOREIGN KEY(voter_id) REFERENCES users(id),
            FOREIGN KEY(candidate_id) REFERENCES candidates(id)
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS elections (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            start_date TEXT,
            end_date TEXT,
            status TEXT NOT NULL DEFAULT 'active'
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS admin (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL
        )
    """)

    election_count = conn.execute(
        "SELECT COUNT(*) AS c FROM elections"
    ).fetchone()["c"]

    if election_count == 0:
        conn.execute("""
            INSERT INTO elections
            (title, description, start_date, end_date, status)
            VALUES (?, ?, ?, ?, ?)
        """, (
            "Demo General Election 2026",
            "Academic demonstration election for the Online Voting System project.",
            "2026-01-01",
            "2026-12-31",
            "active"
        ))

    candidate_count = conn.execute(
        "SELECT COUNT(*) AS c FROM candidates"
    ).fetchone()["c"]

    if candidate_count == 0:
        conn.executemany("""
            INSERT INTO candidates
            (name, party, symbol, image, description)
            VALUES (?, ?, ?, ?, ?)
        """, [
            (
                "Candidate A",
                "Development Party",
                "🌱",
                "candidate-a.svg",
                "Sample candidate profile for academic demonstration."
            ),
            (
                "Candidate B",
                "People's Party",
                "⭐",
                "candidate-b.svg",
                "Sample candidate profile for academic demonstration."
            ),
            (
                "Candidate C",
                "National Party",
                "🕊️",
                "candidate-c.svg",
                "Sample candidate profile for academic demonstration."
            )
        ])

    admin_count = conn.execute(
        "SELECT COUNT(*) AS c FROM admin"
    ).fetchone()["c"]

    if admin_count == 0:
        conn.execute("""
            INSERT INTO admin
            (username, password_hash)
            VALUES (?, ?)
        """, (
            "admin",
            generate_password_hash("admin123")
        ))

    user_count = conn.execute(
        "SELECT COUNT(*) AS c FROM users"
    ).fetchone()["c"]

    if user_count == 0:

        demo_password = generate_password_hash("Demo@123")

        conn.executemany("""
            INSERT INTO users
            (
                name,
                email,
                mobile,
                voter_id,
                dob,
                gender,
                state,
                district,
                address,
                password_hash,
                profile_image,
                has_voted,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, [
            (
                "Ananya Rao",
                "ananya@example.com",
                "9000000001",
                "DEMO1001",
                "1998-05-10",
                "Female",
                "Andhra Pradesh",
                "Visakhapatnam",
                "Demo Address 1",
                demo_password,
                "voter-female.svg",
                0,
                datetime.now().isoformat(timespec="seconds")
            ),
            (
                "Arjun Kumar",
                "arjun@example.com",
                "9000000002",
                "DEMO1002",
                "1996-02-20",
                "Male",
                "Telangana",
                "Hyderabad",
                "Demo Address 2",
                demo_password,
                "voter-male.svg",
                0,
                datetime.now().isoformat(timespec="seconds")
            )
        ])

    conn.commit()
    conn.close()


def get_active_election():
    conn = get_db()

    election = conn.execute(
        "SELECT * FROM elections ORDER BY id DESC LIMIT 1"
    ).fetchone()

    conn.close()

    return election


def admin_required(fn):

    @wraps(fn)
    def wrapper(*args, **kwargs):

        if "admin_id" not in session:
            flash("Please login as administrator.")
            return redirect(url_for("admin_login"))

        return fn(*args, **kwargs)

    return wrapper


@app.context_processor
def inject_common():

    return {
        "eci_portal": ECI_PORTAL,
        "current_year": datetime.now().year
    }


@app.route("/")
def home():

    conn = get_db()

    election = conn.execute(
        "SELECT * FROM elections ORDER BY id DESC LIMIT 1"
    ).fetchone()

    candidate_count = conn.execute(
        "SELECT COUNT(*) AS c FROM candidates"
    ).fetchone()["c"]

    demo_voter_count = conn.execute(
        "SELECT COUNT(*) AS c FROM users"
    ).fetchone()["c"]

    total_votes = conn.execute(
        "SELECT COALESCE(SUM(votes),0) AS c FROM candidates"
    ).fetchone()["c"]

    conn.close()

    return render_template(
        "index.html",
        election=election,
        candidate_count=candidate_count,
        demo_voter_count=demo_voter_count,
        total_votes=total_votes
    )


@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        mobile = request.form.get("mobile", "").strip()
        voter_id = request.form.get("voter_id", "").strip().upper()
        dob = request.form.get("dob", "").strip()
        gender = request.form.get("gender", "").strip()
        state = request.form.get("state", "").strip()
        district = request.form.get("district", "").strip()
        address = request.form.get("address", "").strip()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not all([
            name,
            email,
            voter_id,
            password,
            confirm_password
        ]):
            flash("Please fill all required fields.")
            return redirect(url_for("register"))

        if password != confirm_password:
            flash("Passwords do not match.")
            return redirect(url_for("register"))

        conn = get_db()

        try:

            conn.execute("""
                INSERT INTO users
                (
                    name,
                    email,
                    mobile,
                    voter_id,
                    dob,
                    gender,
                    state,
                    district,
                    address,
                    password_hash,
                    profile_image,
                    created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                name,
                email,
                mobile,
                voter_id,
                dob,
                gender,
                state,
                district,
                address,
                generate_password_hash(password),
                None,
                datetime.now().isoformat(timespec="seconds")
            ))

            conn.commit()

        except sqlite3.IntegrityError:

            conn.close()

            flash(
                "Email or Voter ID already exists."
            )

            return redirect(
                url_for("register")
            )

        conn.close()

        flash(
            "Registration successful. Please login."
        )

        return redirect(
            url_for("login")
        )

    return render_template(
        "register.html"
    )


@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        voter_id = request.form.get(
            "voter_id",
            ""
        ).strip().upper()

        password = request.form.get(
            "password",
            ""
        )

        conn = get_db()

        user = conn.execute("""
            SELECT *
            FROM users
            WHERE voter_id = ?
        """, (voter_id,)).fetchone()

        conn.close()

        if user and check_password_hash(
            user["password_hash"],
            password
        ):

            session.clear()

            session["user_id"] = user["id"]
            session["voter_id"] = user["voter_id"]
            session["user_name"] = user["name"]

            return redirect(
                url_for("vote")
            )

        flash(
            "Invalid Voter ID or password."
        )

    return render_template(
        "login.html"
    )


@app.route("/logout")
def logout():

    session.clear()

    flash(
        "You have been logged out."
    )

    return redirect(
        url_for("home")
    )


@app.route("/voter-search", methods=["GET", "POST"])
def voter_search():

    voter = None
    searched = False

    if request.method == "POST":

        searched = True

        voter_id = request.form.get(
            "voter_id",
            ""
        ).strip().upper()

        conn = get_db()

        voter = conn.execute("""
            SELECT
                id,
                name,
                email,
                mobile,
                voter_id,
                dob,
                gender,
                state,
                district,
                address,
                profile_image,
                has_voted
            FROM users
            WHERE voter_id = ?
        """, (voter_id,)).fetchone()

        conn.close()

        if not voter:
            flash(
                "No matching demo voter record found."
            )

    return render_template(
        "voter_search.html",
        voter=voter,
        searched=searched
    )


@app.route("/apply-voter-id")
def apply_voter_id():

    return render_template(
        "apply_voter_id.html"
    )


@app.route("/candidates")
def candidates():

    conn = get_db()

    rows = conn.execute("""
        SELECT *
        FROM candidates
        ORDER BY id
    """).fetchall()

    conn.close()

    return render_template(
        "candidates.html",
        candidates=rows
    )


@app.route("/vote", methods=["GET", "POST"])
def vote():

    if "user_id" not in session:

        flash(
            "Please login before voting."
        )

        return redirect(
            url_for("login")
        )

    election = get_active_election()

    if not election or election["status"] != "active":

        flash(
            "Voting is currently closed."
        )

        return redirect(
            url_for("result")
        )

    conn = get_db()

    user = conn.execute("""
        SELECT *
        FROM users
        WHERE id = ?
    """, (
        session["user_id"],
    )).fetchone()

    if not user:

        conn.close()

        session.clear()

        flash(
            "User account was not found."
        )

        return redirect(
            url_for("login")
        )

    if user["has_voted"]:

        conn.close()

        flash(
            "You have already voted in this demo election."
        )

        return redirect(
            url_for("result")
        )

    if request.method == "POST":

        candidate_id = request.form.get(
            "candidate"
        )

        candidate = conn.execute("""
            SELECT *
            FROM candidates
            WHERE id = ?
        """, (
            candidate_id,
        )).fetchone()

        if not candidate:

            conn.close()

            flash(
                "Invalid candidate selected."
            )

            return redirect(
                url_for("vote")
            )

        try:

            conn.execute("""
                INSERT INTO votes
                (
                    voter_id,
                    candidate_id,
                    election_id,
                    created_at
                )
                VALUES (?, ?, ?, ?)
            """, (
                user["id"],
                candidate["id"],
                election["id"],
                datetime.now().isoformat(
                    timespec="seconds"
                )
            ))

            conn.execute("""
                UPDATE candidates
                SET votes = votes + 1
                WHERE id = ?
            """, (
                candidate["id"],
            ))

            conn.execute("""
                UPDATE users
                SET has_voted = 1
                WHERE id = ?
            """, (
                user["id"],
            ))

            conn.commit()

        except sqlite3.IntegrityError:

            conn.rollback()

            conn.close()

            flash(
                "A vote already exists for this voter."
            )

            return redirect(
                url_for("result")
            )

        conn.close()

        flash(
            "Your demo vote was submitted successfully."
        )

        return redirect(
            url_for("result")
        )

    candidates_rows = conn.execute("""
        SELECT *
        FROM candidates
        ORDER BY id
    """).fetchall()

    conn.close()

    return render_template(
        "vote.html",
        candidates=candidates_rows,
        election=election,
        user=user
    )


@app.route("/result")
def result():

    conn = get_db()

    candidates_rows = conn.execute("""
        SELECT *
        FROM candidates
        ORDER BY votes DESC, id
    """).fetchall()

    total_votes = conn.execute("""
        SELECT COALESCE(
            SUM(votes),
            0
        ) AS total
        FROM candidates
    """).fetchone()["total"]

    registered_voters = conn.execute("""
        SELECT COUNT(*) AS c
        FROM users
    """).fetchone()["c"]

    conn.close()

    enriched = []

    for row in candidates_rows:

        percentage = (
            round(
                (row["votes"] / total_votes) * 100,
                1
            )
            if total_votes
            else 0
        )

        enriched.append({
            "row": row,
            "percentage": percentage
        })

    winner = (
        enriched[0]["row"]
        if enriched and total_votes
        else None
    )

    turnout = (
        round(
            (total_votes / registered_voters) * 100,
            1
        )
        if registered_voters
        else 0
    )

    return render_template(
        "result.html",
        candidates=enriched,
        total_votes=total_votes,
        registered_voters=registered_voters,
        turnout=turnout,
        winner=winner
    )


@app.route(
    "/admin/login",
    methods=["GET", "POST"]
)
def admin_login():

    if request.method == "POST":

        username = request.form.get(
            "username",
            ""
        ).strip()

        password = request.form.get(
            "password",
            ""
        )

        conn = get_db()

        admin = conn.execute("""
            SELECT *
            FROM admin
            WHERE username = ?
        """, (
            username,
        )).fetchone()

        conn.close()

        if admin and check_password_hash(
            admin["password_hash"],
            password
        ):

            session.clear()

            session["admin_id"] = admin["id"]
            session["admin_username"] = admin["username"]

            return redirect(
                url_for("admin_dashboard")
            )

        flash(
            "Invalid administrator username or password."
        )

    return render_template(
        "admin_login.html"
    )


@app.route("/admin/logout")
def admin_logout():

    session.clear()

    flash(
        "Administrator logged out."
    )

    return redirect(
        url_for("admin_login")
    )


@app.route("/admin")
@admin_required
def admin_dashboard():

    conn = get_db()

    registered_voters = conn.execute("""
        SELECT COUNT(*) AS c
        FROM users
    """).fetchone()["c"]

    total_votes = conn.execute("""
        SELECT COALESCE(
            SUM(votes),
            0
        ) AS c
        FROM candidates
    """).fetchone()["c"]

    candidate_count = conn.execute("""
        SELECT COUNT(*) AS c
        FROM candidates
    """).fetchone()["c"]

    voted_voters = conn.execute("""
        SELECT COUNT(*) AS c
        FROM users
        WHERE has_voted = 1
    """).fetchone()["c"]

    candidates_rows = conn.execute("""
        SELECT *
        FROM candidates
        ORDER BY votes DESC, id
    """).fetchall()

    voters_rows = conn.execute("""
        SELECT
            name,
            email,
            voter_id,
            state,
            district,
            has_voted
        FROM users
        ORDER BY id DESC
    """).fetchall()

    election = conn.execute("""
        SELECT *
        FROM elections
        ORDER BY id DESC
        LIMIT 1
    """).fetchone()

    conn.close()

    turnout = (
        round(
            (voted_voters / registered_voters) * 100,
            1
        )
        if registered_voters
        else 0
    )

    return render_template(
        "admin.html",
        registered_voters=registered_voters,
        total_votes=total_votes,
        candidate_count=candidate_count,
        voted_voters=voted_voters,
        candidates=candidates_rows,
        voters=voters_rows,
        election=election,
        turnout=turnout
    )


@app.route(
    "/admin/toggle-voting",
    methods=["POST"]
)
@admin_required
def toggle_voting():

    election = get_active_election()

    if not election:

        flash("No election found.")

        return redirect(
            url_for("admin_dashboard")
        )

    new_status = (
        "closed"
        if election["status"] == "active"
        else "active"
    )

    conn = get_db()

    conn.execute("""
        UPDATE elections
        SET status = ?
        WHERE id = ?
    """, (
        new_status,
        election["id"]
    ))

    conn.commit()

    conn.close()

    flash(
        f"Voting is now {new_status}."
    )

    return redirect(
        url_for("admin_dashboard")
    )


@app.route(
    "/admin/reset-voting",
    methods=["POST"]
)
@admin_required
def reset_voting():

    conn = get_db()

    conn.execute(
        "DELETE FROM votes"
    )

    conn.execute("""
        UPDATE candidates
        SET votes = 0
    """)

    conn.execute("""
        UPDATE users
        SET has_voted = 0
    """)

    conn.commit()

    conn.close()

    flash(
        "Demo voting data has been reset."
    )

    return redirect(
        url_for("admin_dashboard")
    )


@app.route(
    "/admin/add-candidate",
    methods=["POST"]
)
@admin_required
def add_candidate():

    name = request.form.get(
        "name",
        ""
    ).strip()

    party = request.form.get(
        "party",
        ""
    ).strip()

    symbol = request.form.get(
        "symbol",
        ""
    ).strip() or "🗳️"

    description = request.form.get(
        "description",
        ""
    ).strip()

    if not name or not party:

        flash(
            "Candidate name and party are required."
        )

        return redirect(
            url_for("admin_dashboard")
        )

    conn = get_db()

    conn.execute("""
        INSERT INTO candidates
        (
            name,
            party,
            symbol,
            image,
            description
        )
        VALUES (?, ?, ?, ?, ?)
    """, (
        name,
        party,
        symbol,
        "candidate-default.svg",
        description
    ))

    conn.commit()

    conn.close()

    flash(
        "Candidate added."
    )

    return redirect(
        url_for("admin_dashboard")
    )


@app.route("/api/stats")
def api_stats():

    conn = get_db()

    data = conn.execute("""
        SELECT
            name,
            party,
            votes
        FROM candidates
        ORDER BY votes DESC, id
    """).fetchall()

    conn.close()

    return jsonify({
        "candidates": [
            dict(row)
            for row in data
        ]
    })


@app.errorhandler(404)
def not_found(_):

    return render_template(
        "404.html"
    ), 404


if __name__ == "__main__":

    Path(DATABASE).touch(
        exist_ok=True
    )

    init_db()

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True
    )