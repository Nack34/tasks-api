def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_register_returns_user_without_password(client):
    response = client.post(
        "/auth/register", json={"email": "Ana@Example.com", "password": "s3cret-pass"}
    )
    assert response.status_code == 201
    body = response.json()
    assert body["email"] == "ana@example.com"  # normalized to lowercase
    assert "password" not in body and "hashed_password" not in body


def test_register_duplicate_email_conflicts(client):
    payload = {"email": "ana@example.com", "password": "s3cret-pass"}
    client.post("/auth/register", json=payload)
    response = client.post("/auth/register", json=payload)
    assert response.status_code == 409


def test_register_rejects_short_password(client):
    response = client.post("/auth/register", json={"email": "ana@example.com", "password": "123"})
    assert response.status_code == 422


def test_login_and_me(client, auth_headers):
    response = client.get("/auth/me", headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["email"] == "ana@example.com"


def test_login_wrong_password(client):
    client.post("/auth/register", json={"email": "ana@example.com", "password": "s3cret-pass"})
    response = client.post(
        "/auth/login", data={"username": "ana@example.com", "password": "wrong-pass"}
    )
    assert response.status_code == 401


def test_protected_route_requires_token(client):
    assert client.get("/tasks").status_code == 401


def test_invalid_token_is_rejected(client):
    response = client.get("/tasks", headers={"Authorization": "Bearer not-a-real-token"})
    assert response.status_code == 401
