# FastAPI Start

Учебный проект для практики FastAPI и Pydantic.
Каждое задание находится в отдельном файле внутри папки tasks/.


## Запуск окружения

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Установить зависимости в чистом окружении (один раз):

```bash
pip install -r requirements.txt
```


## Запуск файла на исполнение

```bash
uvicorn tasks.task_1_basic_model:app --reload
```
* tasks.task_1_basic_model — путь к файлу с заданием
* app — экземпляр FastAPI() внутри файла
- --reload — автоматический перезапуск сервера при изменении кода

Открыть документацию API:
👉 http://127.0.0.1:8000/docs


## Запуск тестов

```bash
pytest -q
```


## Выход из окружения

```bash
deactivate
```