"""
Задание 5: Отдельные модели для запроса и ответа
------------------------------------------------
Создай две модели:
- BookCreate — для запроса с полями title, author, pages
- BookResponse — для ответа: все поля из BookCreate + поле id: int

Эндпоинт POST /books/ должен принимать BookCreate, а возвращать BookResponse.
ID можно задавать статически (например, 1) для упрощения.

Пример запроса:
{
  "title": "Deep Learning",
  "author": "Ian Goodfellow",
  "pages": 775
}

Пример ответа:
{
  "id": 1,
  "title": "Deep Learning",
  "author": "Ian Goodfellow",
  "pages": 775
}
"""
