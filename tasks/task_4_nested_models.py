"""
Задание 4: Вложенные модели
---------------------------
Создай отдельную модель Publisher с полями:
- name: str
- country: str

Добавь это поле как publisher внутрь модели Book.
Теперь эндпоинт POST /books/ должен принимать вложенный объект издателя вместе с данными книги.

Пример запроса:
{
  "title": "Clean Code",
  "author": "Robert C. Martin",
  "pages": 464,
  "publisher": {
    "name": "Prentice Hall",
    "country": "USA"
  }
}

Ответ должен полностью повторять полученные данные.
"""

from fastapi import FastAPI, status
from pydantic import BaseModel, StrictBool, Field
from datetime import datetime, timezone

app = FastAPI(title="FastAPI Start - Nested Models")


class Publisher(BaseModel):
    name: str = Field(..., min_length=1, max_length=100, description="Название издательства")
    country: str = Field(..., min_length=1, max_length=30, description="Страна издателя")

class BookCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=100, description="Название книги")
    author: str = Field(..., min_length=1, max_length=100, description="Автор книги")
    pages: int = Field(..., gt=0, le=10000, description="Количество страниц (> 0)")
    publisher: Publisher

    # пример для Swagger
    model_config = {
        "extra": "forbid", # запретить лишние поля
        "json_schema_extra": {
            "example": {
                "title": "Clean Code",
                "author": "Robert C. Martin",
                "pages": 464,
                "publisher": {
                    "name": "Prentice Hall",
                    "country": "USA"
                }
            }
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
    description="Принимает JSON с полями title, author, pages, publisher и возвращает его обратно.",
    tags=["books"],  # группировка в Swagger
)
def create_book(book: BookCreate) -> BookRead:
    created_book = BookRead(
        id=1,
        created_at=datetime.now(timezone.utc),
        # или можно использовать **book.model_dump()
        title=book.title,
        author=book.author,
        pages=book.pages,
        publisher=book.publisher,
    )
    return created_book
