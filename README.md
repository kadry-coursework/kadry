# Кадры

Курсовой проект. Бэкенд использует Python 3.13, Django 5.2 и PostgreSQL 17.

## Локальный запуск

Скопируйте `.env.example` в `.env` и заполните `DJANGO_SECRET_KEY` случайной секретной строкой, а `POSTGRES_PASSWORD` паролем локальной базы.

Запустите Docker и выполните из корня репозитория:

```sh
docker compose up --build -d
docker compose exec web python manage.py check
docker compose exec web python manage.py migrate
docker compose exec web python manage.py createsuperuser
```

Эндпоинт http://127.0.0.1:8000/health/ возвращает HTTP 200, когда Django может подключиться к PostgreSQL, и HTTP 503 при недоступности базы. PostgreSQL хранит данные в томе `postgres_data`.

После миграций откройте http://127.0.0.1:8000/admin/ и войдите по email и паролю администратора. Команда `createsuperuser` запрашивает email, публичный никнейм и пароль.

## Проверка интерфейса

После запуска откройте http://127.0.0.1:8000/. Доступны главная, задания,
каталог креаторов и формы пользователя. Регистрация на /register/ создаёт аккаунт в PostgreSQL. Войти можно
по email и паролю на /login/, выйти — кнопкой в меню.
Креатор может сохранить профиль и управлять услугами на /profile/.
Публичный каталог /creators/ выводит профили и активные услуги из PostgreSQL.
Страницы заданий и сделок пока показывают демонстрационные данные.

.env.example хранится в Git как образец. Фактический .env содержит локальные
секреты и игнорируется Git.

## Render

Для облачного запуска планируются Django Web Service и отдельная база
Render PostgreSQL. Миграции создадут таблицы в облачной базе. Локальный том
Docker и его записи не переносятся автоматически. Настройка Render будет
добавлена отдельным блоком.
