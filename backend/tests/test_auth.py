def test_register_new_user(client):
    res = client.post("/api/auth/register", json={"email": "new@example.com", "password": "pass123"})
    assert res.status_code == 201
    data = res.json()
    assert data["email"] == "new@example.com"
    assert "id" in data


def test_register_duplicate_email(client, registered_user):
    res = client.post("/api/auth/register", json={"email": registered_user["email"], "password": "other"})
    assert res.status_code == 409


def test_login_success(client, registered_user):
    res = client.post(
        "/api/auth/login",
        data={"username": registered_user["email"], "password": registered_user["password"]},
    )
    assert res.status_code == 200
    assert "access_token" in res.json()


def test_login_wrong_password(client, registered_user):
    res = client.post(
        "/api/auth/login",
        data={"username": registered_user["email"], "password": "wrongpassword"},
    )
    assert res.status_code == 401


def test_protected_route_no_token(client):
    res = client.get("/api/auth/me")
    assert res.status_code == 401


def test_me_with_valid_token(client, auth_headers):
    res = client.get("/api/auth/me", headers=auth_headers)
    assert res.status_code == 200
    assert res.json()["email"] == "test@example.com"
