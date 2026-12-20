# Startocode Student Portal

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white) ![Flask](https://img.shields.io/badge/Flask-3.x-000000?logo=flask&logoColor=white) ![MySQL](https://img.shields.io/badge/MySQL-PyMySQL-4479A1?logo=mysql&logoColor=white) ![jQuery](https://img.shields.io/badge/jQuery-3.7-0769AD?logo=jquery&logoColor=white)

A full-stack **Student Portal Web Application** built as the Startocode Fullstack Python capstone project. It enables students and administrators to submit registrations with profile photo uploads, browse and filter paginated records, view full student profiles, and update admission statuses asynchronously.

---

## Table of Contents

* [Features](#features)
* [Tech Stack](#tech-stack)
* [Project Structure](#project-structure)
* [Prerequisites](#prerequisites)
* [Getting Started](#getting-started)
* [Environment Variables](#environment-variables)
* [Routes & API Reference](#routes--api-reference)
* [Database Schema](#database-schema)
* [Screenshots](#screenshots)
* [License](#license)

---

## Features

* **Landing Page (`/`)** — Clean introductory page with a consistent navigation bar, hero overview, call-to-action button leading to the registration form, and footer.
* **Student Registration (`/register`)** — Collects personal, contact, origin, next-of-kin, and academic details alongside a profile image upload (`PNG`, `JPG`, `JPEG`, `WEBP`, up to 5 MB).
  * Client- and server-side validation for required fields, email format, phone length, date of birth, and JAMB score (`0–400`).
  * Dynamic **State of Origin** and **Local Government** `<select>` dropdowns populated asynchronously via JavaScript (`states.js`).
  * Saves uploaded images securely under `static/uploads/profiles/` while storing the generated filename in MySQL, with automatic cleanup if the database insert fails.
  * Supports both standard `POST` (Post/Redirect/Get to `/dashboard`) and AJAX submission via `/api/submit-student`.
* **Students Dashboard (`/dashboard`)** — Paginated table of registered students fetched from MySQL with live filtering by name, admission status, gender, and minimum JAMB score via `/api/filter-students`.
* **Student Profile & Status Management (`/student/<id>`)** — Displays a student's complete record and portrait, plus an asynchronous dropdown to update `admission_status` (`undecided`, `admitted`, `deferred`, `rejected`) via `/api/students/<id>/status`.

---

## Tech Stack

| Layer | Technology |
| :--- | :--- |
| **Backend** | Python, Flask, PyMySQL, Werkzeug, python-dotenv |
| **Database** | MySQL (`studentportal.studentRecords`) |
| **Frontend** | HTML5 (Jinja2 templates), CSS3, JavaScript / jQuery |

---

## Project Structure

```text
startocode-student-portal/
├── .env.example
├── .gitignore
├── README.md
├── requirements.txt
├── schema.sql
├── app.py
├── docs/
│   └── screenshots/
│       ├── landing.png
│       ├── register.png
│       ├── dashboard.png
│       └── profile.png
└── static/
    ├── css/
    │   ├── home.css
    │   ├── profile.css
    │   ├── registrationForm.css
    │   └── stylesheet.css
    ├── scripts/
    │   ├── home.js
    │   ├── intro.js
    │   ├── jquery.js
    │   ├── layout.js
    │   ├── profile.js
    │   ├── registrationForm.js
    │   └── states.js
    ├── template/
    │   ├── base.html
    │   ├── footer.html
    │   ├── header.html
    │   ├── index.html
    │   └── student/
    │       ├── dashboard/
    │       │   └── home.html
    │       ├── profile.html
    │       └── registration/
    │           └── registrationForm.html
    └── uploads/
        └── profiles/
            ├── .gitkeep
            └── profile.png
```

---

## Prerequisites

* **Python** 3.10 or higher
* **MySQL** 8.0+ (or compatible MariaDB server)
* **Git**

---

## Getting Started

1. **Clone the repository**

   ```bash
   git clone https://github.com/grunitzky-gilbert/startocode-student-portal.git
   cd startocode-student-portal
   ```

2. **Create and activate a virtual environment**

   ```powershell
   python -m venv .venv
   
   # Windows (PowerShell)
   .venv\Scripts\Activate.ps1
   ```

   ```bash
   # macOS / Linux
   source .venv/bin/activate
   ```

3. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

4. **Initialize the database**

   ```bash
   mysql -u root -p < schema.sql
   ```

   *(The `studentRecords` table is also created automatically on startup via `init_db()`.)*

5. **Configure environment variables**

   ```powershell
   # Windows (PowerShell)
   Copy-Item .env.example .env
   ```

   ```bash
   # macOS / Linux
   cp .env.example .env
   ```

   Edit `.env` with your local MySQL credentials and a strong `SECRET_KEY`. **Never commit `.env` to Git.**

6. **Run the application**

   ```bash
   python app.py
   ```

   Open <http://127.0.0.1:5000/> in your browser.

---

## Environment Variables

| Variable | Default | Description |
| :--- | :--- | :--- |
| `SECRET_KEY` | `dev-only-change-in-production` | Flask secret key for sessions/CSRF |
| `FLASK_DEBUG` | `false` | Set to `true` for local debug mode |
| `LOG_LEVEL` | `INFO` | Python logging level (`DEBUG`, `INFO`, `WARNING`, `ERROR`) |
| `MAX_UPLOAD_MB` | `5` | Maximum allowed profile image size in MB |
| `DB_HOST` | `127.0.0.1` | MySQL server hostname |
| `DB_PORT` | `3306` | MySQL server port |
| `DB_USER` | `root` | MySQL username |
| `DB_PASSWORD` | *(empty)* | MySQL password |
| `DB_NAME` | `studentportal` | MySQL database name |

---

## Routes & API Reference

### Page Routes

| Method | Path | Handler | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/` | `landing_page` | Landing page |
| `GET`, `POST` | `/register` | `registration_page` | Student registration form (redirects to `/dashboard` on success) |
| `GET` | `/dashboard` | `dashboard_page` | Paginated student records table (`?page=1&per_page=10`) |
| `GET` | `/student/<int:student_id>` | `student_profile_page` | Full student details and admission status view |

### JSON API Endpoints

| Method | Path | Description |
| :--- | :--- | :--- |
| `POST` | `/api/submit-student` | Multipart form submission returning `{ "success": true, "id": ..., "redirect_url": "/dashboard" }` |
| `GET` | `/api/filter-students` | Filter students via query params: `name`, `status`, `gender`, `jamb_score` (minimum) |
| `POST` | `/api/students/<int:student_id>/status` | Update `admission_status` with JSON body `{ "status": "admitted" }` |

#### Example: Update Admission Status

```bash
curl -X POST http://127.0.0.1:5000/api/students/1/status \
  -H "Content-Type: application/json" \
  -d '{"status": "admitted"}'
```

Response (`200 OK`):

```json
{
  "success": true,
  "id": 1,
  "status": "admitted"
}
```

---

## Database Schema

```sql
CREATE TABLE IF NOT EXISTS studentRecords (
    id INT AUTO_INCREMENT PRIMARY KEY,
    first_name VARCHAR(100) NOT NULL,
    middle_name VARCHAR(100),
    last_name VARCHAR(100) NOT NULL,
    email VARCHAR(150) UNIQUE NOT NULL,
    dob DATE,
    gender VARCHAR(30),
    phone_number VARCHAR(30) UNIQUE,
    address VARCHAR(255) NOT NULL,
    state_of_origin VARCHAR(100),
    local_government VARCHAR(100),
    next_of_kin VARCHAR(150),
    jamb_score DECIMAL(5, 2) NOT NULL,
    profile_image VARCHAR(255) NOT NULL,
    admission_status VARCHAR(20) DEFAULT 'UNDECIDED',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

---

## Screenshots

> Capture your pages and save them under `docs/screenshots/` so the previews below render on GitHub.

| Landing Page | Registration Form |
| :---: | :---: |
| ![Landing Page](docs/screenshots/landing.png) | ![Registration Form](docs/screenshots/register.png) |

| Students Dashboard | Student Details |
| :---: | :---: |
| ![Dashboard](docs/screenshots/dashboard.png) | ![Student Details](docs/screenshots/profile.png) |

---

## License

All rights reserved © **GILBERT GRUNITZKY** 2023.
