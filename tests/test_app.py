from app import app

client = app.test_client()


def test_health_returns_ok():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.data == b"OK"


def test_home_page_loads():
    response = client.get("/")
    assert response.status_code == 200
    assert b"Cats" in response.data