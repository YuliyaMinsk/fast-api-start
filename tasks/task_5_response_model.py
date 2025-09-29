"""
Задание 5 PRO: Модели запроса и ответа + фильтрация данных
----------------------------------------------------------
Создай две модели:

- BookCreate — для запроса
- BookResponse — для ответа (все поля + id и created_at)

Добавь хранилище книг в памяти. Каждая новая книга должна получать уникальный автоинкрементный id.

Реализуй 3 эндпоинта:
- POST /books/ — создаёт книгу
- GET /books/ — возвращает список всех книг
- GET /books/search?author=...&min_pages=... — возвращает отфильтрованные книги по автору и количеству страниц

Пример фильтрации:
GET /books/search?author=Goodfellow&min_pages=500
→ вернёт все книги автора Goodfellow с количеством страниц больше 500
"""

from typing import List
from fastapi import FastAPI, Query, status
from pydantic import BaseModel, Field
from datetime import datetime, timezone
from itertools import count

app = FastAPI(title="FastAPI Start - Tasks")

BOOKS: List["BookRead"] = []
id_seq = count(1)


class BookCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=100, description="Название книги")
    author: str = Field(..., min_length=1, max_length=100, description="Автор книги")
    pages: int = Field(..., gt=0, le=1000, description="Количество страниц (> 0)")

    # пример для Swagger
    model_config = {
        "json_schema_extra": {
            "example": {"title": "Dune", "author": "Frank Herbert", "pages": 412}
        }
    }

class BookRead(BookCreate):
    id: int
    created_at: datetime

@app.post(
    "/books/",
    response_model=BookRead,
    status_code=status.HTTP_201_CREATED,
    summary="Создать книгу",
    description="Принимает JSON с полями title, author, pages и возвращает его обратно.",
    tags=["books"],  # группировка в Swagger
)
def create_book(book: BookCreate) -> BookRead:
    created_book = BookRead(
        id=next(id_seq),
        title=book.title,
        author=book.author,
        pages=book.pages,
        created_at=datetime.now(timezone.utc),
    )
    BOOKS.append(created_book)
    return created_book

@app.get(
    "/books/",
    response_model=list[BookRead],
    status_code=status.HTTP_200_OK,
    summary="Получить все книги",
    description="Возвращает список всех книг.",
    tags=["books"],  # группировка в Swagger
)
def get_books() -> list[BookRead]:
    return BOOKS

@app.get(
    "/books/search",
    response_model=list[BookRead],
    status_code=status.HTTP_200_OK,
    summary="Поиск книг",
    description="Возвращает список книг, отфильтрованных по автору и минимальному количеству страниц.",
    tags=["books"],  # группировка в Swagger
)
def search_books(
    author_substring: str | None = Query(default=None, description="Подстрока в имени автора"),
    minimum_pages: int | None = Query(default=None, ge=0, description="Минимальное количество страниц"),
) -> list[BookRead]:
    filtered_books = BOOKS

    if author_substring is not None:
        normalized_author_substring = author_substring.strip().lower()
        filtered_books = [
            book
            for book in filtered_books
            if normalized_author_substring in book.author.lower()
        ]

    if minimum_pages is not None:
        filtered_books = [
            book
            for book in filtered_books
            if book.pages >= minimum_pages
        ]

    return filtered_books