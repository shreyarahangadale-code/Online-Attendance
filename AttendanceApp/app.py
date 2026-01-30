from flask import Flask, render_template, request, redirect, url_for
from flask_mysqldb import MySQL
from datetime import date

app = Flask(__name__)

# ---------------- MySQL Configuration ----------------
app.config['MYSQL_DB'] = 'attendance_db'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = 'root'
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_PORT'] = 3306

mysql = MySQL(app)

# ---------------- Home Page ----------------
@app.route("/")
def index():
    return render_template("index.html")

# ---------------- Add Student ----------------
@app.route("/add", methods=["GET", "POST"])
def add_student():
    if request.method == "POST":
        rollno = request.form["rollno"]
        name = request.form["name"]
        course = request.form["course"]

        cur = mysql.connection.cursor()
        cur.execute(
            "INSERT INTO students (rollno, name, course) VALUES (%s, %s, %s)",
            (rollno, name, course)
        )
        mysql.connection.commit()
        cur.close()

        return redirect(url_for("view_students"))

    return render_template("add_student.html")

# ---------------- View Students ----------------
@app.route("/view")
def view_students():
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM students")
    data = cur.fetchall()
    cur.close()

    return render_template("view_student.html", students=data)

# ---------------- Mark Attendance ----------------
@app.route("/attendance", methods=["GET", "POST"])
def mark_attendance():
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM students")
    students = cur.fetchall()

    if request.method == "POST":
        today = date.today()

        for s in students:
            status = request.form.get(str(s[0]))  # rollno as key
            cur.execute(
                "INSERT INTO attendance (rollno, date, status) VALUES (%s, %s, %s)",
                (s[0], today, status)
            )

        mysql.connection.commit()
        cur.close()

        return redirect(url_for("report"))

    cur.close()
    return render_template("mark_attendance.html", students=students)

# ---------------- Attendance Report ----------------
@app.route("/report")
def report():
    cur = mysql.connection.cursor()
    cur.execute("""
        SELECT s.rollno, s.name, a.date, a.status
        FROM students s
        JOIN attendance a ON s.rollno = a.rollno
        ORDER BY a.date DESC
    """)
    data = cur.fetchall()
    cur.close()

    return render_template("attendance_report.html", data=data)

# ---------------- Run App ----------------
if __name__ == "__main__":
    app.run(debug=True)