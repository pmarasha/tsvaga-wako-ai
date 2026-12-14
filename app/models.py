from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from . import db

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(180), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(30), nullable=False, default="family")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class MissingPerson(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    case_ref = db.Column(db.String(24), unique=True, nullable=False, index=True)
    full_name = db.Column(db.String(160), nullable=False)
    age = db.Column(db.Integer, nullable=True)
    gender = db.Column(db.String(40), nullable=True)
    description = db.Column(db.Text, nullable=False)
    last_seen_location = db.Column(db.String(200), nullable=False)
    last_seen_date = db.Column(db.Date, nullable=True)
    clothing = db.Column(db.String(250), nullable=True)
    photo_filename = db.Column(db.String(255), nullable=True)
    reporter_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    status = db.Column(db.String(40), nullable=False, default="Pending Review")
    public_approved = db.Column(db.Boolean, nullable=False, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    reporter = db.relationship("User", backref="reports")

class Sighting(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    case_id = db.Column(db.Integer, db.ForeignKey("missing_person.id"), nullable=False)
    reporter_name = db.Column(db.String(120), nullable=True)
    contact = db.Column(db.String(120), nullable=True)
    location = db.Column(db.String(200), nullable=False)
    observed_at = db.Column(db.String(100), nullable=True)
    details = db.Column(db.Text, nullable=False)
    reviewed = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    case = db.relationship("MissingPerson", backref="sightings")
