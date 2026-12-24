# Meeting Room Reservation Service

<!-- TECH_STACK:START layout="inline" -->
<p>
  <a href="https://github.com/briliov?tab=repositories&topic=python"><img src="https://raw.githubusercontent.com/briliov/gh-readme-hub/master/assets/badges/python.svg" alt="PYTHON" vspace="4" hspace="3"></a>
  <a href="https://github.com/briliov?tab=repositories&topic=pydantic"><img src="https://raw.githubusercontent.com/briliov/gh-readme-hub/master/assets/badges/pydantic.svg" alt="PYDANTIC" vspace="4" hspace="3"></a>
  <a href="https://github.com/briliov?tab=repositories&topic=sqlalchemy"><img src="https://raw.githubusercontent.com/briliov/gh-readme-hub/master/assets/badges/sqlalchemy.svg" alt="SQLALCHEMY" vspace="4" hspace="3"></a>
  <a href="https://github.com/briliov?tab=repositories&topic=alembic"><img src="https://raw.githubusercontent.com/briliov/gh-readme-hub/master/assets/badges/alembic.svg" alt="ALEMBIC" vspace="4" hspace="3"></a>
  <a href="https://github.com/briliov?tab=repositories&topic=sqlite"><img src="https://raw.githubusercontent.com/briliov/gh-readme-hub/master/assets/badges/sqlite.svg" alt="SQLITE" vspace="4" hspace="3"></a>
  <a href="https://github.com/briliov?tab=repositories&topic=xlsxwriter"><img src="https://raw.githubusercontent.com/briliov/gh-readme-hub/master/assets/badges/xlsxwriter.svg" alt="XLSXWRITER" vspace="4" hspace="3"></a>
</p>
<!-- TECH_STACK:END -->


An asynchronous REST API service for managing office meeting room reservations, featuring JWT-based user authentication, role-based access control, conflict-free time slot validation, and automated Excel report generation uploaded directly to Yandex Disk.

---

## Key Features

* **Meeting Room Management:** Full CRUD operations for office meeting rooms with unique name validation (restricted to superusers for creation, updates, and deletion).
* **Conflict-Free Reservations:** Time-slot booking system with automated intersection validation (`from_reserve` / `to_reserve`), ownership checks, and personal reservation history (`GET /reservations/my_reservations`).
* **Authentication & RBAC:** JWT authentication and user registration powered by `FastAPI-Users` with automatic first-superuser bootstrapping on application startup.
* **Yandex Disk Excel Reports:** In-memory `.xlsx` report generation via `XlsxWriter` (`io.BytesIO`) aggregating reservation counts per room, uploaded and published to Yandex Disk via an asynchronous `httpx` client (`POST /yandex/`).

---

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
