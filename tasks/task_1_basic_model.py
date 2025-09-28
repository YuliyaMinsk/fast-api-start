"""
Задание 1: Базовая Pydantic-модель
---------------------------------
Создай эндпоинт POST /books/, который принимает JSON:
- title: str
- author: str
- pages: int
И возвращает эти данные обратно.
"""

from fastapi import FastAPI, status
from pydantic import BaseModel, Field

app = FastAPI(title="FastAPI Start - Tasks")

class Book(BaseModel):
  title: str = Field(..., min_length=1, max_length=100, description="Название книги")
  author: str = Field(..., min_length=1, max_length=100, description="Автор книги")
  pages: int = Field(..., gt=0, le=1000, description="Количество страниц (> 0)")

  # пример для Swagger
  model_config = {
    "json_schema_extra": {
      "example": {
        "title": "Dune",
        "author": "Frank Herbert",
        "pages": 412
      }
    }
  }

@app.post(
  "/books/",
  response_model=Book,
  status_code=status.HTTP_201_CREATED,
  summary="Создать книгу",
  description="Принимает JSON с полями title, author, pages и возвращает его обратно." 
)
def create_book(book: Book) -> Book:
  return book
