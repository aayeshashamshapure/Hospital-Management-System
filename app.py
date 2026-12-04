from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, date
from sqlalchemy import or_, func
import os

app = Flask(__name__)

# Set SECRET_KEY and DATABASE_URL in Vercel Project Settings.
# SQLite is used only for local development; Vercel's filesystem is ephemeral.
app.config["SECRET_KEY"] = os.environ.get(
    "SECRET_KEY", "local-development-only-change-before-deploy"
)
database_url = os.environ.get("DATABASE_URL", "").strip()
if database_url:
    # Some hosted PostgreSQL providers still display the legacy postgres:// scheme.
    if database_url.startswith("postgres://"):
        database_url = database_url.replace("postgres://", "postgresql://", 1)
    # Use psycopg 3, included in requirements.txt.
    if database_url.startswith("postgresql://"):
        database_url = database_url.replace(
            "postgresql://", "postgresql+psycopg://", 1
        )
    app.config["SQLALCHEMY_DATABASE_URI"] = database_url
else:
    os.makedirs(app.instance_path, exist_ok=True)
    app.config["SQLALCHEMY_DATABASE_URI"] = (
        "sqlite:///" + os.path.join(app.instance_path, "hospital.db")
    )

app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db = SQLAlchemy(app)

class Patient(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    age = db.Column(db.Integer, nullable=False)
    gender = db.Column(db.String(20), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    email = db.Column(db.String(120))
    address = db.Column(db.String(250))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Doctor(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    specialization = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    email = db.Column(db.String(120))

class Appointment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey("patient.id"), nullable=False)
    doctor_id = db.Column(db.Integer, db.ForeignKey("doctor.id"), nullable=False)
    appointment_date = db.Column(db.Date, nullable=False)
    appointment_time = db.Column(db.String(10), nullable=False)
    status = db.Column(db.String(30), default="Scheduled")
    reason = db.Column(db.String(250))
    patient = db.relationship("Patient", backref="appointments")
    doctor = db.relationship("Doctor", backref="appointments")

class Transaction(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    kind = db.Column(db.String(10), nullable=False) # Income / Expense
    category = db.Column(db.String(80), nullable=False)
    description = db.Column(db.String(250))
    amount = db.Column(db.Float, nullable=False)
    transaction_date = db.Column(db.Date, nullable=False, default=date.today)

@app.route("/")
def dashboard():
    patients = Patient.query.count()
    doctors = Doctor.query.count()
    appointments = Appointment.query.count()
    income = db.session.query(func.coalesce(func.sum(Transaction.amount), 0)).filter_by(kind="Income").scalar()
    expenses = db.session.query(func.coalesce(func.sum(Transaction.amount), 0)).filter_by(kind="Expense").scalar()
    recent = Transaction.query.order_by(Transaction.transaction_date.desc(), Transaction.id.desc()).limit(5).all()
    categories = db.session.query(Transaction.category, func.sum(Transaction.amount)).filter_by(kind="Expense").group_by(Transaction.category).all()
    income_categories = db.session.query(Transaction.category, func.sum(Transaction.amount)).filter_by(kind="Income").group_by(Transaction.category).all()
    return render_template("dashboard.html", patients=patients, doctors=doctors, appointments=appointments,
        income=income, expenses=expenses, balance=income-expenses, recent=recent,
        expense_labels=[x[0] for x in categories], expense_values=[float(x[1]) for x in categories],
        income_labels=[x[0] for x in income_categories], income_values=[float(x[1]) for x in income_categories])

@app.route("/patients", methods=["GET","POST"])
def patients():
    if request.method == "POST":
        name=request.form.get("name","").strip(); age=request.form.get("age","").strip()
        gender=request.form.get("gender",""); phone=request.form.get("phone","").strip()
        if not name or not age.isdigit() or not (0 < int(age) < 125) or not gender or not phone:
            flash("Enter a valid name, age (1–124), gender and phone number.", "danger")
        else:
            db.session.add(Patient(name=name, age=int(age), gender=gender, phone=phone,
                email=request.form.get("email","").strip(), address=request.form.get("address","").strip()))
            db.session.commit(); flash("Patient added successfully.", "success"); return redirect(url_for("patients"))
    q=request.args.get("q","").strip()
    query=Patient.query
    if q: query=query.filter(or_(Patient.name.ilike(f"%{q}%"), Patient.phone.ilike(f"%{q}%"), Patient.email.ilike(f"%{q}%")))
    return render_template("patients.html", items=query.order_by(Patient.id.desc()).all(), q=q)

@app.route("/patients/<int:id>/edit", methods=["GET","POST"])
def edit_patient(id):
    p=Patient.query.get_or_404(id)
    if request.method=="POST":
        age=request.form.get("age","")
        if not request.form.get("name","").strip() or not age.isdigit() or not (0<int(age)<125) or not request.form.get("phone","").strip():
            flash("Please enter valid patient details.", "danger")
        else:
            p.name=request.form["name"].strip(); p.age=int(age); p.gender=request.form["gender"]
            p.phone=request.form["phone"].strip(); p.email=request.form.get("email","").strip(); p.address=request.form.get("address","").strip()
            db.session.commit(); flash("Patient updated.", "success"); return redirect(url_for("patients"))
    return render_template("edit_patient.html", p=p)

@app.post("/patients/<int:id>/delete")
def delete_patient(id):
    p=Patient.query.get_or_404(id)
    if p.appointments: flash("Delete this patient's appointments before deleting the patient.", "warning")
    else: db.session.delete(p); db.session.commit(); flash("Patient deleted.", "success")
    return redirect(url_for("patients"))

@app.route("/doctors", methods=["GET","POST"])
def doctors():
    if request.method=="POST":
        name=request.form.get("name","").strip(); spec=request.form.get("specialization","").strip(); phone=request.form.get("phone","").strip()
        if not name or not spec or not phone: flash("Name, specialization and phone are required.", "danger")
        else:
            db.session.add(Doctor(name=name,specialization=spec,phone=phone,email=request.form.get("email","").strip()))
            db.session.commit(); flash("Doctor added.", "success"); return redirect(url_for("doctors"))
    q=request.args.get("q","").strip(); query=Doctor.query
    if q: query=query.filter(or_(Doctor.name.ilike(f"%{q}%"),Doctor.specialization.ilike(f"%{q}%"),Doctor.phone.ilike(f"%{q}%")))
    return render_template("doctors.html", items=query.order_by(Doctor.id.desc()).all(), q=q)

@app.post("/doctors/<int:id>/delete")
def delete_doctor(id):
    d=Doctor.query.get_or_404(id)
    if d.appointments: flash("Delete this doctor's appointments before deleting the doctor.", "warning")
    else: db.session.delete(d); db.session.commit(); flash("Doctor deleted.", "success")
    return redirect(url_for("doctors"))

@app.route("/appointments", methods=["GET","POST"])
def appointments():
    if request.method=="POST":
        try:
            pid=int(request.form["patient_id"]); did=int(request.form["doctor_id"])
            apdate=datetime.strptime(request.form["appointment_date"],"%Y-%m-%d").date()
            tm=request.form["appointment_time"]
            if not Patient.query.get(pid) or not Doctor.query.get(did) or not tm: raise ValueError()
            db.session.add(Appointment(patient_id=pid,doctor_id=did,appointment_date=apdate,appointment_time=tm,
                status=request.form.get("status","Scheduled"),reason=request.form.get("reason","").strip()))
            db.session.commit(); flash("Appointment scheduled.", "success"); return redirect(url_for("appointments"))
        except (ValueError, KeyError): flash("Please complete all appointment fields correctly.", "danger")
    q=request.args.get("q","").strip()
    query=Appointment.query.join(Patient).join(Doctor)
    if q: query=query.filter(or_(Patient.name.ilike(f"%{q}%"),Doctor.name.ilike(f"%{q}%"),Appointment.status.ilike(f"%{q}%")))
    return render_template("appointments.html", items=query.order_by(Appointment.appointment_date.desc()).all(),
        patients=Patient.query.order_by(Patient.name).all(), doctors=Doctor.query.order_by(Doctor.name).all(),
        today=date.today().isoformat(), q=q)

@app.post("/appointments/<int:id>/status")
def appointment_status(id):
    a=Appointment.query.get_or_404(id); a.status=request.form.get("status","Scheduled"); db.session.commit()
    flash("Appointment status updated.", "success"); return redirect(url_for("appointments"))

@app.post("/appointments/<int:id>/delete")
def delete_appointment(id):
    a=Appointment.query.get_or_404(id); db.session.delete(a); db.session.commit(); flash("Appointment deleted.", "success")
    return redirect(url_for("appointments"))

@app.route("/finance", methods=["GET","POST"])
def finance():
    if request.method=="POST":
        kind=request.form.get("kind"); category=request.form.get("category","").strip()
        description=request.form.get("description","").strip()
        try: amount=float(request.form.get("amount","0")); txdate=datetime.strptime(request.form.get("transaction_date",""),"%Y-%m-%d").date()
        except ValueError: amount=0; txdate=None
        if kind not in ("Income","Expense") or not category or amount<=0 or txdate is None:
            flash("Enter a valid type, category, amount greater than zero and date.", "danger")
        else:
            db.session.add(Transaction(kind=kind,category=category,description=description,amount=amount,transaction_date=txdate))
            db.session.commit(); flash("Transaction saved.", "success"); return redirect(url_for("finance"))
    kind=request.args.get("kind",""); q=request.args.get("q","").strip(); query=Transaction.query
    if kind in ("Income","Expense"): query=query.filter_by(kind=kind)
    if q: query=query.filter(or_(Transaction.category.ilike(f"%{q}%"),Transaction.description.ilike(f"%{q}%")))
    return render_template("finance.html", items=query.order_by(Transaction.transaction_date.desc(),Transaction.id.desc()).all(),
        today=date.today().isoformat(), kind=kind, q=q)

@app.post("/finance/<int:id>/delete")
def delete_transaction(id):
    t=Transaction.query.get_or_404(id); db.session.delete(t); db.session.commit(); flash("Transaction deleted.", "success")
    return redirect(url_for("finance"))

@app.cli.command("init-db")
def init_db():
    db.create_all()
    print("Database tables created.")

with app.app_context():
    db.create_all()

if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")
