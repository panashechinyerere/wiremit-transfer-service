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

## Getting Started

1. **Configure environment variables:**
      bash
      cp .env.example .env
