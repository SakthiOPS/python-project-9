from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
import sqlite3
from pathlib import Path

app = Flask(__name__)
app.secret_key = "student-management-secret"
DB = Path(__file__).with_name("students.db")

def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            phone TEXT NOT NULL,
            course TEXT NOT NULL,
            age INTEGER NOT NULL,
            gender TEXT DEFAULT '',
            address TEXT DEFAULT '',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()

@app.route("/")
def index():
    q = request.args.get("q", "").strip()
    conn = get_db()
    if q:
        students = conn.execute("""
            SELECT * FROM students
            WHERE name LIKE ? OR email LIKE ? OR phone LIKE ?
               OR course LIKE ? OR address LIKE ?
            ORDER BY id DESC
        """, tuple([f"%{q}%"] * 5)).fetchall()
    else:
        students = conn.execute("SELECT * FROM students ORDER BY id DESC").fetchall()
    stats = {
        "total": conn.execute("SELECT COUNT(*) FROM students").fetchone()[0],
        "courses": conn.execute("SELECT COUNT(DISTINCT course) FROM students").fetchone()[0],
        "recent": conn.execute("""
            SELECT COUNT(*) FROM students
            WHERE created_at >= datetime('now', '-7 days')
        """).fetchone()[0]
    }
    conn.close()
    return render_template("index.html", students=students, stats=stats, q=q)

@app.route("/add", methods=["GET", "POST"])
def add_student():
    if request.method == "POST":
        data = {k: request.form.get(k, "").strip() for k in
                ["name", "email", "phone", "course", "gender", "address"]}
        age = request.form.get("age", "").strip()

        if not all([data["name"], data["email"], data["phone"], data["course"], age]):
            flash("Please fill all required fields.", "error")
            return render_template("form.html", student=data | {"age": age}, mode="Add")

        try:
            age = int(age)
            if age < 1 or age > 100:
                raise ValueError
        except ValueError:
            flash("Age must be a valid number between 1 and 100.", "error")
            return render_template("form.html", student=data | {"age": age}, mode="Add")

        try:
            conn = get_db()
            conn.execute("""
                INSERT INTO students (name,email,phone,course,age,gender,address)
                VALUES (?,?,?,?,?,?,?)
            """, (data["name"], data["email"], data["phone"], data["course"],
                  age, data["gender"], data["address"]))
            conn.commit()
            conn.close()
            flash("Student added successfully.", "success")
            return redirect(url_for("index"))
        except sqlite3.IntegrityError:
            flash("That email is already registered.", "error")

    return render_template("form.html", student={}, mode="Add")

@app.route("/edit/<int:student_id>", methods=["GET", "POST"])
def edit_student(student_id):
    conn = get_db()
    student = conn.execute("SELECT * FROM students WHERE id=?", (student_id,)).fetchone()

    if not student:
        conn.close()
        flash("Student not found.", "error")
        return redirect(url_for("index"))

    if request.method == "POST":
        data = {k: request.form.get(k, "").strip() for k in
                ["name", "email", "phone", "course", "gender", "address"]}
        age = request.form.get("age", "").strip()

        try:
            age_int = int(age)
            if age_int < 1 or age_int > 100:
                raise ValueError
            if not all([data["name"], data["email"], data["phone"], data["course"]]):
                raise ValueError
            conn.execute("""
                UPDATE students
                SET name=?, email=?, phone=?, course=?, age=?, gender=?, address=?
                WHERE id=?
            """, (data["name"], data["email"], data["phone"], data["course"],
                  age_int, data["gender"], data["address"], student_id))
            conn.commit()
            conn.close()
            flash("Student updated successfully.", "success")
            return redirect(url_for("index"))
        except ValueError:
            flash("Please enter valid required details.", "error")
        except sqlite3.IntegrityError:
            flash("That email is already registered.", "error")

        student = data | {"age": age, "id": student_id}
    conn.close()
    return render_template("form.html", student=student, mode="Edit")

@app.route("/delete/<int:student_id>", methods=["POST"])
def delete_student(student_id):
    conn = get_db()
    conn.execute("DELETE FROM students WHERE id=?", (student_id,))
    conn.commit()
    conn.close()
    flash("Student deleted.", "success")
    return redirect(url_for("index"))

@app.route("/api/students")
def api_students():
    conn = get_db()
    rows = conn.execute("SELECT * FROM students ORDER BY id DESC").fetchall()
    conn.close()
    return jsonify([dict(row) for row in rows])

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
