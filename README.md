# SharedCalendar

SharedCalendar is a Django web application for planning together. Users create calendars, invite other people to join them, add events, and respond with an RSVP so everybody in the group knows who is coming. Public calendars can be discovered by anyone, while private calendars are visible only to their members.

**Live demo:** https://azraa.pythonanywhere.com/

## Demo accounts

Use these to try the live site:

| Username | Password | Notes |
|---|---|---|
| demo_user | demo1234 | Regular user (Standard Members) |
| moderator_user | mode1234 | Content Moderators group |
| Maria | mariamaria | Regular user |

---

## Table of contents

1. [Features](#features)
2. [Tech stack](#tech-stack)
3. [Project structure](#project-structure)
4. [Data model](#data-model)
5. [Users, groups and permissions](#users-groups-and-permissions)
6. [REST API](#rest-api)
7. [Asynchronous tasks](#asynchronous-tasks)
8. [Pages](#pages)
9. [Getting started (local setup)](#getting-started-local-setup)
10. [Environment variables](#environment-variables)
11. [Running Celery (optional)](#running-celery-optional)
12. [Running the tests](#running-the-tests)
13. [Deployment (PythonAnywhere)](#deployment-pythonanywhere)
14. [Security notes](#security-notes)

---

## Features

**Public section (anonymous users)**
- Home page with public calendars to explore and upcoming public events
- Browse, search and filter public calendars (by title and category)
- Browse public events and open calendar and event details
- Register and log in

**Private section (authenticated users)**
- Create, edit and delete your own calendars (public or private)
- Filter calendars "Near me" by the city saved in your profile, and see a "Calendars in your city" section on the home page
- Create, edit and delete events inside calendars you belong to
- Invite other users by username, then accept, decline or withdraw invitations
- RSVP to events (Going / Maybe / Not going)
- Profile page with email, bio, city, avatar and email notification preference (view, edit, delete account)
- Invitation and event reminder emails (printed to the console in the default setup)

**Other**
- Role-based permissions through two user groups
- REST API for calendars and events
- Background jobs with Celery (invitation emails, event reminders, cleanup). Requires Redis, a worker and beat; without a broker, tasks run immediately
- Custom 403, 404 and 500 error pages
- Responsive layout

## Tech stack

| Area | Technology |
|---|---|
| Backend | Python, Django 6.1, Django REST Framework |
| Database | SQLite by default (any relational database supported by Django can be configured) |
| Background tasks | Celery with Redis as the broker |
| Frontend | Django Template Engine, Bootstrap-based responsive layout, custom CSS |
| Media | Pillow (avatar uploads) |
| Configuration | `python-dotenv` and environment variables |

## Project structure

The project consists of five Django apps, each with a clear responsibility.

```
shared-calendar/
├── accounts/       # Custom user model, profile, registration, login, profile CRUD
├── calendars/      # Categories and shared calendars (CRUD, search, API)
├── events/         # Tags and events (CRUD, API, reminder task)
├── invitations/    # Calendar invitations and event RSVPs (+ email/cleanup tasks)
├── common/         # Home page, error handlers, shared mixins, API permissions, template tags
├── sharedcalendar/ # Project settings, root URLs, Celery configuration
├── templates/      # Base template, partials, per-app templates, error pages
├── static/         # CSS
├── requirements.txt
└── .env.example
```

## Data model

| Model | App | Description |
|---|---|---|
| `CustomUser` (extends `AbstractUser`) | accounts | Unique email on top of the built-in user |
| `UserProfile` | accounts | One-to-one with the user: bio, avatar, city, email notification flag |
| `Category` | calendars | Name and colour used for calendar badges |
| `SharedCalendar` | calendars | Title, description, public/featured flags, owner, category and members |
| `Tag` | events | Label for events |
| `Event` | events | Title, description, location, start/end time, calendar, creator and tags |
| `CalendarInvitation` | invitations | Sender, invitee and status (pending / accepted / declined) |
| `RSVP` | invitations | A user's response to an event (going / maybe / not going) |

**Relationships**
- Many-to-one: `SharedCalendar.owner`, `SharedCalendar.category`, `Event.calendar`, `Event.creator`, `CalendarInvitation.calendar/sender/invitee`, `RSVP.event/user`
- Many-to-many: `SharedCalendar.members` and `Event.tags`
- One-to-one: `UserProfile.user`

**Constraints:** one invitation per user per calendar, one RSVP per user per event, and event end time must be after the start time (validated in the model and in the API serializer).

## Users, groups and permissions

The built-in `User` is extended with `CustomUser` (unique email) and `UserProfile`.

Two groups are created automatically after migrations:

| Group | Permissions |
|---|---|
| **Standard Members** | View and add calendars, events and invitations. New users are added to this group at registration. |
| **Content Moderators** | View, change and delete calendars and events, so they can moderate content they do not own. |

To make someone a moderator, open the Django admin, go to **Users**, pick the user and add them to the *Content Moderators* group.

Owners can always edit and delete their own calendars. Event creators can edit and delete their own events.

## REST API

The API is built with Django REST Framework. Authentication uses sessions or HTTP Basic auth. Anyone can read data they are allowed to see, while writing requires authentication.

| Method | Endpoint | Description |
|---|---|---|
| GET, POST | `/calendars/api/` | List calendars / create a calendar |
| GET, PUT, PATCH, DELETE | `/calendars/api/<id>/` | Retrieve, update or delete a calendar |
| GET, POST | `/events/api/` | List events / create an event |
| GET, PUT, PATCH, DELETE | `/events/api/<id>/` | Retrieve, update or delete an event |

**Permissions**
- Default: `IsAuthenticatedOrReadOnly`
- `IsOwnerOrReadOnly` for calendars and `IsCreatorOrReadOnly` for events (see `common/permissions.py`): only the owner or creator can modify an object.
- Private calendars and their events are not returned to users who do not have access to them.

**Example**
```bash
curl http://127.0.0.1:8000/calendars/api/
curl -u username:password -X POST http://127.0.0.1:8000/events/api/ \
     -H "Content-Type: application/json" \
     -d '{"title": "Study session", "calendar": 1, "start_time": "2026-12-20T18:00:00+02:00", "end_time": "2026-12-20T20:00:00+02:00"}'
```

## Asynchronous tasks

Implemented with Celery (`sharedcalendar/celery.py`).

| Task | Trigger | Description |
|---|---|---|
| `invitations.tasks.send_invitation_email` | When an invitation is sent | Emails the invitee |
| `events.tasks.send_upcoming_event_reminders` | Celery beat, every 30 minutes | Emails calendar members about events starting within 30 minutes (only users with notifications enabled) |
| `invitations.tasks.cleanup_old_declined_invitations` | Celery beat, daily at midnight | Deletes declined invitations older than 30 days |

If `CELERY_BROKER_URL` is empty, Celery runs in **eager mode**: tasks execute immediately inside the web process, so the project works without Redis. Scheduled (beat) tasks only run when a worker and beat are started, see [Running Celery](#running-celery-optional).

## Pages

| Section | Pages |
|---|---|
| Common | Home |
| Accounts | Register, Login, Profile detail, Profile edit, Profile delete |
| Calendars | List (search by title, filter by category and "Near me"), Detail, Create, Edit, Delete |
| Events | List, Detail (with RSVP), Create, Edit, Delete |
| Invitations | Invitations list, Send invitation, Delete invitation |
| Errors | Custom 403, 404 and 500 pages |

All pages extend `templates/base.html` and reuse the `partials/navbar.html` and `partials/footer.html` partials. Navigation links change depending on whether the user is anonymous or logged in.

**Custom template tags and filters** (`common/templatetags/calendar_extras.py`)
- `status_badge` filter: maps an invitation/RSVP status to a Bootstrap colour
- `pending_invitations_count` tag: number of pending invitations shown in the navbar

## Getting started (local setup)

Requires Python 3.12 or newer.

### Steps

```bash
# 1. Clone the repository
git clone https://github.com/Azra-A/shared-calendar.git
cd shared-calendar

# 2. Create and activate a virtual environment
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS / Linux:
source .venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Create your .env file
cp .env.example .env        # Windows: copy .env.example .env
# then open .env and set SECRET_KEY (see below)

# 5. Apply migrations (this also creates the user groups, categories and tags)
python manage.py migrate

# 6. Create an administrator account
python manage.py createsuperuser

# 7. Start the development server
python manage.py runserver
```

Open http://127.0.0.1:8000/ in your browser. The admin site is at http://127.0.0.1:8000/admin/.

`migrate` also creates the starter categories (Family, Social, Sports, Study, Work), the event tags (In-Person, Online, Urgent, Weekend, Workshop) and the two user groups, so the filters and event form work right away.

Generate a secret key with:
```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

## Environment variables

Copy `.env.example` to `.env` and adjust the values.

| Variable | Required | Default | Description |
|---|---|---|---|
| `SECRET_KEY` | Yes | – | Django secret key. The project will not start without it. |
| `DEBUG` | No | `True` | Set to `False` in production. |
| `ALLOWED_HOSTS` | No | `127.0.0.1,localhost` | Comma-separated list of allowed hosts. |
| `CSRF_TRUSTED_ORIGINS` | No | empty | Comma-separated origins, e.g. `https://your-domain.com`. |
| `CELERY_BROKER_URL` | No | empty | Redis URL, e.g. `redis://localhost:6379/0`. Leave empty to run without Redis (tasks run immediately). |

Sample `.env` for local testing:

```env
SECRET_KEY=replace-me-with-a-generated-key
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost
CSRF_TRUSTED_ORIGINS=http://127.0.0.1:8000,http://localhost:8000
CELERY_BROKER_URL=
```

> Leave `CELERY_BROKER_URL` empty to run the project without Redis. Set it to `redis://localhost:6379/0` only when Redis is running and you start a Celery worker (see below).

## Running Celery (optional)

Set `CELERY_BROKER_URL=redis://localhost:6379/0` in `.env`, start Redis, then in separate terminals (with the virtual environment activated):

```bash
# Worker
celery -A sharedcalendar worker -l info
# On Windows, use the solo pool:
celery -A sharedcalendar worker -l info --pool=solo

# Scheduler (periodic tasks)
celery -A sharedcalendar beat -l info
```

## Running the tests

```bash
python manage.py test
```

The test suite contains **21 tests** covering model validation, forms (including disabled fields), profile views and authentication redirects, list and API views, access control for private calendars and events, invitation responses, and the invitation email and cleanup Celery tasks. Make sure `.env` exists first (the tests need `SECRET_KEY`).

## Deployment (PythonAnywhere)

The project is deployed at https://azraa.pythonanywhere.com/.

1. Clone the repository in a PythonAnywhere Bash console and create a virtualenv: `mkvirtualenv --python=/usr/bin/python3.12 shared-calendar`, then `pip install -r requirements.txt`.
2. Create a `.env` file in the project root with a new `SECRET_KEY`, `DEBUG=False`, `ALLOWED_HOSTS=azraa.pythonanywhere.com` and `CSRF_TRUSTED_ORIGINS=https://azraa.pythonanywhere.com`.
3. Run `python manage.py migrate`, `python manage.py collectstatic` and `python manage.py createsuperuser`.
4. On the **Web** tab: set the source directory and virtualenv, point the WSGI file to `sharedcalendar.settings`, and add static mappings: `/static/` → `<project>/staticfiles` and `/media/` → `<project>/media`.
5. Reload the web app.

To update the deployed version after pushing changes: `git pull`, `python manage.py migrate`, `python manage.py collectstatic`, then reload the web app.

## Security notes

- CSRF protection on all forms and POST actions
- Django ORM everywhere (no raw SQL), preventing SQL injection; template auto-escaping prevents XSS
- Secrets and environment-specific settings come from environment variables
- Access control on views (login required, owner/creator checks, membership checks for private calendars and events) and on API endpoints
- Parameter tampering prevented through server-side permission checks and by setting owner/creator on the server
- Password validators enabled; passwords are hashed by Django
- Deletion always asks for confirmation on a separate page
