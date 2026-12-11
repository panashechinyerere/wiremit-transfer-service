Wiremit is an international money transfer and global payments platform for individuals, businesses, and developers.
Key capabilities include:
• Personal: Fast cross-border transfers with transparent pricing and competitive exchange rates.

• Business: Multi-currency fiat accounts and stablecoin wallets with currency on- and off-ramping.

• Developers: APIs and SDKs to integrate global payout and transfer workflows.

# Wiremit Transfer Service

First version of Wiremit's USD transfer service built with **FastAPI**, **PostgreSQL 16**, and **Docker**.

## Focus Areas & Design Decisions
The app focuses primarily on **Backend Engineering and Data Integrity**:
- **Database-level invariants:** Enforced amount bounds (`10.00`–`1000.00`), minimum fee (`>= 2.00`), exact total arithmetic (`total = amount + fee`), and recipient-customer ownership via a composite foreign key (`fk_transfer_recipient`) directly in PostgreSQL so invalid financial states cannot be persisted.
- **Exact decimal arithmetic:** Replaced floating-point math in `calculate_fee` with Python's `Decimal` (`ROUND_HALF_UP`) so edge cases like `$66.67` (`$2.0001`) compute accurately to `$2.00`.
- **Row-level locking on cancellation:** `PATCH /transfers/{id}/cancel` uses `SELECT ... FOR UPDATE` to prevent race conditions if two cancellation requests arrive concurrently.

   **key notes**
  Idempotency keys:
- Support an Idempotency-Key header on POST /transfers to prevent duplicate transfers during network retries.
  Authentication & authorization:
- Scope endpoints to authenticated customers using JWTs instead of passing customerId in the request body.
  Database migrations:
- Introduce Alembic for versioned schema migrations instead of raw SQL initialization scripts.
  Audit logging & state transitions:
- Record status transition timestamps (paid_at, cancelled_at) and an immutable ledger/event table for reconciliation.

**How to run
Live Deployment**

Web Dashboard & API: https://wiremit-transfer-service-y5r0.onrender.com/docs#/System/health_check_health_get
Interactive API Docs (Swagger UI): https://wiremit-transfer-service-y5r0.onrender.com/docs#/System/health_check_health_get

Health Check: https://wiremit-transfer-service.onrender.com/health

Tech Stack

Backend: Python 3.12, FastAPI, Uvicorn, Pydantic v2, psycopg (v3)

Database: PostgreSQL 16 (with CHECK constraints, indexes, and row-level locking)

Frontend: Responsive HTML/Tailwind/JavaScript dashboard (app/static/index.html) & Flutter client (wiremit_app/)

DevOps & Testing: Docker, Docker Compose, Pytest, GitHub Actions CI

How to Run (Docker Compose)
start Docker app 
download and start Vscode terminal

Running with Docker Compose starts both PostgreSQL 16 and the FastAPI service in isolated containers and automatically initializes sql/schema.sql and sql/sample_data.sql.

Prerequisites

Docker Desktop (or Docker Engine with Docker Compose v2) installed and running.

Steps

Clone the repository:

  **git clone https://github.com/panashechinyerere/wiremit-transfer-service.git
cd wiremit-transfer-service**


Build and start the containers:

  **docker compose up --build -d
**

Verify the service is healthy:

**curl http://localhost:8000/health**


Expected response:

  {"status":"ok"}


Open the application in your browser:

**  **Money Transfer Dashboard: http://localhost:8000/**

  **Swagger API Documentation: http://localhost:8000/docs****

Run the automated test suite inside Docker:

  **docker compose exec api pytest -v**


Stop the containers (when finished):

  **docker compose down**


(Use docker compose down -v if you want to wipe the database volume and re-seed from scratch.)
