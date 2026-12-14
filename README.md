# Tsvaga Wako AI — Starter Prototype

A local Flask starter for a missing-person reporting, public alert, and case coordination platform.

## Included in this starter
- Flask application with SQLite database
- User registration and login
- Public missing-person case gallery and case details
- Missing-person report submission with photo upload
- Case reference generation and initial `Pending Review` status
- Basic administrator dashboard and case status update
- Sighting/tip submission
- Starter UI and responsive styling

## Important limitations
This is a development prototype, not a live emergency service. It uses fictional/sample records only. Reports are not verified by police or other institutions. Do not publish real people's sensitive data or use this prototype for operational investigations.
Before real deployment, implement stronger security, moderation/verification workflows, privacy and retention policies, secure hosting, institutional agreements, audit review, and an urgent-report procedure. AI image matching and hospital/shelter integration are intentionally not enabled in this starter.

## Windows 11 setup
1. Install Python 3.11 and confirm the Python launcher works:
   `py -3.11 --version`
2. Open PowerShell and go to this project folder:
   `cd path\to\TSVAGA_WAKO_AI`
3. Create a virtual environment:
   `py -3.11 -m venv .venv`
4. Activate it:
   `.venv\Scripts\Activate.ps1`
   If PowerShell blocks activation, run:
   `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`
   then activate again.
5. Install dependencies:
   `py -m pip install -r requirements.txt`
6. Run:
   `py run.py`
7. Open:
   `http://127.0.0.1:5000`

## First admin account
Register a user normally. To promote the account to admin for local development, open the SQLite database with a SQLite browser or run this one-time command from the project folder:

```powershell
py -c "from app import create_app; from app.models import db, User; a=create_app(); a.app_context().push(); u=User.query.filter_by(email='YOUR_EMAIL').first(); u.role='admin'; db.session.commit(); print('Admin role set')"
```

Replace `YOUR_EMAIL` with the email used during registration. Do not expose this development method in a deployed system.

## Project layout
- `app/__init__.py` — application factory, configuration, database setup
- `app/models.py` — user, missing-person, and sighting models
- `app/routes.py` — authentication, public pages, report and admin routes
- `app/templates/` — HTML templates
- `app/static/` — CSS and uploaded case photos
- `instance/` — local SQLite database (created automatically)

## Next milestones
1. Add report verification, public/private field separation, and case audit trail.
2. Add role-specific institutional portals and secure lead handling.
3. Add map-based sightings and controlled notifications.
4. Add AI-assisted text/image similarity with human review and consent/legal safeguards.
