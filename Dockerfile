FROM python:3.12-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

COPY auth/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY auth/app.py ./app.py

CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
