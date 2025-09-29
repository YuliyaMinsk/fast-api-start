"""
Задание 3+: Расширенная валидация данных с помощью Field и валидаторов
----------------------------------------------------------------------
Модифицируй модель книги, добавив более строгую и контекстную валидацию:

- pages: int — должно быть строго больше 0 и не превышать 10 000
- title: str — не длиннее 100 символов и должно начинаться с заглавной буквы
- genre: str | None — не длиннее 30 символов и может быть только из заранее заданного списка жанров
- author: str — должен состоять как минимум из двух слов (имя и фамилия)
- in_stock: bool — должен быть строгим булевым значением (StrictBool)

Дополнительные правила:
- Если genre = "Children", то pages не может быть больше 200.
- Если pages > 500, то in_stock должно быть True.

Подсказка: используй pydantic.Field для базовых ограничений, а для дополнительных правил — валидаторы (field_validator или model_validator).
Проверь, что при неверных данных API возвращает ошибку 422 с пояснением.
"""

from typing import Optional
from fastapi import FastAPI, status
from pydantic import BaseModel, StrictBool, Field, field_validator, model_validator
from datetime import datetime, timezone
from enum import StrEnum

app = FastAPI(title="FastAPI Start - Tasks")

class BookGenre(StrEnum):
    FICTION = "Fiction"
    NON_FICTION = "Non-fiction"
    FANTASY = "Fantasy"
    SCIENCE_FICTION = "Science fiction"
    MYSTERY = "Mystery"
    THRILLER = "Thriller"
    ROMANCE = "Romance"
    HISTORICAL = "Historical"
    BIOGRAPHY = "Biography"
    POETRY = "Poetry"
    CHILDREN = "Children"

class BookCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=100, pattern=r'^[A-ZА-Я]', description="Название книги")
    author: str = Field(..., min_length=1, max_length=100, description="Автор книги")
    pages: int = Field(..., gt=0, le=10000, description="Количество страниц (> 0)")
    genre: Optional[BookGenre] = Field(default=None, description="Жанр книги")
    in_stock: StrictBool = Field(default=True, description="В наличии")

    @field_validator("author")
    @classmethod
    def validate_author(cls, value: str) -> str:
        if len(value.split()) < 2:
            raise ValueError("Автор должен состоять как минимум из двух слов")
        return value

    @field_validator("title", "author", mode="before")
    @classmethod
    def strip_spaces(cls, value: str) -> str:
        return value.strip() if isinstance(value, str) else value

    @model_validator(mode="after")
    def validate_business_rules(self) -> "BookCreate":
        if self.genre == BookGenre.CHILDREN and self.pages > 200:
            raise ValueError("Детские книги не могут быть больше 200 страниц")
        if self.pages > 500 and not self.in_stock:
            raise ValueError("Толстые книги должны быть в наличии")
        return self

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
