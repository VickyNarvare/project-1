import sqlite3
from flask import Flask, render_template, request, redirect, url_for, flash, g

app = Flask(__name__)
app.config["SECRET_KEY"] = "student_mgmt_secret_2026"
DATABASE = "students.db"


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(error):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    db = get_db()
    db.execute("""
        CREATE TABLE IF NOT EXISTS student (
            id     INTEGER PRIMARY KEY AUTOINCREMENT,
            name   TEXT    NOT NULL,
            age    INTEGER NOT NULL,
            course TEXT    NOT NULL
        )
    """)
    db.commit()


def seed_sample_data():
    db = get_db()
    if db.execute("SELECT COUNT(*) FROM student").fetchone()[0] == 0:
        db.executemany(
            "INSERT INTO student (name, age, course) VALUES (?, ?, ?)",
            [
                ("Alice Johnson", 20, "Computer Science"),
                ("Bob Martinez",  22, "Mathematics"),
                ("Clara Lee",     21, "Physics"),
                ("David Kim",     23, "Engineering"),
            ]
        )
        db.commit()


def validate_student(name, age, course):
    errors = []
    if not name:
        errors.append("Full name is required.")
    if not age or not age.isdigit():
        errors.append("Age must be a valid number.")
    elif not (1 <= int(age) <= 120):
        errors.append("Age must be between 1 and 120.")
    if not course:
        errors.append("Course is required.")
    return errors


@app.route("/")
def index():
    db     = get_db()
    total  = db.execute("SELECT COUNT(*) FROM student").fetchone()[0]
    recent = db.execute("SELECT * FROM student ORDER BY id DESC LIMIT 5").fetchall()
    return render_template("index.html", page="dashboard", total=total, recent=recent)


@app.route("/students")
def view_students():
    db    = get_db()
    query = request.args.get("q", "").strip()
    if query:
        like     = f"%{query}%"
        students = db.execute(
            "SELECT * FROM student WHERE name LIKE ? OR course LIKE ? ORDER BY name",
            (like, like)
        ).fetchall()
    else:
        students = db.execute("SELECT * FROM student ORDER BY name").fetchall()
    return render_template("index.html", page="students", students=students, query=query)


@app.route("/add", methods=["GET", "POST"])
def add_student():
    if request.method == "POST":
        name   = request.form.get("name",   "").strip()
        age    = request.form.get("age",    "").strip()
        course = request.form.get("course", "").strip()
        errors = validate_student(name, age, course)

        if errors:
            for err in errors:
                flash(err, "danger")
            return render_template("index.html", page="add", form=request.form)

        db = get_db()
        db.execute(
            "INSERT INTO student (name, age, course) VALUES (?, ?, ?)",
            (name, int(age), course)
        )
        db.commit()
        flash(f"✅ Student '{name}' enrolled successfully!", "success")
        return redirect(url_for("view_students"))

    return render_template("index.html", page="add", form={})


@app.route("/edit/<int:student_id>", methods=["GET", "POST"])
def edit_student(student_id):
    db      = get_db()
    student = db.execute("SELECT * FROM student WHERE id = ?", (student_id,)).fetchone()

    if student is None:
        flash("Student not found.", "danger")
        return redirect(url_for("view_students"))

    if request.method == "POST":
        name   = request.form.get("name",   "").strip()
        age    = request.form.get("age",    "").strip()
        course = request.form.get("course", "").strip()
        errors = validate_student(name, age, course)

        if errors:
            for err in errors:
                flash(err, "danger")
            return render_template("index.html", page="edit", student=student)

        db.execute(
            "UPDATE student SET name = ?, age = ?, course = ? WHERE id = ?",
            (name, int(age), course, student_id)
        )
        db.commit()
        flash(f"✏️ Student '{name}' updated successfully!", "success")
        return redirect(url_for("view_students"))

    return render_template("index.html", page="edit", student=student)


@app.route("/delete/<int:student_id>", methods=["POST"])
def delete_student(student_id):
    db      = get_db()
    student = db.execute("SELECT * FROM student WHERE id = ?", (student_id,)).fetchone()

    if student is None:
        flash("Student not found.", "danger")
        return redirect(url_for("view_students"))

    db.execute("DELETE FROM student WHERE id = ?", (student_id,))
    db.commit()
    flash(f"🗑️ Student '{student['name']}' has been removed.", "warning")
    return redirect(url_for("view_students"))


if __name__ == "__main__":
    with app.app_context():
        init_db()
        seed_sample_data()
    app.run(debug=True)
