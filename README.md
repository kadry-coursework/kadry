# Кадры

Курсовой проект. Бэкенд использует Python 3.13, Django 5.2 и PostgreSQL 17.

## Локальный запуск

Скопируйте `.env.example` в `.env` и заполните `DJANGO_SECRET_KEY` случайной секретной строкой, а `POSTGRES_PASSWORD` паролем локальной базы.

Запустите Docker и выполните из корня репозитория:

```sh
docker compose up --build -d
docker compose exec web python manage.py check
```

Эндпоинт http://127.0.0.1:8000/health/ возвращает HTTP 200, когда Django может подключиться к PostgreSQL, и HTTP 503 при недоступности базы. PostgreSQL хранит данные в томе `postgres_data`.

Первые миграции появятся вместе с пользовательской моделью. До этого для проверки подключения достаточно `/health/`.
