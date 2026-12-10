CREATE TABLE customers (
    id SERIAL PRIMARY KEY,
    full_name VARCHAR(255) NOT NULL,
    email VARCHAR(255) NOT NULL UNIQUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE recipients (
    id SERIAL PRIMARY KEY,
    customer_id INTEGER NOT NULL REFERENCES customers(id) ON DELETE CASCADE,
    full_name VARCHAR(255) NOT NULL,
    email VARCHAR(255) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_recipient_customer UNIQUE (id, customer_id)
);

CREATE TABLE transfers (
    id SERIAL PRIMARY KEY,
    customer_id INTEGER NOT NULL REFERENCES customers(id),
    recipient_id INTEGER NOT NULL,
    amount NUMERIC(10, 2) NOT NULL,
    fee NUMERIC(10, 2) NOT NULL,
    total NUMERIC(10, 2) NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'PENDING',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    -- Recipient must belong to the same customer
    CONSTRAINT fk_transfer_recipient
        FOREIGN KEY (recipient_id, customer_id)
        REFERENCES recipients(id, customer_id),

    -- Transfer amount validation
    CONSTRAINT chk_transfer_amount
        CHECK (amount BETWEEN 10.00 AND 1000.00),

    -- Fee cannot be less than the minimum
    CONSTRAINT chk_transfer_fee
        CHECK (fee >= 2.00),

    -- Total must equal amount plus fee
    CONSTRAINT chk_transfer_total
        CHECK (total = amount + fee),

    -- Only four permitted statuses
    CONSTRAINT chk_transfer_status
        CHECK (status IN (
            'PENDING',
            'PAID',
            'FAILED',
            'CANCELLED'
        ))
);

-- Indexes to improve common query performance
CREATE INDEX idx_transfers_customer
    ON transfers(customer_id);

CREATE INDEX idx_transfers_status_created
    ON transfers(status, created_at DESC);

CREATE INDEX idx_transfers_recipient
    ON transfers(recipient_id);

CREATE INDEX idx_recipients_customer
    ON recipients(customer_id);