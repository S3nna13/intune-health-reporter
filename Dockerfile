FROM python:3.11-slim

RUN groupadd -r appuser && useradd -r -g appuser appuser

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY reporter/ ./reporter/
COPY templates/ ./templates/

USER appuser

ENTRYPOINT ["python", "-m", "reporter"]
