
from flask import Flask, render_template, request, redirect, url_for, jsonify
from flask_pymongo import PyMongo
from bson.objectid import ObjectId
from dotenv import load_dotenv
import certifi
import os

# --------------------------------------------------
# 1. Load environment variables
# --------------------------------------------------
load_dotenv()

# --------------------------------------------------
# 2. Initialize Flask application
# --------------------------------------------------
app = Flask(__name__)

app.config["MONGO_URI"] = os.getenv("MONGO_URI")
app.secret_key = os.getenv("SECRET_KEY")

# Database name (default: studentDB)
MONGO_DBNAME = os.getenv("MONGO_DBNAME", "studentDB")

# Validate required environment variables
if not app.config["MONGO_URI"]:
    raise RuntimeError("MONGO_URI environment variable is missing")

if not app.secret_key:
    raise RuntimeError("SECRET_KEY environment variable is missing")

# --------------------------------------------------
# 3. Initialize MongoDB connection
# --------------------------------------------------
mongo = PyMongo(app, tlsCAFile=certifi.where())

# Explicitly select the database
db = mongo.cx[MONGO_DBNAME]

# --------------------------------------------------
# 4. Home page - Display all students
# --------------------------------------------------
@app.route("/")
def index():
    students = db.students.find()
    return render_template("index.html", students=students)


# --------------------------------------------------
# 5. Application health check
# --------------------------------------------------
@app.route("/health")
def health():
    try:
        mongo.cx.admin.command("ping")

        # Verify database access
        db.command("ping")

        return jsonify(
            status="ok",
            message="Flask application and MongoDB connection are healthy"
        ), 200

    except Exception:
        app.logger.exception("Health check failed")

        return jsonify(
            status="unhealthy",
            message="MongoDB connection or database access failed"
        ), 503


# --------------------------------------------------
# 6. Add a new student
# --------------------------------------------------
@app.route("/add", methods=["GET", "POST"])
def add_student():

    if request.method == "POST":

        name = request.form["name"]
        email = request.form["email"]
        course = request.form["course"]

        db.students.insert_one({
            "name": name,
            "email": email,
            "course": course
        })

        return redirect(url_for("index"))

    return render_template("add_student.html")


# --------------------------------------------------
# 7. Update student details
# --------------------------------------------------
@app.route("/update/<student_id>", methods=["GET", "POST"])
def update_student(student_id):

    try:
        student_object_id = ObjectId(student_id)
    except Exception:
        return "Invalid student ID", 400

    student = db.students.find_one({
        "_id": student_object_id
    })

    if student is None:
        return "Student not found", 404

    if request.method == "POST":

        new_name = request.form["name"]
        new_email = request.form["email"]
        new_course = request.form["course"]

        db.students.update_one(
            {"_id": student_object_id},
            {
                "$set": {
                    "name": new_name,
                    "email": new_email,
                    "course": new_course
                }
            }
        )

        return redirect(url_for("index"))

    return render_template("update_student.html", student=student)


# --------------------------------------------------
# 8. Delete a student
# --------------------------------------------------
@app.route("/delete/<student_id>")
def delete_student(student_id):

    try:
        student_object_id = ObjectId(student_id)
    except Exception:
        return "Invalid student ID", 400

    db.students.delete_one({
        "_id": student_object_id
    })

    return redirect(url_for("index"))


# --------------------------------------------------
# 9. Run Flask application
# --------------------------------------------------
if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False
    )
