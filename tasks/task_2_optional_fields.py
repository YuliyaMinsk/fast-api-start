"""
Задание 2: Необязательные поля и значения по умолчанию
------------------------------------------------------
Создай эндпоинт POST /books/, который принимает JSON с книгой:

- title: str — обязательное поле
- author: str — обязательное поле
- pages: int — обязательное поле
- genre: str | None — необязательное поле (по умолчанию None)
- in_stock: bool — необязательное поле (по умолчанию True)

Если клиент не передаёт genre или in_stock — они должны подставляться автоматически.
Эндпоинт возвращает полученные данные обратно в JSON.
"""

from fastapi import FastAPI, status
from pydantic import BaseModel, StrictBool, Field
from datetime import datetime, timezone

app = FastAPI(title="FastAPI Start - Tasks")


class BookCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=100, description="Название книги")
    author: str = Field(..., min_length=1, max_length=100, description="Автор книги")
    pages: int = Field(..., gt=0, le=10000, description="Количество страниц (> 0)")
    genre: str | None = Field(
        default=None, min_length=1, max_length=100, description="Жанр книги"
    )
    in_stock: StrictBool = Field(default=True, description="В наличии")

    # пример для Swagger
    model_config = {
        "json_schema_extra": {
            "example": {
                "title": "Dune",
                "author": "Frank Herbert",
                "pages": 412,
                "genre": "Science fiction",
                "in_stock": True,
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
    description="Принимает JSON с полями title, author, pages, genre, in_stock и возвращает его обратно.",
    tags=["books"],  # группировка в Swagger
)
def create_book(book: BookCreate) -> BookRead:
    created_book = BookRead(
        id=1,
        title=book.title,
        author=book.author,
        pages=book.pages,
        genre=book.genre,
        in_stock=book.in_stock,
        created_at=datetime.now(timezone.utc),
    )
    return created_book
