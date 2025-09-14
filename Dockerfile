FROM python:3.13.5-slim

# Create non-root user to prevent scripts inside container from creating files as root
RUN groupadd --gid 1000 appuser \
    && useradd --uid 1000 --gid appuser --shell /bin/bash --create-home appuser

WORKDIR /app

RUN pip install --no-cache-dir poetry==2.1.4

COPY pyproject.toml poetry.lock* ./

RUN poetry config virtualenvs.create false \
    && poetry install --no-interaction --no-ansi --no-root

COPY . .

RUN chown -R appuser:appuser /app

# Switch to non-root user to ensure all application processes run without root privileges
USER appuser

# Command to run in production (overridden in docker-compose for development)
CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]
