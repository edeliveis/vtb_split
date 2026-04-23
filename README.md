# vtb_split

VTB Split prototype with frontend pages and FastAPI backend API.

## Local run

1. Create and activate a virtual environment.
2. Install dependencies:
   `pip install -r auth/requirements.txt`
3. Start auth microservice:
   `uvicorn auth.app:app --host 0.0.0.0 --port 8000`

## API

- `GET /api/status` - health endpoint.
- `POST /api/send-code` - create or update SMS code for phone.
- `POST /api/verify-code` - check SMS code and return user status.

## Nginx layout

- Frontend static files are stored in `frontend/`.
- Nginx config is stored in `nginx/nginx.conf`.
- Requests to `/api/` are proxied from Nginx to FastAPI (`api:8000`).

## Docker compose

1. Copy `.env.example` to `.env` and set values.
2. Start services:
   `docker compose up -d --build`
3. Open `http://localhost`.

Services:
- `nginx` - serves frontend and proxies `/api/`.
- `api` - FastAPI auth microservice from `auth/app.py`.
- `mysql` - database with bootstrap table from `mysql/init.sql`.
