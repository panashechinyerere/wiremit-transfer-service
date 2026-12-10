from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_create_transfer_invalid_amount():
    response = client.post(
        "/transfers",
        json={"customerId": 1, "recipientId": 1, "amount": 5.00},
    )
    assert response.status_code == 400
    assert "between 10.00 and 1000.00" in response.json()["detail"]


def test_create_transfer_wrong_recipient():
    # Recipient 3 belongs to Customer 2, not Customer 1
    response = client.post(
        "/transfers",
        json={"customerId": 1, "recipientId": 3, "amount": 100.00},
    )
    assert response.status_code == 400
    assert "does not belong" in response.json()["detail"]


def test_create_and_cancel_transfer_lifecycle():
    create_res = client.post(
        "/transfers",
        json={"customerId": 1, "recipientId": 1, "amount": 100.00},
    )
    assert create_res.status_code == 201
    created = create_res.json()
    assert created["fee"] == 3.0
    assert created["total"] == 103.0
    assert created["status"] == "PENDING"

    transfer_id = created["id"]

    # Fetch single transfer
    get_res = client.get(f"/transfers/{transfer_id}")
    assert get_res.status_code == 200
    assert get_res.json()["id"] == transfer_id

    # Cancel PENDING transfer -> 200
    cancel_res = client.patch(f"/transfers/{transfer_id}/cancel")
    assert cancel_res.status_code == 200
    assert cancel_res.json()["status"] == "CANCELLED"

    # Cancelling again -> 409 Conflict
    second_cancel = client.patch(f"/transfers/{transfer_id}/cancel")
    assert second_cancel.status_code == 409


def test_list_customer_transfers_with_status_filter():
    response = client.get("/customers/1/transfers?status=PAID")
    assert response.status_code == 200
    transfers = response.json()
    assert len(transfers) >= 1
    assert all(t["status"] == "PAID" for t in transfers)