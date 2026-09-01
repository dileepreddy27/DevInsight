FROM python:3.12-slim AS runtime
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY pyproject.toml ./
COPY app app
RUN pip install --no-cache-dir .
COPY migrations migrations
COPY alembic.ini ./
RUN useradd --create-home --uid 10001 devinsight && chown -R devinsight:devinsight /app
USER devinsight
EXPOSE 8000
CMD ["sh", "-c", "alembic upgrade head && exec uvicorn app.main:app --host 0.0.0.0 --port 8000"]
