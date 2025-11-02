# Cinema Backend

Cinema Backend is a production-ready Django REST API for managing online movie ticket sales. It supports managing movies, cinema halls, sessions, seat reservations, and secure user bookings with JWT authentication.

## Features

- Custom user model with email-based authentication and optional phone numbers.
- JWT authentication powered by `djangorestframework-simplejwt`.
- CRUD management via Django admin for users, movies, halls, sessions, and bookings.
- Public API endpoints for browsing movies, halls, and available sessions.
- Secure booking workflow with seat availability checks, pricing by seat type, payment confirmation, and cancellation.
- Comprehensive API schema exposed via Swagger UI and ReDoc using `drf-spectacular`.
- CORS-ready configuration for future frontend integrations.
- Automated tests covering critical booking logic and user registration serialization.

## Project structure

```
cinema_backend/
├── cinema_backend/        # Project configuration
├── bookings/              # Booking domain logic and API
├── cinemas/               # Cinema halls and seats
├── movies/                # Movie catalogue
├── sessions/              # Movie sessions and availability
└── users/                 # Authentication, profiles, and JWT endpoints
```

## Getting started

### Prerequisites

- Python 3.10+
- PostgreSQL 13+ (SQLite is supported for local development)
- Recommended: virtual environment (`python -m venv .venv`)

### Installation

```bash
python -m venv .venv
source .venv/bin/activate  # On Windows use `.venv\\Scripts\\activate`
pip install --upgrade pip
pip install -r requirements.txt
```

### Environment variables

Create a `.env` file (or export environment variables) with the following keys:

```
DJANGO_SECRET_KEY=change-me
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1
DB_ENGINE=django.db.backends.postgresql
DB_NAME=cinema
DB_USER=cinema
DB_PASSWORD=cinema
DB_HOST=localhost
DB_PORT=5432
BOOKING_PAYMENT_TIMEOUT_MINUTES=15
```

If you prefer SQLite for local development, omit the database-related settings.

### Database setup

```bash
python manage.py migrate
python manage.py createsuperuser
```

### Running the development server

```bash
python manage.py runserver
```

Access the API at `http://127.0.0.1:8000/api/`.

- Swagger UI: `http://127.0.0.1:8000/api/docs/swagger/`
- ReDoc: `http://127.0.0.1:8000/api/docs/redoc/`
- Admin: `http://127.0.0.1:8000/admin/`

### Running tests

```bash
python manage.py test
```

## API overview

Key endpoints (prefixed with `/api/`):

- `auth/register/` – User registration.
- `auth/token/` – Obtain JWT access and refresh tokens.
- `auth/me/` – Retrieve or update the current user profile.
- `auth/me/bookings/` – View booking history.
- `movies/` – Browse movies.
- `cinemas/halls/` – List cinema halls with seat maps.
- `sessions/` – Browse upcoming sessions with live seat availability.
- `bookings/` – Create and manage bookings.

## Security considerations

- Password validation aligns with Django best practices.
- Custom permissions ensure bookings are visible only to their owners or staff.
- Booking logic validates session availability and prevents double-booking of seats.
- Configurable JWT lifetimes and payment timeout windows via environment variables.

## License

This project is provided for educational purposes. You are free to adapt it for your own deployments.
