# Restaurant Booking API  

Бэкенд бронирования столов: регистрация/вход по JWT, свободные столы по дате и слоту, создание и отмена бронирований. FastAPI, PostgreSQL (async), Alembic, Celery + Redis. БД и Redis — через Docker.

Нужно: Python 3.11+, Docker.  `.env` из `.env.example`, порт БД 5434, прописать REDIS_URL и JWT_SECRET_KEY.

Запуск:
- `docker compose up -d db redis`
- `pip install -r requirements.txt`
- `alembic upgrade head`
- `python3 -m app.scripts.seed_tables`
- `uvicorn app.main:app --host 0.0.0.0 --port 8001`

Доки:  http://localhost:8001/docs  
Опционально воркер: `celery -A app.core.celery_app worker --loglevel=info`

---

Запросы (база http://localhost:8001, везде где нужна авторизация — заголовок `Authorization: Bearer <access_token>`).

**Регистрация**  
POST `/auth/register`  
 Body:
```json
{"email":"demo@example.com","password":"password123","phone_number":"+79001234567","full_name":"Демо"}
```
В ответе `access_token` — его подставлять в Bearer.

**Вход**   
POST `/auth/login`  
Body: `{"email":"...","password":"..."}`

**Свободные столы**  
GET `/tables/available?date=2026-03-20&time=14:00`  
 Слоты 12:00, 14:00, 16:00, 18:00, 20:00. Дата не в прошлом.

**Создать бронь**  
POST `/bookings/`  
Body: `{"table_id":"<id>","date":"2026-03-20","time":"14:00"}`

**Мои брони**  
GET `/bookings/my`

**Изменить бронь**  
PATCH `/bookings/{id}`  
Body: `{"date":"2026-03-20","time":"18:00"}`

**Отменить бронь**  
DELETE `/bookings/{id}`  
Не позднее чем за час до времени брони. Ошибки на русском.

---

Всё в Docker:  `cp .env.example .env`, `docker compose up -d --build`, потом `docker compose exec app python3 -m app.scripts.seed_tables`.

Тесты: `pytest tests/ -v`. Миграции:  `alembic upgrade head`, новая: `alembic revision --autogenerate -m "описание"`.
