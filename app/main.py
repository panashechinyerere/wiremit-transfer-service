from pathlib import Path
from typing import Optional
from fastapi import FastAPI, HTTPException, Query, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from app.db import get_db_connection
from app.fees import calculate_fee
from app.schemas import TransferCreate, TransferResponse, TransferStatus

STATIC_DIR = Path(__file__).resolve().parent / "static"

tags_metadata = [
    {"name": "System", "description": "Service and database health checks."},
    {"name": "Transfers", "description": "Create, retrieve, and cancel USD transfers."},
    {"name": "Customers", "description": "Customer profiles, saved recipients, and transfer history."},
]

app = FastAPI(
    title="Wiremit Transfer Service",
    description="USD remittance API supporting fee calculation (3%, min $2.00), transfer creation, cancellation, and history.",
    version="1.0.0",
    openapi_tags=tags_metadata,
)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    first_error = exc.errors()[0]
    field = ".".join(str(loc) for loc in first_error.get("loc", []) if loc != "body")
    msg = first_error.get("msg", "Invalid input")
    detail = f"{field}: {msg}" if field else msg
    return JSONResponse(status_code=status.HTTP_400_BAD_REQUEST, content={"detail": detail})


def _serialize_transfer(row: dict) -> TransferResponse:
    return TransferResponse(
        id=row["id"],
        customerId=row["customer_id"],
        recipientId=row["recipient_id"],
        amount=float(row["amount"]),
        fee=float(row["fee"]),
        total=float(row["total"]),
        status=row["status"],
        createdAt=row["created_at"],
    )


@app.get("/", include_in_schema=False)
def serve_ui():
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/health", tags=["System"])
def health_check():
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT 1;")
                cur.fetchone()
        return {"status": "ok"}
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Database unreachable: {exc}",
        )


@app.get("/customers", tags=["Customers"])
def list_customers():
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT id, full_name, email FROM customers ORDER BY id ASC;")
            return cur.fetchall()


@app.get("/customers/{customer_id}/recipients", tags=["Customers"])
def list_customer_recipients(customer_id: int):
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT id FROM customers WHERE id = %s;", (customer_id,))
            if not cur.fetchone():
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Customer {customer_id} not found.",
                )
            cur.execute(
                "SELECT id, full_name, email FROM recipients WHERE customer_id = %s ORDER BY id ASC;",
                (customer_id,),
            )
            return cur.fetchall()


@app.post("/transfers", response_model=TransferResponse, status_code=status.HTTP_201_CREATED, tags=["Transfers"])
def create_transfer(payload: TransferCreate):
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT id FROM customers WHERE id = %s;", (payload.customer_id,))
            if not cur.fetchone():
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Customer {payload.customer_id} does not exist.",
                )

            cur.execute(
                "SELECT id FROM recipients WHERE id = %s AND customer_id = %s;",
                (payload.recipient_id, payload.customer_id),
            )
            if not cur.fetchone():
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Recipient {payload.recipient_id} does not belong to customer {payload.customer_id}.",
                )

            fee = calculate_fee(payload.amount)
            total = payload.amount + fee

            cur.execute(
                """
                INSERT INTO transfers (customer_id, recipient_id, amount, fee, total, status)
                VALUES (%s, %s, %s, %s, %s, 'PENDING')
                RETURNING id, customer_id, recipient_id, amount, fee, total, status, created_at;
                """,
                (payload.customer_id, payload.recipient_id, payload.amount, fee, total),
            )
            row = cur.fetchone()
        conn.commit()

    return _serialize_transfer(row)


@app.get("/transfers/{transfer_id}", response_model=TransferResponse, tags=["Transfers"])
def get_transfer(transfer_id: int):
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, customer_id, recipient_id, amount, fee, total, status, created_at
                FROM transfers
                WHERE id = %s;
                """,
                (transfer_id,),
            )
            row = cur.fetchone()

    if not row:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Transfer {transfer_id} not found.",
        )
    return _serialize_transfer(row)


@app.patch("/transfers/{transfer_id}/cancel", response_model=TransferResponse, tags=["Transfers"])
def cancel_transfer(transfer_id: int):
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, customer_id, recipient_id, amount, fee, total, status, created_at
                FROM transfers
                WHERE id = %s
                FOR UPDATE;
                """,
                (transfer_id,),
            )
            row = cur.fetchone()

            if not row:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Transfer {transfer_id} not found.",
                )

            if row["status"] != "PENDING":
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"Cannot cancel transfer with status '{row['status']}'. Only PENDING transfers can be cancelled.",
                )

            cur.execute(
                """
                UPDATE transfers
                SET status = 'CANCELLED'
                WHERE id = %s
                RETURNING id, customer_id, recipient_id, amount, fee, total, status, created_at;
                """,
                (transfer_id,),
            )
            updated = cur.fetchone()
        conn.commit()

    return _serialize_transfer(updated)


@app.get("/customers/{customer_id}/transfers", response_model=list[TransferResponse], tags=["Customers"])
def list_customer_transfers(
    customer_id: int,
    status_filter: Optional[TransferStatus] = Query(default=None, alias="status"),
):
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT id FROM customers WHERE id = %s;", (customer_id,))
            if not cur.fetchone():
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Customer {customer_id} not found.",
                )

            if status_filter:
                cur.execute(
                    """
                    SELECT id, customer_id, recipient_id, amount, fee, total, status, created_at
                    FROM transfers
                    WHERE customer_id = %s AND status = %s
                    ORDER BY created_at DESC, id DESC;
                    """,
                    (customer_id, status_filter),
                )
            else:
                cur.execute(
                    """
                    SELECT id, customer_id, recipient_id, amount, fee, total, status, created_at
                    FROM transfers
                    WHERE customer_id = %s
                    ORDER BY created_at DESC, id DESC;
                    """,
                    (customer_id,),
                )
            rows = cur.fetchall()

    return [_serialize_transfer(row) for row in rows]
