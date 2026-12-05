from flask import Flask, render_template, request, redirect, session, url_for, send_file
from flask_pymongo import PyMongo
from werkzeug.utils import secure_filename
import os
from io import BytesIO
from bson.objectid import ObjectId

# PDF imports
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle

# ---------- CONFIG ----------
MONGO_URI = "mongodb://localhost:27017/student_portal"
UPLOAD_FOLDER = os.path.join("static", "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# ---------- APP ----------
app = Flask(__name__)
app.secret_key = "super_secret_chandana"
app.config["MONGO_URI"] = MONGO_URI
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

mongo = PyMongo(app)
db = mongo.db

# ---------- LOGIN ----------
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        session["user"] = request.form.get("name")
        return redirect(url_for("dashboard"))
    return render_template("login.html")

# ---------- DASHBOARD ----------
@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect(url_for("login"))
    return render_template("dashboard.html", user=session["user"])

# ---------- MARKS ----------
@app.route("/marks", methods=["GET", "POST"])
def marks():
    if "user" not in session:
        return redirect(url_for("login"))

    name = request.args.get("name", "")

    if request.method == "POST":
        marks = {
            "name": request.form.get("name"),
            "maths": int(request.form.get("maths") or 0),
            "science": int(request.form.get("science") or 0),
            "english": int(request.form.get("english") or 0)
        }
        db.marks.insert_one(marks)
        return render_template("marks_saved.html", saved=marks)

    return render_template("marks.html", student_name=name)

# ---------- TIMETABLE ----------
@app.route("/timetable", methods=["GET", "POST"])
def timetable():
    if request.method == "POST":
        db.timetable.insert_one({
            "day": request.form.get("day"),
            "subject": request.form.get("subject")
        })
        return redirect(url_for("dashboard"))
    return render_template("timetable.html")

# ---------- TOPPER ----------
@app.route("/topper")
def topper():
    marks = list(db.marks.find())
    if marks:
        topper_student = max(
            marks,
            key=lambda x: x.get("maths", 0) + x.get("science", 0) + x.get("english", 0)
        )
        return render_template("topper.html", topper=topper_student)
    return render_template("topper.html", topper=None)

# ---------- PHOTO UPLOAD ----------
@app.route("/upload_photo", methods=["GET", "POST"])
def upload_photo():
    if request.method == "POST":
        name = request.form.get("student_name")
        file = request.files.get("photo")

        if file:
            filename = secure_filename(file.filename)
            filepath = os.path.join(UPLOAD_FOLDER, filename)
            file.save(filepath)
            db.photos.insert_one({"name": name, "filename": filename})

        return redirect(url_for("dashboard"))

    return render_template("upload_photo.html")

# ---------- PROFILE ----------
@app.route("/profile/<name>")
def profile(name):
    student = db.students.find_one({"name": name})
    photo = db.photos.find_one({"name": name})
    return render_template(
        "profile.html",
        student=student,
        photo_filename=photo["filename"] if photo else None
    )

# ---------- ADMIN PANEL ----------
@app.route("/admin")
def admin():
    return render_template(
        "admin_panel.html",
        students=list(db.students.find()),
        marks=list(db.marks.find())
    )

# ---------- EDIT STUDENT ----------
@app.route("/student/edit/<id>", methods=["GET", "POST"])
def student_edit(id):
    student = db.students.find_one({"_id": ObjectId(id)})

    if request.method == "POST":
        update = {
            "name": request.form.get("name"),
            "dob": request.form.get("dob"),
            "age": request.form.get("age"),
            "class": request.form.get("class"),
            "reg_id": request.form.get("reg_id"),
            "hobbies": request.form.get("hobbies"),
            "sports": request.form.get("sports")
        }
        db.students.update_one({"_id": ObjectId(id)}, {"$set": update})
        return redirect(url_for("admin"))

    return render_template("edit_student.html", student=student)

# ---------- DELETE STUDENT ----------
@app.route("/student/delete/<id>", methods=["POST"])
def student_delete(id):
    student = db.students.find_one({"_id": ObjectId(id)})
    if student:
        db.marks.delete_many({"name": student["name"]})
        db.students.delete_one({"_id": ObjectId(id)})
    return redirect(url_for("admin"))

# ---------- EDIT MARK ----------
@app.route("/mark/edit/<id>", methods=["GET", "POST"])
def mark_edit(id):
    mark = db.marks.find_one({"_id": ObjectId(id)})

    if request.method == "POST":
        update = {
            "name": request.form.get("name"),
            "maths": int(request.form.get("maths") or 0),
            "science": int(request.form.get("science") or 0),
            "english": int(request.form.get("english") or 0)
        }
        db.marks.update_one({"_id": ObjectId(id)}, {"$set": update})
        return redirect(url_for("admin"))

    return render_template("edit_mark.html", mark=mark)

# ---------- DELETE MARK ----------
@app.route("/mark/delete/<id>", methods=["POST"])
def mark_delete(id):
    db.marks.delete_one({"_id": ObjectId(id)})
    return redirect(url_for("admin"))

# ---------- SETTINGS ----------
@app.route("/settings")
def settings():
    return render_template("settings.html")

# ---------- PAYMENT ----------
@app.route("/payment")
def payment():
    return render_template("payment.html")

# ---------- LOGOUT ----------
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

# ---------- PDF ----------
@app.route("/marks_pdf/<name>")
def marks_pdf(name):
    student = db.students.find_one({"name": name})
    marks = db.marks.find_one({"name": name})

    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()
    content = [Paragraph("Marks Card", styles["Title"]), Spacer(1, 20)]

    if student:
        table = Table([
            ["Name", student.get("name", "")],
            ["Reg ID", student.get("reg_id", "")],
            ["Class", student.get("class", "")],
            ["Age", student.get("age", "")]
        ])
        table.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 1, colors.grey)]))
        content.append(table)
        content.append(Spacer(1, 20))

    if marks:
        mtable = Table([
            ["Subject", "Marks"],
            ["Maths", marks.get("maths", 0)],
            ["Science", marks.get("science", 0)],
            ["English", marks.get("english", 0)]
        ])
        mtable.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 1, colors.grey)]))
        content.append(mtable)

    doc.build(content)
    buffer.seek(0)

    return send_file(buffer, download_name=f"{name}_marks.pdf", as_attachment=True)

# ---------- REGISTER (improved version) ----------
@app.route("/register", methods=["GET", "POST"])
def register():
    if "user" not in session:
        return redirect(url_for("login"))

    msg = None

    if request.method == "POST":
        # collect fields
        name = request.form.get("name", "").strip()
        dob = request.form.get("dob", "").strip()
        age = request.form.get("age", "").strip()
        klass = request.form.get("class", "").strip()   # 'class' is a keyword so we use 'klass' variable
        reg_id = request.form.get("reg_id", "").strip()
        hobbies = request.form.get("hobbies", "").strip()
        sports = request.form.get("sports", "").strip()

        # optional photo handling
        photo_file = request.files.get("photo")
        photo_filename = None
        if photo_file and photo_file.filename:
            filename = secure_filename(photo_file.filename)
            save_path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
            photo_file.save(save_path)
            photo_filename = filename

        # simple validation (basic)
        if not name or not reg_id:
            msg = "Please provide at minimum Name and Registration ID."
        else:
            student = {
                "name": name,
                "dob": dob,
                "age": int(age) if age.isdigit() else age,
                "class": klass,
                "reg_id": reg_id,
                "hobbies": hobbies,
                "sports": sports,
                "photo": photo_filename  # may be None
            }
            db.students.insert_one(student)
            msg = f"Saved student: {name}"

    # show students table on GET and after POST
    students = list(db.students.find().sort([("_id", -1)]))  # newest first
    return render_template("register.html", students=students, msg=msg)

# ---------- RUN ----------
if __name__ == "__main__":
    app.run(debug=True)

# ---------- PAYMENT / SIMULATION ROUTES ----------
from flask import jsonify
import uuid
from datetime import datetime

@app.route("/payment", methods=["GET"])
def payment():
    # shows the UI
    return render_template("payment.html")

@app.route("/pay_process", methods=["POST"])
def pay_process():
    """
    Create a payment record (simulated). Returns payment_id to client.
    Client will poll /payment_status/<payment_id> to wait for completion.
    """
    payer_name = request.form.get("payer_name", "").strip() or "Anonymous"
    amount = float(request.form.get("amount") or 0)
    method = request.form.get("method") or "qr"

    payment_id = str(uuid.uuid4())
    payment_doc = {
        "_id": payment_id,
        "payer_name": payer_name,
        "amount": amount,
        "method": method,
        "status": "pending",    # pending / success / failed
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }
    db.payments.insert_one(payment_doc)
    # return payment id so client can poll
    return jsonify({"ok": True, "payment_id": payment_id}), 201

@app.route("/payment_status/<payment_id>")
def payment_status(payment_id):
    p = db.payments.find_one({"_id": payment_id})
    if not p:
        return jsonify({"ok": False, "error": "Not found"}), 404
    return jsonify({
        "ok": True,
        "payment_id": payment_id,
        "status": p.get("status"),
        "amount": p.get("amount"),
        "payer_name": p.get("payer_name")
    })

@app.route("/simulate_payment/<payment_id>", methods=["POST"])
def simulate_payment(payment_id):
    """
    Developer-only test route. Marks the payment as 'success'.
    Use this instead of a real gateway for testing the frontend flow.
    """
    result = request.form.get("result", "success")  # 'success' or 'failed'
    if result not in ("success", "failed"):
        result = "success"
    updated = db.payments.update_one({"_id": payment_id}, {"$set": {"status": result, "updated_at": datetime.utcnow()}})
    if updated.matched_count == 0:
        return jsonify({"ok": False, "error": "Not found"}), 404
    return jsonify({"ok": True, "payment_id": payment_id, "new_status": result})

@app.route("/payment_webhook", methods=["POST"])
def payment_webhook():
    """
    Example webhook endpoint for real gateways.
    A real gateway would POST here; we update the payment status accordingly.
    """
    data = request.get_json(force=True, silent=True) or {}
    pid = data.get("payment_id")
    status = data.get("status")
    if not pid or status not in ("pending", "success", "failed"):
        return jsonify({"ok": False, "error": "invalid"}), 400
    db.payments.update_one({"_id": pid}, {"$set": {"status": status, "updated_at": datetime.utcnow()}})
    return jsonify({"ok": True})


# ---------- TIMETABLE + PDF upload + versioning ----------
from bson.objectid import ObjectId
from flask import jsonify, send_from_directory
from werkzeug.utils import secure_filename
from datetime import datetime

# ensure subfolder for timetable pdfs exists
TIMETABLE_UPLOAD_DIR = os.path.join(app.config.get("UPLOAD_FOLDER", "static/uploads"), "timetables")
os.makedirs(TIMETABLE_UPLOAD_DIR, exist_ok=True)

@app.route("/timetable", methods=["GET"])
def timetable():
    """
    Renders the timetable manager UI.
    The template will load timetable entries via /timetable/api (JSON).
    We pass a robust list of classes: from students, existing timetables, and a fallback.
    """
    # gather from students
    classes_from_students = [s.get("class") for s in db.students.find({}, {"class":1}) if s.get("class")]
    classes_from_tt = [t.get("klass") for t in db.timetables.find({}, {"klass":1}) if t.get("klass")]
    classes = sorted(list({c for c in (classes_from_students + classes_from_tt) if c}))
    if not classes:
        # fallback
        classes = ["Class 1", "Class 2", "Class 3"]
    return render_template("timetable.html", classes=classes)

@app.route("/timetable/api", methods=["GET"])
def timetable_api():
    docs = list(db.timetables.find().sort([("day", 1), ("slot", 1)]))
    for d in docs:
        d["_id"] = str(d["_id"])
    return jsonify({"ok": True, "data": docs})

@app.route("/timetable/add", methods=["POST"])
def timetable_add():
    klass = request.form.get("klass", "").strip()
    # allow teacher to send new class via 'klass_custom' when 'Other' used
    klass_custom = request.form.get("klass_custom", "").strip()
    if klass == "Other" and klass_custom:
        klass = klass_custom

    day = request.form.get("day", "").strip()
    slot = request.form.get("slot", "").strip()
    subject = request.form.get("subject", "").strip()
    teacher = request.form.get("teacher", "").strip()
    published = request.form.get("published") == "1"

    if not (klass and day and slot and subject):
        return jsonify({"ok": False, "error": "Missing required fields"}), 400

    doc = {
        "klass": klass,
        "day": day,
        "slot": slot,
        "subject": subject,
        "teacher": teacher,
        "published": published,
        "created_at": datetime.utcnow()
    }
    res = db.timetables.insert_one(doc)
    doc["_id"] = str(res.inserted_id)
    return jsonify({"ok": True, "entry": doc})

@app.route("/timetable/edit/<entry_id>", methods=["POST"])
def timetable_edit(entry_id):
    try:
        oid = ObjectId(entry_id)
    except:
        return jsonify({"ok": False, "error": "Invalid id"}), 400

    klass = request.form.get("klass", "").strip()
    klass_custom = request.form.get("klass_custom", "").strip()
    if klass == "Other" and klass_custom:
        klass = klass_custom

    day = request.form.get("day", "").strip()
    slot = request.form.get("slot", "").strip()
    subject = request.form.get("subject", "").strip()
    teacher = request.form.get("teacher", "").strip()
    published = request.form.get("published") == "1"

    update = {"klass": klass, "day": day, "slot": slot, "subject": subject, "teacher": teacher, "published": published, "updated_at": datetime.utcnow()}
    db.timetables.update_one({"_id": oid}, {"$set": update})
    return jsonify({"ok": True})

@app.route("/timetable/delete/<entry_id>", methods=["POST"])
def timetable_delete(entry_id):
    try:
        oid = ObjectId(entry_id)
    except:
        return jsonify({"ok": False, "error": "Invalid id"}), 400
    db.timetables.delete_one({"_id": oid})
    return jsonify({"ok": True})

@app.route("/timetable/publish/<klass>", methods=["POST"])
def timetable_publish(klass):
    db.timetables.update_many({"klass": klass}, {"$set": {"published": True, "published_at": datetime.utcnow()}})
    return jsonify({"ok": True, "klass": klass})

# ---------- TIMETABLE PDF UPLOAD & VERSIONS ----------
ALLOWED_PDF = {"pdf"}

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_PDF

@app.route("/timetable/upload_pdf", methods=["POST"])
def timetable_upload_pdf():
    """
    Accepts a file upload (PDF) and stores it with a timestamped filename,
    records a version document in db.timetable_versions.
    Fields expected: klass (or klass_custom), description (optional), file
    """
    klass = request.form.get("klass", "").strip()
    klass_custom = request.form.get("klass_custom", "").strip()
    if klass == "Other" and klass_custom:
        klass = klass_custom

    description = request.form.get("description", "").strip()
    f = request.files.get("file")
    if not klass:
        return jsonify({"ok": False, "error": "Choose class"}), 400
    if not f or not f.filename:
        return jsonify({"ok": False, "error": "No file"}), 400
    if not allowed_file(f.filename):
        return jsonify({"ok": False, "error": "Only PDF allowed"}), 400

    filename_raw = secure_filename(f.filename)
    timestamp = datetime.utcnow().strftime("%Y%m%d%H%M%S")
    filename = f"{klass.replace(' ','_')}_{timestamp}_{filename_raw}"
    save_path = os.path.join(TIMETABLE_UPLOAD_DIR, filename)
    f.save(save_path)

    version_doc = {
        "klass": klass,
        "filename": filename,
        "description": description,
        "uploaded_by": session.get("user"),
        "uploaded_at": datetime.utcnow()
    }
    db.timetable_versions.insert_one(version_doc)
    return jsonify({"ok": True, "version": version_doc})

@app.route("/timetable/versions/<klass>", methods=["GET"])
def timetable_versions(klass):
    docs = list(db.timetable_versions.find({"klass": klass}).sort([("uploaded_at", -1)]))
    for d in docs:
        d["_id"] = str(d["_id"])
        # convert datetime to ISO string for client-friendly display
        d["uploaded_at_str"] = d.get("uploaded_at").isoformat() if d.get("uploaded_at") else ""
    return jsonify({"ok": True, "data": docs})

@app.route("/timetable/download_version/<filename>")
def timetable_download_version(filename):
    # send file from TIMETABLE_UPLOAD_DIR
    try:
        return send_from_directory(TIMETABLE_UPLOAD_DIR, filename, as_attachment=True)
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 404




