HQ–District Data Collection & Reporting System
=================================================
Minimal runnable starter full-stack project (backend + frontend).

Backend (Django + DRF + Channels) located in ./backend
Frontend (React + Vite + AG Grid) located in ./frontend

This starter includes:
- JWT auth (simplejwt)
- Basic models: District, Task, Submission
- APIs for task list/create and submissions
- WebSocket notifications scaffold via Django Channels
- Docker Compose (optional)

How to run (basic):
Backend:
  cd backend
  python -m venv venv
  source venv/bin/activate
  pip install -r requirements.txt
  python manage.py migrate
  python manage.py createsuperuser
  python manage.py runserver

Frontend:
  cd frontend
  npm install
  npm run dev

Notes:
- This is a starter skeleton. Extend models, validations, grid features, and UI per your SRS.
- For production, configure environment variables, allowed hosts, static files, and secure credentials.


Additional notes:
- Server-side validation added for number/date/dropdown types.
- Unit tests added under backend/core/tests.py. Run `python manage.py test`.
- CI workflow added (.github/workflows/ci.yml) to run tests on push.


v3 updates:
- Client-side validation and enhanced AG Grid editors.
- Admin panel for user management and district reassignment.
- Submission audit fields and is_valid/validation_errors stored.
- WebSocket TaskStatusConsumer for real-time updates.
- Frontend placeholder tests and CI updated to run them.


Deployment package: docker-compose.yml and DEPLOYMENT_GUIDE.md included. Use docker compose up -d --build to start.


## Production / Deployment Notes
See `docker-compose.prod.yml` and `backend/PRODUCTION_NOTES.md` for production deployment checklist. Do NOT commit `.env` or secrets into the repository.
