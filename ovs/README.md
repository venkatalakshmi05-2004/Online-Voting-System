# Online Voting System (Demo / Academic Project)

A full-stack demonstration Online Voting System built with **Flask**, **SQLite**,
and vanilla **HTML/CSS/JavaScript**. This project is for **academic / learning
purposes only** and is **not affiliated with the Election Commission of India**
or any government voting authority.

## ✨ Features

- Voter registration with server-side validation and password hashing
- Voter login using Flask sessions
- Voter ID / EPIC number search with a demo voter profile card
- "Apply for Voter ID" page linking to the official ECI portal (`voters.eci.gov.in`)
- Candidate directory with photos, party, and election symbol
- Controlled demo voting workflow with a confirmation dialog and
  duplicate-vote prevention
- Live, transparent results dashboard with progress bars and a winner card
- Full admin dashboard: manage candidates, view voters, control the
  election (open/close/reset), and export results as CSV
- Responsive, colorful UI (desktop, tablet, mobile)

## 🗂️ Project Structure

```
ONLINE-VOTING-SYSTEM/
├── app.py                  # Flask application, routes, DB logic
├── generate_avatars.py     # One-off script that generated demo avatar images
├── requirements.txt
├── voting.db                # Created automatically on first run
├── templates/               # Jinja2 templates
└── static/
    ├── style.css
    ├── script.js
    └── images/
        ├── voters/
        ├── candidates/
        ├── backgrounds/
        └── icons/
```

## 🚀 Running the project (GitHub Codespaces or locally)

```bash
pip install -r requirements.txt
python app.py
```

Then open the forwarded port (default `5000`) in your browser.
The SQLite database (`voting.db`) and sample data are created automatically
the first time the app runs.

## 🔑 Demo credentials

| Role  | Identifier            | Password    |
|-------|------------------------|-------------|
| Voter | `ABC1234567` (or email `aarav.sharma@example.com`) | `Voter@123` |
| Admin | `admin`                | `Admin@123` |

Four more demo voters (`ABC1234568`–`ABC1234571`) share the same password pattern.

## ⚠️ Important disclaimers

- All voter and candidate records are **fictional sample data** generated for
  this demo.
- Profile images are **synthetic initials-based avatars**, not photographs of
  real people.
- This system does **not** submit data to, or retrieve data from, any real
  government service. The "Apply for Voter ID" page only links out to the
  official ECI Voters' Services Portal (`https://voters.eci.gov.in/`).
- Do not use this project to collect or store real personal or voter data.

## 🔒 Security notes

- Passwords are hashed with Werkzeug's `generate_password_hash`.
- Admin and voter routes are protected with Flask session checks.
- All SQL queries use parameterized statements.
- File uploads are limited to 3 MB and restricted to image extensions
  (`png`, `jpg`, `jpeg`, `gif`, `webp`).
