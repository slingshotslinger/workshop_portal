# Campus Event & Workshop Portal (`workshop_portal`)

Full-stack Django application for managing Postgraduate Computer Science Department workshops, speaker details, validated workshop proposals, and user accounts with profile image validation.

## Features
- **Authentication & Profile Management**: Signup, login, logout, and profile editing with JPG/PNG/WEBP image validation (extension, Pillow integrity check, 2 MB max size).
- **Workshop CRUD (Django ORM)**: Create, view, update, and delete workshops with status badges (`Upcoming`, `Ongoing`, `Completed`, `Cancelled`).
- **Validated Workshop Proposals**: Submit and browse proposals with client-side JS and server-side Django form/model validation.
- **Pagination**: 5 records per page with Previous/Next, page numbers, and invalid/out-of-range page handling.
- **Render Ready**: Configured with `gunicorn`, `whitenoise`, `dj-database-url`, `render.yaml`, `build.sh`, and Cloudinary media storage with local `MEDIA_ROOT` fallback.

## Local Setup
```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

## Render Deployment
- Build Command: `./build.sh`
- Start Command: `gunicorn workshop_portal.wsgi:application`
- Environment Variables: `SECRET_KEY`, `DEBUG=False`, `DATABASE_URL`, `CLOUDINARY_URL` (for persistent profile images).
