# Building Management System

A full-stack, production-ready Building Management System (BMS) built with **FastAPI** (Python) and **React** (TypeScript). Designed for residential societies and apartment complexes to manage flats, members, maintenance, complaints, staff, visitors, finances, and more.

---

## Quick Start

### Prerequisites

- [Docker](https://docs.docker.com/get-docker/) >= 24.x
- [Docker Compose](https://docs.docker.com/compose/install/) >= 2.x
- Git

### Development Setup

```bash
# 1. Clone the repository
git clone https://github.com/your-org/building-management.git
cd building-management

# 2. Copy the environment template and fill in your values
cp .env.example .env
# Edit .env with your preferred editor – at minimum update SECRET_KEY

# 3. Start all services
docker-compose up -d

# 4. Wait for all containers to be healthy, then run database migrations
docker-compose exec backend alembic upgrade head

# 5. Seed initial data (roles, superadmin, sample building + flats + members)
docker-compose exec backend python scripts/seed_data.py

# 6. Open the application
#    Frontend:   http://localhost:3000
#    API Docs:   http://localhost:8000/docs
#    RabbitMQ:   http://localhost:15672  (guest / guest)
```

### Default Login Credentials

| Role        | Email                      | Password   |
|-------------|----------------------------|------------|
| Super Admin | admin@buildingms.com       | Admin@123  |

> Change these immediately in production.

---

## Production Deployment

```bash
# Build and start with production overrides
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d --build

# Place your SSL certificates at:
#   devops/nginx/ssl/fullchain.pem
#   devops/nginx/ssl/privkey.pem
# (or use Certbot – see devops/nginx/ for guidance)
```

---

## Architecture

The system follows a **clean layered architecture**:

```
┌─────────────────────────────────────────────────────┐
│                    React Frontend                    │
│           (Vite + TypeScript + MUI + Zustand)        │
└────────────────────────┬────────────────────────────┘
                         │ HTTP / REST
┌────────────────────────▼────────────────────────────┐
│                   Nginx Reverse Proxy                │
│               (/ → frontend, /api/ → backend)        │
└──────────┬─────────────────────────────┬────────────┘
           │                             │
┌──────────▼──────────┐       ┌──────────▼──────────┐
│   FastAPI Backend   │       │    Celery Workers    │
│  (Python 3.12)      │◄─────►│  (email, maintenance)│
└──────────┬──────────┘       └──────────┬──────────┘
           │                             │
┌──────────▼──────────┐       ┌──────────▼──────────┐
│  PostgreSQL 16       │       │    RabbitMQ 3.13    │
│  (primary datastore) │       │  (task broker)       │
└─────────────────────┘       └──────────┬──────────┘
                                         │
                               ┌─────────▼──────────┐
                               │    Redis 7          │
                               │  (cache + results)  │
                               └────────────────────┘
```

### Backend Layer Structure

```
backend/app/
├── api/v1/          # FastAPI routers (one file per domain)
├── core/            # Security, dependencies, middleware, pagination
├── models/          # SQLAlchemy ORM models
├── schemas/         # Pydantic request / response schemas
├── services/        # Business logic layer
├── repositories/    # Data access layer (async SQLAlchemy queries)
├── workers/         # Celery tasks (email, maintenance)
├── constants/       # Enums and shared constants
├── utils/           # File handling, report generation, helpers
└── templates/       # Jinja2 email templates
```

---

## API Documentation

Interactive docs available when running:

| Interface    | URL                              |
|--------------|----------------------------------|
| Swagger UI   | http://localhost:8000/docs       |
| ReDoc        | http://localhost:8000/redoc      |
| OpenAPI JSON | http://localhost:8000/openapi.json |

---

## Tech Stack

### Backend
| Technology          | Version | Purpose                        |
|---------------------|---------|--------------------------------|
| Python              | 3.12    | Runtime                        |
| FastAPI             | 0.111   | REST API framework             |
| SQLAlchemy (async)  | 2.0     | ORM + async DB access          |
| asyncpg             | 0.29    | Async PostgreSQL driver        |
| Alembic             | 1.13    | Database migrations            |
| Pydantic v2         | 2.7     | Data validation & serialisation|
| python-jose         | 3.3     | JWT tokens                     |
| passlib (bcrypt)    | 1.7     | Password hashing               |
| Celery              | 5.4     | Distributed task queue         |
| Redis               | 5.0     | Cache + Celery result backend  |
| ReportLab           | 4.2     | PDF report generation          |
| openpyxl            | 3.1     | Excel export                   |
| Pillow              | 10.3    | Image processing               |

### Frontend
| Technology            | Version | Purpose                       |
|-----------------------|---------|-------------------------------|
| React                 | 18      | UI framework                  |
| TypeScript            | 5.4     | Type safety                   |
| Vite                  | 5.3     | Build tool & dev server       |
| MUI (Material UI)     | 5.15    | Component library             |
| TanStack Query        | 5.40    | Server state management       |
| Zustand               | 4.5     | Client state management       |
| React Hook Form       | 7.52    | Form handling                 |
| Zod                   | 3.23    | Schema validation             |
| Chart.js              | 4.4     | Dashboard charts              |
| Axios                 | 1.7     | HTTP client                   |

### Infrastructure
| Technology    | Version | Purpose                            |
|---------------|---------|------------------------------------|
| PostgreSQL    | 16      | Primary relational database        |
| Redis         | 7       | Cache & Celery results             |
| RabbitMQ      | 3.13    | Message broker for Celery          |
| Nginx         | latest  | Reverse proxy + SSL termination    |
| Docker        | 24+     | Containerisation                   |
| GitHub Actions| -       | CI/CD pipelines                    |

---

## Modules

| Module          | Description                                                         |
|-----------------|---------------------------------------------------------------------|
| **Auth**        | JWT-based login, refresh tokens, password reset, profile management |
| **Buildings**   | CRUD for residential societies/complexes                            |
| **Flats**       | Flat inventory with occupancy status, type, and charges             |
| **Members**     | Resident management (owners, tenants, co-owners), move-in/out       |
| **Maintenance** | Monthly maintenance charges, payment tracking, overdue alerts       |
| **Expenses**    | Society expense tracking by category with approval workflow         |
| **Income**      | Income recording (parking, rentals, donations, etc.)                |
| **Complaints**  | Resident complaint ticketing with priority and status lifecycle     |
| **Notices**     | Notice board for announcements, events, emergencies                 |
| **Staff**       | Building staff management (security, cleaners, etc.)                |
| **Visitors**    | Visitor log and gate pass management                                |
| **Parking**     | Parking slot inventory and allocation to members                    |
| **Notifications**| In-app, email, and SMS notification system                        |
| **Reports**     | PDF and Excel exports for maintenance, expenses, income             |
| **Dashboard**   | Aggregated statistics and KPIs for building admins                  |
| **Audit Logs**  | Immutable record of all create/update/delete operations             |

---

## Running Tests

```bash
# Run all backend tests
docker-compose exec backend pytest tests/ -v --asyncio-mode=auto

# Run a specific test file
docker-compose exec backend pytest tests/test_auth.py -v

# Run with coverage report
docker-compose exec backend pytest tests/ --cov=app --cov-report=html
```

---

## Database Migrations

```bash
# Create a new migration after model changes
docker-compose exec backend alembic revision --autogenerate -m "describe your change"

# Apply all pending migrations
docker-compose exec backend alembic upgrade head

# Roll back the last migration
docker-compose exec backend alembic downgrade -1

# View migration history
docker-compose exec backend alembic history
```

---

## Environment Variables

See [.env.example](.env.example) for the full list of configurable variables with descriptions.

Key variables:

| Variable                      | Description                             |
|-------------------------------|-----------------------------------------|
| `DATABASE_URL`                | PostgreSQL async connection string      |
| `SECRET_KEY`                  | JWT signing secret (min 32 chars)       |
| `REDIS_URL`                   | Redis connection URL                    |
| `CELERY_BROKER_URL`           | RabbitMQ AMQP URL for Celery broker     |
| `SMTP_HOST` / `SMTP_USER`     | Email delivery configuration            |
| `ENVIRONMENT`                 | `development` / `staging` / `production`|

---

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/my-feature`)
3. Commit your changes following the existing code style
4. Ensure all tests pass (`pytest tests/ -v`)
5. Open a Pull Request targeting the `develop` branch

---

## License

MIT License – see [LICENSE](LICENSE) for details.
# building-management
