from flask import Flask, jsonify, render_template, request
import os
import re
from datetime import datetime
import math
from unittest import result
import pymysql
from werkzeug.utils import secure_filename

app = Flask(__name__, template_folder="static/template")
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024  # 5 MB upload limit

UPLOAD_FOLDER = os.path.join(app.root_path, "static", "uploads", "profiles")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "127.0.0.1"),
    "port": int(os.getenv("DB_PORT", "3306")),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", "your_password"),
    "database": os.getenv("DB_NAME", "studentportal"),
    "cursorclass": pymysql.cursors.DictCursor,
    "autocommit": False,
}


EMAIL_REGEX = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")
ALLOWED_IMAGE_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}
ALLOWED_STATUSES = {"undecided", "admitted", "deferred", "rejected"}
ALLOWED_GENDERS = {"male", "female", "other"}

#establish a database connection
def get_db_connection():
    return pymysql.connect(**DB_CONFIG)

CREATE_STUDENT_RECORDS_SQL = """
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
"""

#get student records from the database
def get_student_records(page: int = 1, per_page: int = 10):
    # Guard against invalid page or page-size values
    page = max(1, int(page))
    per_page = max(1, min(100, int(per_page)))
    offset = (page - 1) * per_page

    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) AS total FROM studentRecords")
            total_records = cursor.fetchone()["total"]

            sql = """
                SELECT
                    *
                FROM studentRecords
                ORDER BY id DESC
                LIMIT %s OFFSET %s
            """
            cursor.execute(sql, (per_page, offset))
            records = cursor.fetchall()
    finally:
        conn.close()

    total_pages = math.ceil(total_records / per_page) if total_records > 0 else 1

    return {
        "records": records,
        "pagination": {
            "page": page,
            "per_page": per_page,
            "total_records": total_records,
            "total_pages": total_pages,
            "has_prev": page > 1,
            "has_next": page < total_pages,
        },
    }

#check if the uploaded file is an allowed image type
def allowed_image(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_IMAGE_EXTENSIONS

#Validate form data
def validate_form(req):
    profile_image = req.files.get("profile_image")
    if not profile_image or not profile_image.filename:
        return False, "Please choose an image file before submitting.", None

    if not allowed_image(profile_image.filename):
        return False, "Please upload a valid image file (PNG, JPG, JPEG, or WEBP).", None

    data = {
        "first_name": req.form.get("first_name", "").strip(),
        "middle_name": req.form.get("middle_name", "").strip(),
        "last_name": req.form.get("last_name", "").strip(),
        "email": req.form.get("email", "").strip(),
        "dob": req.form.get("dob", "").strip(),
        "gender": req.form.get("gender", "").strip(),
        "phone_number": (req.form.get("phone_number") or req.form.get("phone") or "").strip(),
        "address": req.form.get("address", "").strip(),
        "state_of_origin": (req.form.get("state_of_origin") or req.form.get("state") or "").strip(),
        "local_government": (req.form.get("local_government") or req.form.get("lga") or "").strip(),
        "next_of_kin": req.form.get("next_of_kin", "").strip(),
        "jamb_score_raw": req.form.get("jamb_score", "").strip(),
        "city": req.form.get("city", "").strip(),
        "zip_code": req.form.get("zip_code", "").strip(),
        "country": req.form.get("country", "").strip(),
    }

    # Only include city, zip_code, and country here if those inputs are actually required in your HTML
    required_keys = [
        "first_name",
        "middle_name",
        "last_name",
        "email",
        "dob",
        "gender",
        "phone_number",
        "address",
        "state_of_origin",
        "local_government",
        "next_of_kin",
        "jamb_score_raw",
    ]
    if any(not data[key] for key in required_keys):
        return False, "Please fill in all required fields before submitting.", None

    if len(data["phone_number"]) < 10:
        return False, "Please enter a valid phone number.", None

    if not EMAIL_REGEX.match(data["email"]):
        return False, "Please enter a valid email address.", None

    try:
        datetime.strptime(data["dob"], "%Y-%m-%d")
    except ValueError:
        return False, "Please enter a valid date of birth.", None

    try:
        jamb_score = float(data["jamb_score_raw"])
    except ValueError:
        return False, "Please enter a valid number for Jamb Score.", None

    if jamb_score < 0 or jamb_score > 400:
        return False, "Jamb Score must be between 0 and 400.", None

    data["jamb_score"] = jamb_score
    data["profile_image"] = profile_image
    return True, "", data

#save student record to database
def save_student_record(data: dict):
    image_file = data["profile_image"]
    safe_name = secure_filename(image_file.filename)
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S%f")
    stored_filename = f"{timestamp}_{safe_name}"
    image_file.save(os.path.join(UPLOAD_FOLDER, stored_filename))
    

    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(CREATE_STUDENT_RECORDS_SQL)
            sql = """
                INSERT INTO studentRecords (
                    first_name, middle_name, last_name, email, dob, gender,
                    phone_number, address, state_of_origin, local_government,
                    next_of_kin, jamb_score, profile_image
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            cursor.execute(
                sql,
                (
                    data["first_name"],
                    data["middle_name"],
                    data["last_name"],
                    data["email"],
                    data["dob"],
                    data["gender"],
                    data["phone_number"],
                    data["address"],
                    data["state_of_origin"],
                    data["local_government"],
                    data["next_of_kin"],
                    data["jamb_score"],
                    stored_filename,
                ),
            )
        conn.commit()
    finally:
        conn.close()


def init_db():
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(CREATE_STUDENT_RECORDS_SQL)
        conn.commit()
    finally:
        conn.close()
#landing page route
@app.route("/")
def landingPage():
    return render_template("index.html")

#registration page route
@app.route("/register", methods=["GET", "POST"])
def registrationPage():
    if request.method == "POST":
        is_valid, error_message, data = validate_form(request)
        if not is_valid:
            return render_template(
                "student/registration/registrationForm.html",
                error_message=error_message,
            )
        save_student_record(data)
        #return render_template( "student/registration/registrationForm.html",success_message="Registration saved successfully.")

    return render_template("student/registration/registrationForm.html")

@app.route("/api/submit-student", methods=["POST"])
def api_submit_student():
    is_valid, error_message, data = validate_form(request)
    if not is_valid:
        return jsonify({"success": False, "message": error_message}), 400
    save_student_record(data)
    return jsonify({"success": True, "message": "Registration saved."}), 200

#dashboard page route
@app.route("/dashboard")
def dashboardPage():
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 10, type=int)
    result = get_student_records(page=page, per_page=per_page)
    print("Dashboard records:", result["records"])  # Debugging line
    return render_template("student/dashboard/home.html", records=result["records"], pagination=result["pagination"])


@app.get("/api/filter-students")
def filter_students():
    name = (request.args.get("name") or "").strip()
    status = (request.args.get("status") or "").strip().lower()
    gender = (request.args.get("gender") or "").strip().lower()
    jamb_raw = (request.args.get("jamb_score") or "").strip()

    sql = "SELECT * FROM studentRecords WHERE 1=1"
    params = []

    if name:
        escaped = name.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
        like_name = f"%{escaped}%"
        sql += " AND (first_name LIKE %s OR middle_name LIKE %s OR last_name LIKE %s)"
        params.extend([like_name, like_name, like_name])

    if status in ALLOWED_STATUSES:
        sql += " AND LOWER(admission_status) = %s"
        params.append(status)

    if gender in ALLOWED_GENDERS:
        sql += " AND LOWER(gender) = %s"
        params.append(gender)

    if jamb_raw:
        try:
            jamb_score = int(jamb_raw)
        except ValueError:
            return jsonify({"error": "jamb_score must be a valid number"}), 400
        sql += " AND jamb_score >= %s"
        params.append(jamb_score)

    sql += " ORDER BY id DESC LIMIT 100"
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(sql, params)
            rows = list(cursor.fetchall() or [])
    finally:
        conn.close()
    
    return jsonify({"success": True, "results": rows}), 200
#fetch student by id
def get_student_by_id(student_id: int):
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                SELECT * FROM studentRecords
                WHERE id = %s
                """,
                (student_id,),
            )
            return cursor.fetchone()
    finally:
        conn.close()

#student profile page route
@app.route("/student/<int:student_id>")
def studentProfilePage(student_id: int):
    student = get_student_by_id(student_id)
    print(f"Fetched student for ID {student_id}: {student}")  # Debugging line
    if not student:
        return render_template("student/dashboard/profile.html", student=None, error_message="Student not found."), 404

    full_name = " ".join(
        part for part in [student["first_name"], student["middle_name"], student["last_name"]] if part
    )
    student["full_name"] = full_name
    student["jamb_score_display"] = (
        int(student["jamb_score"]) if float(student["jamb_score"]).is_integer() else student["jamb_score"]
    )
    return render_template("student/dashboard/profile.html", student=student, error_message=None)

#API endpoint to update student status
@app.route("/api/students/<int:student_id>/status", methods=["POST"])
def api_update_student_status(student_id: int):
    payload = request.get_json(silent=True) or {}
    new_status = (payload.get("status") or "").strip().lower()

    if new_status not in ALLOWED_STATUSES:
        return jsonify({"success": False, "message": "Invalid status value."}), 400

    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                "UPDATE studentRecords SET admission_status = %s WHERE id = %s",
                (new_status.upper(), student_id),
            )
            if cursor.rowcount == 0:
                return jsonify({"success": False, "message": "Student not found."}), 404
        conn.commit()
    finally:
        conn.close()

    return jsonify({"success": True, "id": student_id, "status": new_status}), 200

if __name__ == "__main__":
    app.run(debug=True)