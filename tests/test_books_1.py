import pytest
import httpx
from httpx import (
    ASGITransport,
)  # асинхронный клиент умеет работать прямо с ASGI-приложением без запуска uvicorn
from tasks.task_1_basic_model import app


@pytest.mark.anyio
async def test_create_book_success():
    transport = ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post(
            "/books/",
            json={"title": "Dune", "author": "Frank Herbert", "pages": 412},
        )
    assert response.status_code == 201
    payload = response.json()
    assert payload["title"] == "Dune"
    assert payload["author"] == "Frank Herbert"
    assert payload["pages"] == 412
    assert isinstance(payload["id"], int)
    assert "created_at" in payload


@pytest.mark.anyio
async def test_create_book_validation_pages_must_be_gt_0():
    transport = ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post(
            "/books/",
            json={"title": "X", "author": "Y", "pages": 0},
        )
    assert response.status_code == 422
    # Проверка, что в ошибке подсвечено поле pages
    detail = response.json()["detail"]
    assert any(error["loc"][-1] == "pages" for error in detail)


@pytest.mark.anyio
async def test_create_book_validation_title_too_long():
    too_long_title = "A" * 101  # max_length=100
    transport = ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post(
            "/books/",
            json={"title": too_long_title, "author": "Y", "pages": 10},
        )
    assert response.status_code == 422
    detail = response.json()["detail"]
    assert any(error["loc"][-1] == "title" for error in detail)
