# Evently — Event Ticket Booking System

A full-stack event ticket booking application developed for the Incubyte TDD Kata assessment. Evently allows customers to discover events, book tickets, manage reservations and cancel bookings. Administrators can create, update and delete events and manage ticket inventory.

## Features

### Customer

- User registration and JWT-based authentication.
- Browse upcoming events.
- Search and filter events by name, venue, category, date and price.
- Book multiple tickets with automatic price calculation.
- View personal booking history.
- Cancel eligible bookings and restore ticket availability.
- Responsive user interface.

### Administrator

- Role-based access control.
- Create, update and delete events.
- Add seats to existing events.
- Monitor upcoming events and ticket availability.
- Prevent duplicate event codes.

### Backend Reliability

- PostgreSQL database persistence.
- Transactional booking and cancellation operations.
- Pessimistic row-level locking to prevent concurrent overselling.
- Password hashing using Argon2.
- Request validation and structured error responses.
- Database constraints and Alembic migrations.
- Isolated test database.

## Technology Stack

| Layer | Technologies |
|---|---|
| Backend | Python, FastAPI |
| Frontend | React, JavaScript, Tailwind CSS |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Database migrations | Alembic |
| Authentication | JWT, Argon2 |
| Backend testing | Pytest, pytest-cov |
| Frontend testing | Vitest, React Testing Library |
| HTTP client | Axios |
| Build tool | Vite |
| Version control | Git, GitHub |

## Architecture

The application follows a layered architecture with separation of responsibilities between API endpoints, business logic, database models and validation schemas.

```text
React Frontend
      |
   REST API
      |
FastAPI Controllers
      |
 Service Layer
      |
  SQLAlchemy
      |
  PostgreSQL
```

## Project Structure

```text
event-ticket-booking-system/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── database/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── services/
│   │   └── main.py
│   ├── migrations/
│   ├── scripts/
│   ├── tests/
│   ├── .env.example
│   ├── alembic.ini
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── api/
│   │   ├── components/
│   │   ├── context/
│   │   ├── hooks/
│   │   ├── pages/
│   │   ├── routes/
│   │   ├── tests/
│   │   └── utils/
│   └── package.json
├── prompts/
├── screenshots/
└── README.md
```

## Getting Started

### Prerequisites

- Python 3.14
- Node.js 26
- PostgreSQL
- Git
- npm

The application was developed and tested using Python 3.14.11 and Node.js 26.15.0.

### 1. Clone the Repository

```bash
git clone https://github.com/BrijeshPatra/event-ticket-booking-system.git
cd event-ticket-booking-system
```

### 2. Database Setup

Create two PostgreSQL databases using pgAdmin or psql:

```sql
CREATE DATABASE event_ticket_booking;
CREATE DATABASE event_ticket_booking_test;
```

The second database is used for isolated automated testing.

### 3. Backend Setup

Open a terminal from the project root.

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Generate a JWT secret:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Configure the backend `.env` file:

```env
DATABASE_URL=postgresql+psycopg://postgres:YOUR_PASSWORD@localhost:5432/event_ticket_booking
TEST_DATABASE_URL=postgresql+psycopg://postgres:YOUR_PASSWORD@localhost:5432/event_ticket_booking_test
JWT_SECRET_KEY=YOUR_GENERATED_SECRET
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
CORS_ORIGINS=["http://localhost:5173"]
```

Replace the placeholders with your own credentials. URL-encode special characters in database passwords.

Apply database migrations:

```bash
alembic upgrade head
```

Create an administrator account:

```bash
python -m scripts.create_admin
```

Start the backend server:

```bash
python -m uvicorn app.main:app --reload
```

Backend URL: http://localhost:8000

Swagger API documentation: http://localhost:8000/docs

### 4. Frontend Setup

Open another terminal from the project root.

```powershell
cd frontend
npm ci
Copy-Item .env.example .env
```

Configure the frontend `.env` file:

```env
VITE_API_BASE_URL=http://localhost:8000/api
```

Start the frontend:

```bash
npm run dev
```

Application URL: http://localhost:5173

Register a customer account through the registration page or log in using the administrator account created earlier.

## API Endpoints

### Authentication

| Method | Endpoint | Access |
|---|---|---|
| POST | /api/auth/register | Public |
| POST | /api/auth/login | Public |
| GET | /api/auth/me | Authenticated |

### Events

| Method | Endpoint | Access |
|---|---|---|
| GET | /api/events | Authenticated |
| GET | /api/events/search | Authenticated |
| POST | /api/events | Admin |
| PUT | /api/events/{id} | Admin |
| DELETE | /api/events/{id} | Admin |
| POST | /api/events/{id}/add-seats | Admin |

### Bookings

| Method | Endpoint | Access |
|---|---|---|
| POST | /api/events/{id}/book | Authenticated |
| GET | /api/bookings/me | Authenticated |
| POST | /api/bookings/{id}/cancel | Booking owner |

## Business Rules

- Ticket quantities must be positive whole numbers.
- Customers cannot book more tickets than are available.
- Past events cannot be booked.
- Booking prices are preserved at the time of purchase.
- Only the booking owner can cancel a reservation.
- Cancellation is permitted only before the event starts.
- Cancelled bookings cannot be cancelled again.
- Successful cancellation restores ticket availability.
- Events with existing booking records cannot be deleted.
- Administrative operations require administrator privileges.

## Concurrency and Transaction Management

Booking and cancellation operations use database transactions and PostgreSQL row-level locking.

When a booking request is processed, the corresponding event row is locked before validating ticket availability and updating inventory. This prevents concurrent requests from overselling tickets.

Booking creation and inventory updates are committed together. Failed operations are rolled back.

Concurrency tests cover competing booking requests and duplicate cancellation attempts.

## Test-Driven Development

The project was developed using the Red-Green-Refactor approach:

1. **Red:** Write tests for the expected behavior.
2. **Green:** Implement the functionality required to pass the tests.
3. **Refactor:** Improve code structure while preserving behavior.

The Git commit history documents the incremental development of authentication, event management, booking, cancellation, concurrency handling and frontend functionality.

## Running Tests

### Backend

From the backend directory with the virtual environment activated:

```bash
python -m pytest -q
```

Generate the coverage report:

```bash
python -m pytest --cov=app --cov-report=term-missing --cov-report=html --cov-branch -q
```

The HTML coverage report is generated in `backend/htmlcov/`.

### Frontend

From the frontend directory:

```bash
npm test
npm run test:coverage
npm run lint
npm run build
```

The frontend coverage report is generated in `frontend/coverage/`.

## Test Results

Final local verification: December 12, 2026.

| Metric | Result |
|---|---:|
| Backend tests passed | 191/191 |
| Frontend tests passed | 70/70 |
| Total automated tests passed | 261/261 |
| Backend combined coverage | 97% |
| Frontend statement coverage | 79.08% |
| Frontend branch coverage | 75.78% |
| Frontend function coverage | 85.60% |
| Frontend line coverage | 79.71% |
| ESLint errors | 0 |
| Frontend production build | Passed |

The backend test run reported 48 dependency deprecation warnings. ESLint reported two warnings from generated coverage files. No tests failed.

## Application Screenshots

### Login

![Login](screenshots/login.png)

### Customer Dashboard

![Customer Dashboard](screenshots/dashboard.png)

### My Bookings

![My Bookings](screenshots/mybookings.png)

### Admin Dashboard

![Admin Dashboard](screenshots/admin.png)

## Known Limitations and Future Improvements

- Administrator dashboard currently displays upcoming events.
- Payment gateway integration is outside the current project scope.
- Authentication rate limiting could be added.
- Additional frontend tests could improve authentication context and navigation coverage.
- Full browser-based end-to-end test automation could be introduced.
- Dependency deprecation warnings should be addressed in future updates.

## My AI Usage

### AI Tool Used

OpenAI ChatGPT.

### How I Used AI

I used ChatGPT extensively as a development assistant throughout this assessment.

AI assistance included:

- Understanding requirements and planning the application architecture.
- Designing database models and REST API endpoints.
- Generating backend and frontend tests.
- Generating substantial portions of the implementation code.
- Following the Red-Green-Refactor development workflow.
- Debugging database, authentication, migration and frontend integration issues.
- Understanding transaction management and concurrency handling.
- Reviewing security considerations and code structure.
- Preparing project documentation.

I executed the implementation locally, configured the development environment, ran automated tests, resolved integration issues, performed selected manual checks and maintained the Git repository.

### Reflection

AI assistance helped me work with an unfamiliar technology stack and understand how to approach full-stack development using TDD.

The most valuable learning areas were database transactions, concurrent booking operations, authentication, dependency injection and frontend integration.

I also learned that AI-generated code requires verification through testing and review rather than assuming that generated implementations are correct.

### AI Conversation History

The AI conversation records associated with this assessment are maintained in the `prompts/` directory.

AI-assisted implementation commits include ChatGPT co-author attribution.

## Author

**Brijesh Patra**

GitHub: https://github.com/BrijeshPatra

Developed for the Incubyte TDD Kata assessment.