# Meeting Room Reservation Service

An asynchronous REST API service for managing office meeting room reservations, featuring JWT-based user authentication, role-based access control, conflict-free time slot validation, and automated Excel report generation uploaded directly to Yandex Disk.

---

## Key Features

* **Meeting Room Management:** Full CRUD operations for office meeting rooms with unique name validation (restricted to superusers for creation, updates, and deletion).
* **Conflict-Free Reservations:** Time-slot booking system with automated intersection validation (`from_reserve` / `to_reserve`), ownership checks, and personal reservation history (`GET /reservations/my_reservations`).
* **Authentication & RBAC:** JWT authentication and user registration powered by `FastAPI-Users` with automatic first-superuser bootstrapping on application startup.
* **Yandex Disk Excel Reports:** In-memory `.xlsx` report generation via `XlsxWriter` (`io.BytesIO`) aggregating reservation counts per room, uploaded and published to Yandex Disk via an asynchronous `httpx` client (`POST /yandex/`).

---

## Tech Stack

* **Core Framework:** Python 3.13, FastAPI, Uvicorn, Pydantic v2 (`pydantic-settings`)
* **Database & ORM:** SQLAlchemy 2.0 (Async), `aiosqlite` (SQLite), Alembic
* **Authentication:** `fastapi-users[sqlalchemy]` (JWT Bearer)
* **External Integrations:** `httpx` (Async REST client), `XlsxWriter` (Excel workbook builder)
* **Code Quality & CI:** Ruff, Mypy, Pytest, GitHub Actions

## Quick Start

### 1. Clone the repository and set up a virtual environment

    git clone git@github.com:briliov/practicum-room-reservation.git
    cd practicum-room-reservation
    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt

### 2. Configure environment variables

Copy `.env.example` to `.env` and fill in your values (including your Yandex Disk OAuth token):

    cp .env.example .env

Example `.env` variables:

    APP_TITLE="Meeting Room Reservation"
    APP_DESCRIPTION="Office meeting room booking API"
    DATABASE_URL=sqlite+aiosqlite:///./fastapi.db
    SECRET=your-secret-jwt-key
    FIRST_SUPERUSER_EMAIL=admin@admin.ru
    FIRST_SUPERUSER_PASSWORD=admin
    YANDEX_DISK_TOKEN=your-yandex-oauth-token

### 3. Apply database migrations & run server

    alembic upgrade head
    uvicorn app.main:app --reload

Interactive API documentation will be available at `http://localhost:8000/docs` (Swagger UI) and `http://localhost:8000/redoc` (ReDoc).

---

## Core API Endpoints

| Method | Endpoint | Access | Description |
| :--- | :--- | :--- | :--- |
| `POST` | `/auth/register` | Public | Register a new user account |
| `POST` | `/auth/jwt/login` | Public | Obtain a JWT Bearer access token |
| `GET` | `/meeting_rooms/` | Public | List all available meeting rooms |
| `POST` | `/meeting_rooms/` | Superuser | Create a new meeting room |
| `PATCH` / `DELETE` | `/meeting_rooms/{id}` | Superuser | Update or delete a meeting room |
| `GET` | `/reservations/` | Superuser | List all reservations across all rooms |
| `GET` | `/reservations/my_reservations` | Authenticated | List current user's reservations |
| `POST` | `/reservations/` | Authenticated | Book a meeting room for a time slot |
| `PATCH` / `DELETE` | `/reservations/{id}` | Owner / Superuser | Modify or cancel a reservation |
| `POST` | `/yandex/` | Superuser | Generate an Excel report and publish it to Yandex Disk |

---

## Author

**Egor Briliov** — [GitHub](https://github.com/briliov)
