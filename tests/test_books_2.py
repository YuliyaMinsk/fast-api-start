import pytest
import httpx
from httpx import ASGITransport    # асинхронный клиент умеет работать прямо с ASGI-приложением без запуска uvicorn
from tasks.task_2_optional_fields import app

@pytest.mark.anyio
async def test_create_book_success():
    transport = ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post(
            "/books/",
            json = {
                "title": "To Kill a Mockingbird",
                "author": "Harper Lee",
                "pages": 336,
                "genre": "Classic fiction",
                "in_stock": False
            }
        )
    assert response.status_code == 201
    payload = response.json()
    assert payload["title"] == "To Kill a Mockingbird"
    assert payload["author"] == "Harper Lee"
    assert payload["pages"] == 336
    assert payload["genre"] == "Classic fiction"
    assert payload["in_stock"] == False
    assert isinstance(payload["id"], int)
    assert "created_at" in payload


@pytest.mark.anyio
async def test_create_book_default_values():
    transport = ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post(
            "/books/",
            json = {
                "title": "The Hobbit",
                "author": "J.R.R. Tolkien",
                "pages": 310
            }
        )
    assert response.status_code == 201
    payload = response.json()
    assert payload["genre"] == None
    assert payload["in_stock"] == True

@pytest.mark.anyio
async def test_create_book_without_title():
    transport = ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post(
            "/books/",
            json = {
                "author": "George Orwell",
                "pages": 328,
            }
        )
    assert response.status_code == 422
    # Проверка, что в ошибке подсвечено поле pages
    detail = response.json()["detail"]
    assert any(error["loc"][-1] == "title" for error in detail)

@pytest.mark.anyio
async def test_create_book_without_author():
    transport = ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post(
            "/books/",
            json = {
                "title": "1984",
                "pages": 328,
            }
        )
    assert response.status_code == 422
    detail = response.json()["detail"]
    assert any(error["loc"][-1] == "author" for error in detail)

@pytest.mark.anyio
async def test_create_book_without_pages():
    transport = ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post(
            "/books/",
            json = {
                "title": "1984",
                "author": "George Orwell",
            }
        )
    assert response.status_code == 422
    detail = response.json()["detail"]
    assert any(error["loc"][-1] == "pages" for error in detail)

@pytest.mark.anyio
async def test_create_book_with_empty_title():
    transport = ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post(
            "/books/",
            json = {
                "title": "",
                "author": "George Orwell",
                "pages": 328,
            }
        )
    assert response.status_code == 422
    detail = response.json()["detail"]
    assert any(error["loc"][-1] == "title" for error in detail)

@pytest.mark.anyio
async def test_create_book_with_empty_author():
    transport = ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post(
            "/books/",
            json = {
                "title": "1984",
                "author": "",
                "pages": 328,
            }
        )
    assert response.status_code == 422
    detail = response.json()["detail"]
    assert any(error["loc"][-1] == "author" for error in detail)

@pytest.mark.anyio
async def test_create_book_validation_pages_must_be_gt_0():
    transport = ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post(
            "/books/",
            json = {
                "title": "1984",
                "author": "George Orwell",
                "pages": 0,
            }
        )    
    assert response.status_code == 422
    detail = response.json()["detail"]
    assert any(error["loc"][-1] == "pages" for error in detail) 

@pytest.mark.anyio
async def test_create_book_validation_title_too_long():
    too_long_title = "A"*101 # max_length=100
    transport = ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post(
            "/books/",
            json={"title": too_long_title, "author": "Y", "pages": 10},
        )
    assert response.status_code == 422
    detail = response.json()["detail"]
    assert any(error["loc"][-1] == "title" for error in detail)

@pytest.mark.anyio
async def test_create_book_validation_author_too_long():
    too_long_author = "A"*101 # max_length=100
    transport = ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post(
            "/books/",
            json={"title": "X", "author": too_long_author, "pages": 10},
        )
    assert response.status_code == 422
    detail = response.json()["detail"]
    assert any(error["loc"][-1] == "author" for error in detail)

@pytest.mark.anyio
async def test_create_book_validation_pages_must_be_le_10000():
    pages = 10001 # le=10000
    transport = ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post(
            "/books/",
            json={"title": "X", "author": "Y", "pages": pages},
        )
    assert response.status_code == 422
    detail = response.json()["detail"]
    assert any(error["loc"][-1] == "pages" for error in detail)

@pytest.mark.anyio
async def test_create_book_validation_genre_too_long():
    too_long_genre = "A"*101 # max_length=100
    transport = ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post(
            "/books/",
            json={"title": "X", "author": "Y", "pages": 10, "genre": too_long_genre},
        )
    assert response.status_code == 422
    detail = response.json()["detail"]
    assert any(error["loc"][-1] == "genre" for error in detail)

@pytest.mark.anyio
async def test_create_book_validation_pages_is_string():
    transport = ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post(
            "/books/",
            json={"title": "X", "author": "Y", "pages": "ten"},
        )
    assert response.status_code == 422
    detail = response.json()["detail"]
    assert any(error["loc"][-1] == "pages" for error in detail)

@pytest.mark.anyio
async def test_create_book_validation_in_stock_is_string():
    transport = ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post(
            "/books/",
            json={"title": "X", "author": "Y", "pages": 10, "in_stock": "no"},
        )
    assert response.status_code == 422
    detail = response.json()["detail"]
    assert any(error["loc"][-1] == "in_stock" for error in detail)

@pytest.mark.anyio
async def test_create_book_validation_genre_is_number():
    transport = ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post(
            "/books/",
            json={"title": "X", "author": "Y", "pages": 10, "genre": 123},
        )
    assert response.status_code == 422
    detail = response.json()["detail"]
    assert any(error["loc"][-1] == "genre" for error in detail)
