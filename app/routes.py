import secrets
from datetime import datetime
from pathlib import Path
from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app, abort
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.utils import secure_filename
from . import db
from .models import User, MissingPerson, Sighting

bp = Blueprint("main", __name__)
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

def make_case_ref():
    return "TW-" + datetime.now().strftime("%y%m%d") + "-" + secrets.token_hex(3).upper()

@bp.route("/")
def index():
    cases = MissingPerson.query.filter_by(public_approved=True).order_by(MissingPerson.created_at.desc()).limit(12).all()
    total = MissingPerson.query.count()
    located = MissingPerson.query.filter_by(status="Located Safely").count()
    return render_template("index.html", cases=cases, total=total, located=located)

@bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if not name or not email or len(password) < 8:
            flash("Enter your name and email, and use a password of at least 8 characters.", "error")
        elif User.query.filter_by(email=email).first():
            flash("An account with that email already exists.", "error")
        else:
            user = User(name=name, email=email)
            user.set_password(password)
            db.session.add(user)
            db.session.commit()
            login_user(user)
            flash("Account created. You can now submit a report.", "success")
            return redirect(url_for("main.report"))
    return render_template("auth.html", mode="register")

@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = User.query.filter_by(email=email).first()
        if user and user.check_password(password):
            login_user(user)
            return redirect(url_for("main.admin") if user.role == "admin" else url_for("main.index"))
        flash("Email or password was not recognized.", "error")
    return render_template("auth.html", mode="login")

@bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("You have signed out.", "success")
    return redirect(url_for("main.index"))

@bp.route("/report", methods=["GET", "POST"])
@login_required
def report():
    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        description = request.form.get("description", "").strip()
        location = request.form.get("last_seen_location", "").strip()
        if not full_name or not description or not location:
            flash("Please complete the person's name, description, and last-seen location.", "error")
            return render_template("report.html")
        photo = request.files.get("photo")
        photo_filename = None
        if photo and photo.filename:
            if not allowed_file(photo.filename):
                flash("Photo must be PNG, JPG, JPEG, or WEBP.", "error")
                return render_template("report.html")
            safe_name = secure_filename(photo.filename)
            photo_filename = secrets.token_hex(8) + "_" + safe_name
            photo.save(Path(current_app.config["UPLOAD_FOLDER"]) / photo_filename)
        try:
            age = int(request.form.get("age") or 0) or None
        except ValueError:
            age = None
        date_value = request.form.get("last_seen_date")
        try:
            last_seen_date = datetime.strptime(date_value, "%Y-%m-%d").date() if date_value else None
        except ValueError:
            last_seen_date = None
        person = MissingPerson(
            case_ref=make_case_ref(), full_name=full_name, age=age,
            gender=request.form.get("gender", ""), description=description,
            last_seen_location=location, last_seen_date=last_seen_date,
            clothing=request.form.get("clothing", "").strip(),
            photo_filename=photo_filename, reporter_id=current_user.id
        )
        db.session.add(person)
        db.session.commit()
        flash(f"Report received. Your case reference is {person.case_ref}. It is pending review and is not yet a public alert.", "success")
        return redirect(url_for("main.case_detail", case_id=person.id))
    return render_template("report.html")

@bp.route("/cases")
def cases():
    q = request.args.get("q", "").strip()
    query = MissingPerson.query.filter_by(public_approved=True)
    if q:
        query = query.filter(
            db.or_(MissingPerson.full_name.ilike(f"%{q}%"),
                   MissingPerson.last_seen_location.ilike(f"%{q}%"),
                   MissingPerson.case_ref.ilike(f"%{q}%"))
        )
    return render_template("cases.html", cases=query.order_by(MissingPerson.created_at.desc()).all(), q=q)

@bp.route("/case/<int:case_id>")
def case_detail(case_id):
    person = db.session.get(MissingPerson, case_id)
    if not person:
        abort(404)
    if not person.public_approved and (not current_user.is_authenticated or (current_user.id != person.reporter_id and current_user.role != "admin")):
        abort(404)
    return render_template("case_detail.html", person=person)

@bp.route("/case/<int:case_id>/sighting", methods=["POST"])
@login_required
def sighting(case_id):
    person = db.session.get(MissingPerson, case_id)

    if not person:
        abort(404)

    if not person.public_approved:
        if current_user.id != person.reporter_id and current_user.role != "admin":
            abort(404)

    details = request.form.get("details", "").strip()
    location = request.form.get("location", "").strip()

    if not details or not location:
        flash("Please include the sighting details and location.", "error")
    else:
        tip = Sighting(
            case_id=case_id,
            reporter_name=request.form.get("reporter_name", "").strip(),
            contact=request.form.get("contact", "").strip(),
            location=location,
            observed_at=request.form.get("observed_at", "").strip(),
            details=details
        )

        db.session.add(tip)
        db.session.commit()

        flash("Thank you. Your sighting has been submitted for review.", "success")

    return redirect(url_for("main.case_detail", case_id=case_id))
@bp.route("/admin")
@login_required
def admin():
    if current_user.role != "admin":
        abort(403)
    cases = MissingPerson.query.order_by(MissingPerson.created_at.desc()).all()
    tips = Sighting.query.order_by(Sighting.created_at.desc()).all()
    return render_template("admin.html", cases=cases, tips=tips)

@bp.route("/admin/case/<int:case_id>", methods=["POST"])
@login_required
def update_case(case_id):
    if current_user.role != "admin":
        abort(403)
    person = db.session.get(MissingPerson, case_id)
    if not person:
        abort(404)
    status = request.form.get("status", "Pending Review")
    allowed = {"Pending Review", "Verified", "Active Search", "Located Safely", "Closed"}
    if status not in allowed:
        abort(400)
    person.status = status
    person.public_approved = request.form.get("public_approved") == "yes"
    db.session.commit()
    flash("Case updated.", "success")
    return redirect(url_for("main.admin"))

@bp.app_errorhandler(403)
def forbidden(error):
    return render_template("error.html", code=403, message="You do not have permission to access this page."), 403

@bp.app_errorhandler(404)
def not_found(error):
    return render_template("error.html", code=404, message="This page or case could not be found."), 404
