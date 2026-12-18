FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY services/platform-api/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

COPY services/platform-api/app /app/app
COPY services/platform-api/migrations /app/services/platform-api/migrations
COPY services/platform-api/alembic.ini /app/services/platform-api/alembic.ini
COPY packages/contracts/schemas /app/packages/contracts/schemas

RUN useradd --create-home --uid 10001 appuser \
    && chown -R appuser:appuser /app

USER appuser

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
