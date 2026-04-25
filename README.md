# vtb_split

Прототип сервиса VTB Split с фронтенд-страницами и auth-микросервисом на FastAPI.

## Локальный запуск

1. Создайте и активируйте виртуальное окружение.
2. Установите зависимости:
   `pip install -r auth/requirements.txt`
3. Запустите auth-микросервис:
   `uvicorn auth.app:app --host 0.0.0.0 --port 8000`

## API

- `GET /api/status` - проверка доступности сервиса.
- `POST /api/send-code` - создать или обновить SMS-код для номера.
- `POST /api/verify-code` - проверить SMS-код и вернуть статус пользователя.

## Структура Nginx

- Статические файлы фронтенда находятся в `frontend/`.
- Конфиг Nginx находится в `nginx/nginx.conf`.
- Запросы на `/api/` проксируются из Nginx в FastAPI (`api:8000`).

## Docker Compose

1. Скопируйте `.env.example` в `.env` и заполните значения.
2. Запустите сервисы:
   `docker compose up -d --build`
3. Откройте `http://localhost`.

Сервисы:
- `nginx` - раздает фронтенд и проксирует `/api/`.
- `api` - FastAPI auth-микросервис из `auth/app.py`.
- `mysql` - база данных с инициализацией таблицы из `mysql/init.sql`.
