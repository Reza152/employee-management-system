from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3
import math
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = "employee_management_secret"
UPLOAD_FOLDER = "static/uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

def get_db():
    conn = sqlite3.connect("employee.db")
    conn.row_factory = sqlite3.Row
    return conn

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        conn = get_db()

        user = conn.execute(
            """
            SELECT *
            FROM users
            WHERE username=?
            AND password=?
            """,
            (username, password)
        ).fetchone()

        conn.close()

        if user:

            session["user"] = username

            return redirect(url_for("home"))

        return render_template(
            "login.html",
            error="Username atau Password salah!"
        )

    return render_template("login.html")
    conn = sqlite3.connect("employee.db")
    conn.row_factory = sqlite3.Row
    return conn

@app.route("/logout")
def logout():

    session.clear()

    return redirect(url_for("login"))



@app.route("/")
def home():
    if "user" not in session:
        return redirect(url_for("login"))

    conn = get_db()

    search = request.args.get("search", "")
    page = request.args.get("page", 1, type=int)

    per_page = 5
    offset = (page - 1) * per_page

    if search:
        employees = conn.execute(
            """
            SELECT *
            FROM employees
            WHERE name LIKE ?
            LIMIT ?
            OFFSET ?
            """,
            ("%" + search + "%", per_page, offset)
        ).fetchall()

        total_data = conn.execute(
            "SELECT COUNT(*) FROM employees WHERE name LIKE ?",
            ("%" + search + "%",)
        ).fetchone()[0]

    else:
        employees = conn.execute(
            """
            SELECT *
            FROM employees
            LIMIT ?
            OFFSET ?
            """,
            (per_page, offset)
        ).fetchall()

        total_data = conn.execute(
            "SELECT COUNT(*) FROM employees"
        ).fetchone()[0]

    department_count = conn.execute(
        "SELECT COUNT(DISTINCT dept) FROM employees"
    ).fetchone()[0]

    total_employee = total_data
    active_employee = total_data

    total_pages = math.ceil(total_data / per_page)
    if total_pages == 0:
        total_pages = 1

    conn.close()

    return render_template(
        "index.html",
        employees=employees,
        total_employee=total_employee,
        active_employee=active_employee,
        department_count=department_count,
        search=search,
        page=page,
        total_pages=total_pages
    )


@app.route("/add", methods=["POST"])
def add_employee():
    name = request.form["name"]
    dept = request.form["dept"]
    email= request.form["email"]
    phone= request.form["phone"]
    status= request.form["status"]
    join_date= request.form["join_date"]

    photo = request.files["photo"]

    filename = ""

    if photo and photo.filename != "":
        filename = secure_filename(photo.filename)

        photo.save(
            os.path.join(
                app.config["UPLOAD_FOLDER"],
                filename
            )
        )


    conn = get_db()

    conn.execute(
        "INSERT INTO employees (name, dept, email, phone, status, join_date, photo) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (name, dept, email, phone, status , join_date, filename)
    )
    conn.commit()
    conn.close()

    return redirect(url_for("home"))


@app.route("/delete/<int:id>")
def delete_employee(id):
    conn = get_db()

    conn.execute(
        "DELETE FROM employees WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect(url_for("home"))


@app.route("/edit/<int:id>")
def edit_employee(id):
    conn = get_db()

    employee = conn.execute(
        "SELECT * FROM employees WHERE id=?",
        (id,)
    ).fetchone()

    conn.close()

    return render_template(
        "edit.html",
        employee=employee
    )


@app.route("/update/<int:id>", methods=["POST"])
def update_employee(id):
    name = request.form["name"]
    dept = request.form["dept"]
    email = request.form["email"]
    phone = request.form["phone"]
    status = request.form["status"]
    join_date = request.form["join_date"]

    conn = get_db()

    conn.execute(
        "UPDATE employees SET name=?, dept=?, email=?, phone=?, status=?, join_date=? WHERE id=?",
        (name, dept, email, phone, status, join_date, id)
    )

    conn.commit()
    conn.close()

    return redirect(url_for("home"))


@app.route("/employee/<int:id>")
def employee_detail(id):

    conn = get_db()
    employee = conn.execute(
        "SELECT * FROM employees WHERE id=?",
        (id,)
    ).fetchone()

    conn.close()

    return render_template(
        "detail.html",
        employee=employee
    )

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0")
