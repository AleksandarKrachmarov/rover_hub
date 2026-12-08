# RoverHub

**RoverHub** is a community platform for robotics engineers and hobbyists. Users document their robot builds as *projects*, attach the hardware *components* they use (a bill of materials), and keep a chronological *build log* of progress, notes and photos.

> Individual exam project for the SoftUni **Django Advanced** course.

**Live demo:** https://rover-hub.onrender.com

---

## Table of Contents

1. [Overview](#1-overview)
2. [Live Demo & Deployment](#2-live-demo--deployment)
3. [Architecture & Key Features](#3-architecture--key-features)
4. [Local Setup & Installation](#4-local-setup--installation)
5. [Environment Variables](#5-environment-variables)
6. [Running Tests](#6-running-tests)
7. [Notes / Academic Context](#7-notes--academic-context)

---

## 1. Overview

RoverHub lets builders showcase and track robotics projects.

**Features**

- Browse a registry of projects (paginated, sortable, filterable by tag).
- Project inspection sheets with description, status, cover image, tags, bill of materials and build-log timeline.
- Per-project build logs with optional photos.
- Catalogue of hardware components grouped by category (controller, sensor, motor, power, chassis, other).
- Public directory of creators with profile pages.
- Owner-only JSON report export for each project.
- Read-only JSON summary API for authenticated users.

**Public vs. authenticated areas**

| Area | Anonymous | Authenticated | Owner / Moderator |
|------|-----------|---------------|-------------------|
| Home page and announcements | ✔ | ✔ | ✔ |
| Project list and detail | ✔ | ✔ | ✔ |
| Components list | ✔ | ✔ | ✔ |
| Creators list and profiles | ✔ | ✔ | ✔ |
| Register / log in | ✔ | – | – |
| Create a project | ✘ | ✔ | ✔ |
| Project summary API (JSON) | ✘ | ✔ | ✔ |
| Edit a project, manage its components and build logs, generate its JSON report | ✘ | ✘ | Owner only |
| Delete a project or build log | ✘ | ✘ | Owner, or Moderators with the delete permission |

---

## 2. Live Demo & Deployment

The application is deployed on **Render** at **https://rover-hub.onrender.com**.

| Concern | Solution |
|---------|----------|
| Web server | **Gunicorn** (WSGI) running as a Render Web Service |
| Database | **PostgreSQL** (Render-managed instance), accessed via `psycopg2-binary` |
| Static files | Collected with `collectstatic` and served by **WhiteNoise** middleware |
| Configuration | Environment variables set in the Render dashboard (see [section 5](#5-environment-variables)) |

Typical Render setup (adjust to your service):

- **Build command:** `pip install -r requirements.txt && python manage.py collectstatic --no-input && python manage.py migrate`
- **Start command:** `gunicorn rover_hub.wsgi:application`

> **Note:** Uploaded media (cover images, build-log photos, avatars, generated reports) is stored on the local filesystem under `MEDIA_ROOT`. On Render's free tier the disk is ephemeral, so uploaded files do not persist across redeploys unless a persistent disk or external storage is configured.

---

## 3. Architecture & Key Features

### Apps

| App | Responsibility |
|-----|----------------|
| `core` | Home page and the `Announcement` model (admin-managed notices shown on the home page) |
| `accounts` | Registration, login/logout, `UserProfile`, creators list and detail pages, role/group assignment |
| `projects` | `Project`, `Tag`, `ProjectComponent`, `BuildLog`; CRUD views, ownership mixins, JSON report generation |
| `components` | `Component` catalogue and its list view |
| `api` | Django REST Framework endpoint(s) |

### Models and relationships

- **`Project`**: `creator` (FK → User), `tags` (M2M → `Tag`), `components` (M2M → `Component` *through* `ProjectComponent`). Fields include name, description, status (`planning`, `in_progress`, `testing`, `completed`) and an optional cover image.
- **`ProjectComponent`** (through model): FK to `Project` and `Component`, plus `quantity`.
- **`BuildLog`**: FK to `Project` (`related_name='logs'`) and `author` (FK → User), with title, description and optional photo.
- **`Component`**: name, description, manufacturer, category choice and optional photo.
- **`UserProfile`**: one-to-one with the User model (bio, avatar).
- **`Announcement`**: title, content, `is_active` flag.

### Extended User and groups

- The User model is extended through a one-to-one **`UserProfile`**. A `post_save` signal creates the profile for every new user.
- The same signal adds new users to the **`Roboticists`** group (created on demand).
- **`Moderators`** is a group managed in Django Admin. Its members are given only the delete permissions for projects and build logs (`projects.delete_project`, `projects.delete_buildlog`). Editing stays owner-only.
- `UserProfile.role` exposes `Moderator` or `Roboticist` for display.

### Forms and validation

- `CustomUserCreationForm` extends Django's `UserCreationForm` with a required email field.
- `ProjectForm`, `BuildLogForm` and `ProjectComponentForm` are `ModelForm`s with custom labels, help texts, error messages and widgets. For example, quantity enforces a minimum of 1 and tags use checkboxes.
- Django's password validators are enabled.

### Class-Based Views

All views are CBVs: `ListView`, `DetailView`, `CreateView`, `UpdateView`, `DeleteView`, `View` and `LoginView`/`LogoutView`. Access control uses `LoginRequiredMixin`, `UserPassesTestMixin` and custom mixins in `projects/mixins.py`: `ProjectOwnerMixin`, `ProjectChildOwnerMixin` and `OwnerOrModeratorDeleteMixin`.

### REST API (Django REST Framework)

| Method | Route | Access | Description |
|--------|-------|--------|-------------|
| `GET` | `/api/projects/<project_id>/summary/` | Authenticated | JSON summary of a project: `project_id`, `name`, `status`, `created_at`, `components_count`, `total_components_units`, `logs_count` |

### Asynchronous report generation

`projects/report_generator.py` builds a full JSON engineering report (components and build logs) using `asyncio` (`asyncio.gather` for data preparation, `asyncio.to_thread` for file I/O). The report is saved to `MEDIA_ROOT/project_reports/project_<id>_report.json`. Only the project owner can trigger it (via a `POST` form on the project page) and see the link to the latest report.

### Templates and error pages

- Template inheritance from a shared `base.html`, with per-page CSS blocks.
- Custom **`404.html`** and **`500.html`** pages (served when `DEBUG=False`).
- Custom industrial/"telemetry lab" styling in `static/css/`.

### Security

- CSRF protection on all forms; ownership and permission checks on all write views.
- Secrets and host configuration read from environment variables (`.env` is git-ignored).
- WhiteNoise and `SecurityMiddleware` enabled; clickjacking middleware enabled.
- **Always set a strong `SECRET_KEY` and `DEBUG=False` in production.**

---

## 4. Local Setup & Installation

**Prerequisites:** Python 3.12+ (use the version you develop with), PostgreSQL, Git.

```bash
# 1. Clone the repository
git clone https://github.com/AleksandarKrachmarov/rover_hub
cd rover_hub

# 2. Create and activate a virtual environment
python -m venv .venv

# Windows (PowerShell)
.venv\Scripts\Activate.ps1
# Windows (cmd)
.venv\Scripts\activate.bat
# macOS / Linux
source .venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt
```

**4. Create the PostgreSQL database**

```sql
CREATE DATABASE rover_hub;
CREATE USER rover_user WITH PASSWORD 'change-me';
GRANT ALL PRIVILEGES ON DATABASE rover_hub TO rover_user;
-- PostgreSQL 15+: the user also needs rights on the public schema
\c rover_hub
GRANT ALL ON SCHEMA public TO rover_user;
```

**5. Configure environment variables**: create a `.env` file in the project root (next to `manage.py`) using the sample in [section 5](#5-environment-variables).

```bash
# 6. Apply migrations
python manage.py migrate

# 7. (Optional) Create an admin user
python manage.py createsuperuser

# 8. Collect static files
python manage.py collectstatic --no-input

# 9. Run the development server
python manage.py runserver
```

Open http://127.0.0.1:8000/.

**Optional: set up the Moderators group.** In Django Admin (`/admin/`), create a group named `Moderators` and give it the `projects | project | Can delete project` and `projects | build log | Can delete build log` permissions. Add trusted users to it.

---

## 5. Environment Variables

Variables are read from the process environment. For local development, `settings.py` also loads a `.env` file from the project root.

| Variable | Description | Default if unset |
|----------|-------------|------------------|
| `SECRET_KEY` | Django secret key. **Required in production.** | insecure fallback (dev only) |
| `DEBUG` | `True` / `False` | `True` |
| `ALLOWED_HOSTS` | Comma-separated hostnames | `127.0.0.1,localhost` |
| `CSRF_TRUSTED_ORIGINS` | Comma-separated origins including scheme | empty |
| `DB_NAME` | PostgreSQL database name | `rover_hub` |
| `DB_USER` | PostgreSQL user | `rover_user` |
| `DB_PASSWORD` | PostgreSQL password | empty |
| `DB_HOST` | PostgreSQL host | `localhost` |
| `DB_PORT` | PostgreSQL port | `5432` |

There are no additional async or optional variables: report generation uses Python's built-in `asyncio` and needs no broker or extra configuration.

**Sample `.env` (placeholders only, never commit real values):**

```env
# Django
SECRET_KEY=replace-with-a-long-random-string
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost
CSRF_TRUSTED_ORIGINS=http://127.0.0.1:8000,http://localhost:8000

# PostgreSQL
DB_NAME=rover_hub
DB_USER=rover_user
DB_PASSWORD=change-me
DB_HOST=localhost
DB_PORT=5432
```

**Production example (Render dashboard):**

```env
DEBUG=False
ALLOWED_HOSTS=rover-hub.onrender.com
CSRF_TRUSTED_ORIGINS=https://rover-hub.onrender.com
SECRET_KEY=<generated-secret>
DB_NAME=<render-db-name>
DB_USER=<render-db-user>
DB_PASSWORD=<render-db-password>
DB_HOST=<render-db-host>
DB_PORT=5432
```

Generate a secret key with:

```bash
python -c "from django.core.management.utils import get_random_secret_key as g; print(g())"
```

---

## 6. Running Tests

The project includes an automated Django test suite covering models, views, permissions and the API across the `core`, `projects`, `components` and `api` apps.

```bash
python manage.py test
```

Run a single app or test case:

```bash
python manage.py test projects
python manage.py test projects.tests.<TestCaseName>
```

Tests need a PostgreSQL user with permission to create databases, because Django creates a temporary `test_<DB_NAME>` database.

---

## 7. Notes / Academic Context

RoverHub is an **individual project** built for the **SoftUni Django Advanced** course. It demonstrates modular app design, model relationships (including a through model), CBVs with custom permission mixins, forms with validation, signals, the Django Admin groups and permissions model, asynchronous processing, a DRF endpoint, custom error pages, automated tests and deployment to a cloud platform.
