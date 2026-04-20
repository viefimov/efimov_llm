import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_auth_flow(client: AsyncClient) -> None:
    register_response = await client.post(
        "/auth/register",
        json={"email": "efimov@email.com", "password": "password123"},
    )
    assert register_response.status_code == 201

    login_response = await client.post(
        "/auth/login",
        data={"username": "efimov@email.com", "password": "password123"},
    )
    assert login_response.status_code == 200
    token = login_response.json()["access_token"]

    me_response = await client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me_response.status_code == 200
    assert me_response.json()["email"] == "efimov@email.com"


@pytest.mark.asyncio
async def test_duplicate_registration_returns_409(client: AsyncClient) -> None:
    payload = {"email": "efimov@email.com", "password": "password123"}
    await client.post("/auth/register", json=payload)
    response = await client.post("/auth/register", json=payload)

    assert response.status_code == 409


@pytest.mark.asyncio
async def test_login_with_wrong_password_returns_401(client: AsyncClient) -> None:
    await client.post(
        "/auth/register",
        json={"email": "efimov@email.com", "password": "password123"},
    )
    response = await client.post(
        "/auth/login",
        data={"username": "efimov@email.com", "password": "wrong-password"},
    )

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_me_requires_valid_token(client: AsyncClient) -> None:
    response_without_token = await client.get("/auth/me")
    response_with_invalid_token = await client.get(
        "/auth/me",
        headers={"Authorization": "Bearer invalid-token"},
    )

    assert response_without_token.status_code == 401
    assert response_with_invalid_token.status_code == 401
