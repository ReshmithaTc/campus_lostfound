# Campus Lost & Found

A full-stack Django web app where students can report and search for lost or
found items on campus — think of it as a lightweight, campus-only classifieds
board for missing wallets, ID cards, water bottles, and more.

## Features

- **Post a report** — mark an item as *Lost* or *Found*, with category,
  location, date, description, an optional photo, and your contact info.
- **Browse & search** — filter by keyword, category, or lost/found status.
  Paginated results, newest first.
- **Item detail page** — full description, photo, reporter's contact info,
  and a comment thread so people can post leads or ask questions.
- **Resolve items** — the original reporter can mark an item resolved once
  it's returned/claimed, which moves it out of the active listings.
- **My Reports** — a personal dashboard of everything you've posted.
- **Accounts** — sign up, log in/out, using Django's built-in auth system.
- **Admin panel** — manage all items/comments/users at `/admin/`.

## Tech stack

- Python 3 / Django (server-rendered, no separate frontend build step)
- SQLite (default; swap `DATABASES` in `settings.py` for Postgres/MySQL if needed)
- Bootstrap 5 (via CDN) for styling, plus a small custom stylesheet
- Pillow for image upload handling

## Project structure

```
campus_lostfound/
├── manage.py
├── requirements.txt
├── lostfound/            # project settings, root urls
├── items/                # the main app: models, views, forms, admin, urls
├── templates/             # HTML templates (base + items + registration)
├── static/css/style.css   # custom styling
└── media/                 # uploaded item photos (created at runtime)
```

## Setup

1. **Create a virtual environment (recommended)**
   ```bash
   python3 -m venv venv
   source venv/bin/activate        # Windows: venv\Scripts\activate
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run migrations** (creates `db.sqlite3` with all tables)
   ```bash
   python manage.py migrate
   ```

4. **Create an admin account**
   ```bash
   python manage.py createsuperuser
   ```

5. **Run the dev server**
   ```bash
   python manage.py runserver
   ```

6. Visit **http://127.0.0.1:8000/** to use the app, and
   **http://127.0.0.1:8000/admin/** to manage data.

## Notes for going further

- `DEBUG = True` and `SECRET_KEY` in `lostfound/settings.py` are fine for
  local dev/demo only — regenerate the secret key and set `DEBUG = False`
  plus proper `ALLOWED_HOSTS` before deploying anywhere public.
- Uploaded photos are stored under `media/item_images/` locally; for a real
  deployment you'll want cloud storage (e.g. S3) since most hosts don't
  persist local disk writes.
- To restrict signups to a college email domain, add a validator on the
  `email` field in `items/forms.py::SignUpForm`.
- Categories and statuses are defined as choices in `items/models.py` — add
  more there if your campus needs them (e.g. "Sports Equipment").

## Running tests

```bash
python manage.py test
```
