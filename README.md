# Riot Stats Backend

Backend-сервис для сбора и агрегации статистики игроков из Riot API.

Сервис получает данные о матчах, сохраняет их в PostgreSQL и отдаёт наружу через FastAPI.

Стек:

* FastAPI
* SQLAlchemy 2.x (async)
* PostgreSQL
* Alembic
* httpx
* Docker

---

## Возможности

* поиск игрока по Riot ID
* получение профиля и ranked-данных
* загрузка последних матчей
* агрегаты по чемпионам
* обновление игрока через admin endpoint
* сохранение raw Riot payload
* защита от дублей матчей
* обработка Riot rate limits

---

## Структура проекта

```text
app/
├── api/
├── core/
├── models/
├── repositories/
├── schemas/
├── services/
└── main.py
```

---

## Запуск проекта

### 1. Создать `.env`

```env
RIOT_API_KEY=your_riot_api_key
DATABASE_URL=postgresql+asyncpg://postgres:postgres@db:5432/riot_stats
```

Riot API key:
[https://developer.riotgames.com/](https://developer.riotgames.com/)

---

### 2. Запуск

```bash
docker compose up --build
```

После запуска:

* API: `http://localhost:8000`
* Swagger: `http://localhost:8000/docs`

---

## Основные эндпоинты

| Метод | Endpoint                     | Описание              |
| ----- | ---------------------------- | --------------------- |
| GET   | `/players/search`            | Поиск игрока          |
| GET   | `/players/{puuid}`           | Профиль игрока        |
| GET   | `/players/{puuid}/matches`   | Последние матчи       |
| GET   | `/players/{puuid}/champions` | Агрегаты по чемпионам |
| POST  | `/admin/sync/{puuid}`        | Обновление игрока     |
| GET   | `/healthz`                   | Проверка сервиса      |

---

## Особенности реализации

### PUUID как основной идентификатор

Riot ID может меняться, поэтому все связи внутри БД строятся через PUUID.

---

### Повторные запросы

Сервис не скачивает уже сохранённые матчи повторно.

Перед обращением к Riot API проверяется наличие данных локально.

---

### Хранение raw данных

Помимо нормализованных таблиц сохраняется raw JSON от Riot API.

Это упрощает:

* дебаг
* добавление новых полей
* защиту от изменений Riot API

---

### Обработка ошибок Riot API

Реализована обработка:

* `429` — retry через `Retry-After`
* `5xx` — retry с backoff
* `403` — fail-fast при невалидном ключе

---

## Тестовый игрок

```text
G2 SkewMond#3327
```

Регион:

```text
EUW
```

---

## Что можно улучшить

Если развивать проект дальше:

* background workers
* Redis для rate limiting
* кэширование
* pagination
* Prometheus/Grafana
* CI/CD
* тесты
