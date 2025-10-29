FROM python:3.13-alpine

WORKDIR /app

# Install uv.
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# Copy the application into the container.
COPY ./cron cron
COPY ./database database
COPY ./pyproject.toml pyproject.toml
COPY ./uv.lock uv.lock
COPY ./settings settings

# Install the application dependencies.
RUN uv sync --locked --group cron
ENV PYTHONPATH=/app


# Run the application.
CMD ["uv", "run", "python", "-u", "cron/import_runner.py"]
