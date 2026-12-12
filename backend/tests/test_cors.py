
def test_allowed_frontend_origin(client):
    response = client.get(
        "/",
        headers={"Origin": "http://localhost:5173"}
    )

    assert response.status_code == 200
    assert response.headers.get(
        "access-control-allow-origin"
    ) == "http://localhost:5173"


def test_cors_preflight_request(client):
    response = client.options(
        "/api/events",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers":
                "authorization,content-type"
        }
    )

    assert response.status_code == 200

    assert response.headers.get(
        "access-control-allow-origin"
    ) == "http://localhost:5173"

    assert "POST" in response.headers[
        "access-control-allow-methods"
    ]

    allowed_headers = response.headers[
        "access-control-allow-headers"
    ].lower()

    assert "authorization" in allowed_headers
    assert "content-type" in allowed_headers


def test_untrusted_origin_is_not_allowed(client):
    response = client.get(
        "/",
        headers={
            "Origin": "https://untrusted.example.com"
        }
    )

    assert "access-control-allow-origin" not in response.headers


def test_untrusted_preflight_is_rejected(client):
    response = client.options(
        "/api/events",
        headers={
            "Origin": "https://untrusted.example.com",
            "Access-Control-Request-Method": "POST"
        }
    )

    assert response.status_code == 400
    assert "access-control-allow-origin" not in response.headers
