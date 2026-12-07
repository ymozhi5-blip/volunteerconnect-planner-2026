# VolunteerConnect — Live Shift Planner

A Django starter application based on the supplied SRS 10 brief. It includes a responsive volunteer portal, light/dark appearance setting, role-aware navigation, event and shift management, volunteer signups, overlap/capacity checks, announcements, attendance, audit history, and a polling endpoint for live availability.

## 1. Requirements
- Python 3.10+
- pip

## 2. Run locally (Windows PowerShell)
```powershell
# Open this folder in VS Code terminal
py -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
py manage.py migrate
py manage.py createsuperuser
py manage.py runserver
```
Open http://127.0.0.1:8000/

If PowerShell blocks activation, use `venv\\Scripts\\python.exe` instead of activating the environment.

## 3. Create users and roles
- Register a normal account at `/register/` (default role: Volunteer).
- Sign in to `/admin/` using the superuser created above.
- Under **Profiles**, change a test user's role to Organizer, Zone Lead, or Administrator.
- Create Zones, Events, and Shifts in the admin panel, or use the coordinator links after changing the role.
- Create test announcements in the admin panel or through the coordinator screen.

For a demo, create at least two normal volunteer accounts and one organizer account. Use two browser profiles to demonstrate simultaneous updates.

## 4. Included functionality
- Volunteer, Organizer, Zone Lead and Administrator role labels.
- Event, zone, shift, signup, attendance, announcement and audit models.
- Signup checks for existing registration, overlapping shifts and shift capacity.
- Signup creation/update is wrapped in a database transaction.
- Dashboard polls `/api/live-status/` every 15 seconds.
- Theme selection is saved in the browser using local storage.
- Django admin for data administration.

## 5. Important implementation notes
- SQLite is convenient for local development. For a multi-user production deployment, configure PostgreSQL and review database locking behavior.
- The live dashboard uses short polling, which is explicitly permitted by the SRS. It is not a WebSocket implementation.
- This is a complete runnable academic MVP, not a security-audited production service. Before public deployment, set a strong secret key through environment variables, set `DEBUG=False`, configure `ALLOWED_HOSTS`, HTTPS, secure cookies, backups, and a production database.
- Role assignment is intentionally controlled through Django admin. Public registration cannot choose a privileged role.
- Add your institution's required attribution/originality statement and document any external assets or AI assistance in your report.

## 6. Tests
```powershell
py manage.py test
```

## 7. Suggested demo sequence
1. Sign in as Organizer and create an event.
2. Publish two shifts with different time windows and a capacity of one or two.
3. Open a second browser profile as Volunteer and register.
4. Try registering the same volunteer for overlapping shifts; the app should reject it.
5. Open another volunteer account and fill the shift capacity.
6. Refresh the dashboard and show the updated live availability.
7. Mark attendance and inspect the Activity log.
8. Toggle between light and dark appearance.
