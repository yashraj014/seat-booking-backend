from fastapi.testclient import TestClient
from main import app

client = TestClient(app)



def get_token(email: str, password: str)->str:
    response = client.post(
        '/login',
        data={"username": email, "password": password},
    )
    
    assert response.status_code == 200
    return response.json()["access_token"]


def test_booking_without_token():
    response = client.post("/seats/1/book")
    assert response.status_code == 401
    
def test_double_booking():
    token = get_token("testa@example.com", "password123")
    headers = {"Authorization": f"Bearer {token}"}
    
    
    first = client.post("/seats/1/book", headers=headers)
    assert first.status_code == 200

    # 2. Second booking on the same seat should fail with 409
    second = client.post("/seats/1/book", headers=headers)
    assert second.status_code == 409

    # Clean up so the seat is free for the next test
    client.post("/seats/1/cancel", headers=headers)
    
    
def test_cancel_others_seat():
    token_a = get_token("testa@example.com", "password123")
    token_b = get_token("testb@example.com", "password123")

    headers_a = {"Authorization": f"Bearer {token_a}"}
    headers_b = {"Authorization": f"Bearer {token_b}"}

    # 1. User A books seat 1
    book = client.post("/seats/1/book", headers=headers_a)
    assert book.status_code == 200

    # 2. User B tries to cancel User A's seat -> should be rejected (403)
    bad_cancel = client.post("/seats/1/cancel", headers=headers_b)
    assert bad_cancel.status_code == 403

    # Clean up: User A cancels their own seat so future test runs stay green
    good_cancel = client.post("/seats/1/cancel", headers=headers_a)
    assert good_cancel.status_code == 200