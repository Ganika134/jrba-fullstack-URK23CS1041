# Step 2 – Test Flask Health and Court APIs

def test_health_api(client):
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json["status"] == "ok"
    assert response.json["env"] == "testing"


def test_home_page(client):
    response = client.get("/")

    assert response.status_code == 200
    assert b"Aadukalam" in response.data


def test_get_all_courts(client):
    response = client.get("/api/courts")

    assert response.status_code == 200
    assert response.json["count"] > 0
    assert len(response.json["courts"]) == response.json["count"]


def test_get_single_court(client):
    response = client.get("/api/courts/1")

    assert response.status_code == 200
    assert response.json["id"] == 1
    assert "name" in response.json
    assert "price_per_hour" in response.json


def test_invalid_court(client):
    response = client.get("/api/courts/99999")

    assert response.status_code == 404
    assert response.json["error"] == "Court not found"


def test_filter_courts_by_sport(client):
    response = client.get("/api/courts?sport=cricket")

    assert response.status_code == 200

    for court in response.json["courts"]:
        assert court["sport"].lower() == "cricket"


def test_slots_api(client):
    response = client.get(
        "/api/courts/1/slots?date=2026-12-16"
    )

    assert response.status_code == 200
    assert "slots" in response.json
    assert len(response.json["slots"]) > 0


def test_invalid_court_slots(client):
    response = client.get(
        "/api/courts/99999/slots?date=2026-12-16"
    )

    assert response.status_code == 404

# Authentication API Tests

def test_user_registration(client):
    response = client.post(
        "/api/auth/register",
        json={
            "name": "Test User",
            "email": "testuser@example.com",
            "password": "Test12345"
        }
    )

    assert response.status_code == 201
    assert response.json["user"]["email"] == "testuser@example.com"
    assert response.json["user"]["role"] == "customer"


def test_duplicate_registration(client):
    user = {
        "name": "Test User",
        "email": "duplicate@example.com",
        "password": "Test12345"
    }

    client.post("/api/auth/register", json=user)
    response = client.post("/api/auth/register", json=user)

    assert response.status_code == 409
    assert response.json["error"] == "Email already registered"


def test_user_login(client):
    response = client.post(
        "/api/auth/login",
        json={
            "email": "arun@example.com",
            "password": "Arun@2026"
        }
    )

    assert response.status_code == 200
    assert response.json["user"]["email"] == "arun@example.com"


def test_invalid_login(client):
    response = client.post(
        "/api/auth/login",
        json={
            "email": "arun@example.com",
            "password": "WrongPassword123"
        }
    )

    assert response.status_code == 401
    assert response.json["error"] == "Invalid email or password"


def test_current_user_and_logout(client):
    login_response = client.post(
        "/api/auth/login",
        json={
            "email": "arun@example.com",
            "password": "Arun@2026"
        }
    )

    assert login_response.status_code == 200

    me_response = client.get("/api/auth/me")

    assert me_response.status_code == 200
    assert me_response.json["user"]["email"] == "arun@example.com"

    logout_response = client.post("/api/auth/logout")

    assert logout_response.status_code == 200

    me_after_logout = client.get("/api/auth/me")

    assert me_after_logout.status_code == 401
