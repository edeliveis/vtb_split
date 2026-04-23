import os
from datetime import datetime, timedelta

import mysql.connector
from fastapi import FastAPI, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from mysql.connector import Error


def get_cors_origins():
    raw_origins = os.getenv("CORS_ORIGINS", "*")
    if raw_origins.strip() == "*":
        return ["*"]
    return [origin.strip() for origin in raw_origins.split(",") if origin.strip()]


def get_db_config():
    return {
        "host": os.getenv("MYSQL_HOST", "mysql"),
        "port": int(os.getenv("MYSQL_PORT", "3306")),
        "database": os.getenv("MYSQL_DATABASE", "vtb_split"),
        "user": os.getenv("MYSQL_USER", "vtb_user"),
        "password": os.getenv("MYSQL_PASSWORD", "vtb_password"),
    }


def clean_phone(phone: str) -> str:
    return phone.replace(" ", "").replace("-", "").replace("(", "").replace(")", "")


def get_db():
    try:
        return mysql.connector.connect(**get_db_config())
    except Error as exc:
        print(f"DB error: {exc}")
        return None


app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=get_cors_origins(),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/status")
async def status():
    return JSONResponse({"status": "ok"})


@app.post("/api/send-code")
async def send_code(phone: str = Form(...)):
    conn = get_db()
    if not conn:
        return JSONResponse({"error": "Нет связи с БД"}, status_code=500)

    normalized_phone = clean_phone(phone)
    code = "000000"
    expires = datetime.now() + timedelta(minutes=5)
    cursor = conn.cursor()

    try:
        cursor.execute(
            """
            INSERT INTO vtb (phone, status, name, sms_code, sms_expires)
            VALUES (%s, 'no_pai', 'Новый пользователь', %s, %s)
            ON DUPLICATE KEY UPDATE sms_code=%s, sms_expires=%s
            """,
            (normalized_phone, code, expires, code, expires),
        )
        conn.commit()
        return JSONResponse({"success": True})
    except Error as exc:
        return JSONResponse({"error": str(exc)}, status_code=500)
    finally:
        cursor.close()
        conn.close()


@app.post("/api/verify-code")
async def verify_code(phone: str = Form(...), code: str = Form(...)):
    conn = get_db()
    if not conn:
        return JSONResponse({"error": "Нет связи с БД"}, status_code=500)

    normalized_phone = clean_phone(phone)
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT id, status FROM vtb
            WHERE phone = %s AND sms_code = %s AND sms_expires > NOW()
            """,
            (normalized_phone, code),
        )
        user = cursor.fetchone()
    finally:
        cursor.close()
        conn.close()

    if user:
        return JSONResponse({"success": True, "status": user["status"], "id": user["id"]})

    return JSONResponse({"success": False, "error": "Неверный код"})
