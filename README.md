# FastAPI WebApp

> Учебное веб-приложение на FastAPI: CRUD предметов, загрузка изображений и счётчик посещений на Redis.
>
> Educational FastAPI app: item CRUD, PNG/JPG uploads and a Redis-backed visit counter.

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.166-009688?style=flat-square&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![SQLite](https://img.shields.io/badge/SQLite-003B57?style=flat-square&logo=sqlite&logoColor=white)](https://www.sqlite.org/)
[![Redis](https://img.shields.io/badge/Redis-DC382D?style=flat-square&logo=redis&logoColor=white)](https://redis.io/)
[![CI](https://github.com/isqra/FastAPI/actions/workflows/ci.yml/badge.svg)](https://github.com/isqra/FastAPI/actions/workflows/ci.yml)

## About / О проекте

A small FastAPI application built to practice backend development: server-side rendering with Jinja2, SQLAlchemy models, a REST CRUD API, file uploads with validation and an optional Redis visit counter.

Небольшое приложение для практики backend-разработки на FastAPI: серверный рендеринг через Jinja2, модели SQLAlchemy, REST CRUD, загрузка файлов с проверкой типа и необязательный счётчик посещений на Redis.

## Features / Возможности

- **CRUD для предметов** — создание, чтение, обновление и удаление через REST API.
- **Веб-интерфейс** — главная страница на Jinja2 со списком предметов и статусом Redis.
- **Загрузка изображений** — multiple upload, разрешены только PNG/JPG, файлы сохраняются с UUID-именами.
- **Счётчик посещений** — Redis инкрементирует счётчик при открытии главной страницы.
- **Graceful degradation** — приложение работает и без Redis: статус `disconnected`, счётчик `0`.
- **Swagger UI** — автоматическая документация на `/docs`.

## Tech stack / Стек

| Layer | Technology |
| --- | --- |
| Language | Python 3.10+ |
| Framework | FastAPI |
| ORM / DB | SQLAlchemy 2, SQLite |
| Templates | Jinja2 |
| Cache / stats | Redis |
| Server | Uvicorn |

## Project structure / Структура

```text
.
├── main.py                 # FastAPI app, models, CRUD and upload routes
├── services/
│   └── redis_stats.py      # Redis connection and visit counter
├── templates/
│   └── index.html          # Jinja2 page
├── static/
│   └── styles.css
├── requirements.txt
└── .github/workflows/ci.yml
```

## Quick start / Быстрый старт

### 1. Clone and install / Клонирование и зависимости

```bash
git clone https://github.com/isqra/FastAPI.git
cd FastAPI

python -m venv .venv

# Windows
.venv\Scripts\activate

# Linux / macOS
source .venv/bin/activate

pip install -r requirements.txt
```

### 2. Start Redis (optional) / Запуск Redis (необязательно)

Счётчик посещений работает только с Redis. Без него приложение всё равно запустится.

```bash
docker run -d --name redis-local -p 6379:6379 redis
```

### 3. Run / Запуск

```bash
uvicorn main:app --reload
```

| URL | Description |
| --- | --- |
| <http://127.0.0.1:8000> | Web UI |
| <http://127.0.0.1:8000/docs> | Swagger UI |
| <http://127.0.0.1:8000/redoc> | ReDoc |

SQLite-база `test.db` создаётся автоматически при первом запуске.

## API

| Method | Endpoint | Description |
| --- | --- | --- |
| `GET` | `/` | HTML-страница со списком предметов |
| `POST` | `/items/` | Создать предмет |
| `GET` | `/items/?skip=0&limit=100` | Список предметов с пагинацией |
| `GET` | `/items/{item_id}` | Получить предмет по ID |
| `PUT` | `/items/{item_id}` | Обновить предмет |
| `DELETE` | `/items/{item_id}` | Удалить предмет |
| `POST` | `/upload/` | Загрузить одно или несколько PNG/JPG (поле `files`) |
| `POST` | `/stats/visit` | Увеличить счётчик посещений |
| `GET` | `/stats/visits` | Получить текущий счётчик |

Пример создания предмета:

```bash
curl -X POST http://127.0.0.1:8000/items/ \
  -H "Content-Type: application/json" \
  -d '{"name": "Ноутбук", "description": "Рабочий"}'
```

## Configuration / Настройка

- **SQLite** — путь задан в `main.py` (`sqlite:///./test.db`).
- **Redis** — `localhost:6379`, база `0`, задаётся в `services/redis_stats.py`.
- **Uploads** — папка `uploads/` создаётся автоматически, файлы в git не попадают.

## Known limitations / Ограничения

Проект учебный, поэтому в нём сознательно нет production-обвязки:

- нет аутентификации и авторизации;
- нет ограничения размера загружаемых файлов и очистки `uploads/`;
- SQLite и локальный Redis подходят только для локального запуска;
- `@app.on_event("startup")` — устаревший API FastAPI (заменяется на `lifespan`);
- тестов пока нет, CI проверяет только синтаксис.

## License / Лицензия

[MIT](LICENSE) © 2026 jcode (isqra)
