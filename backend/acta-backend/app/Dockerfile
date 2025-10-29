FROM python:3.13-alpine

WORKDIR /app

# Install uv.
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# Copy the application into the container.
COPY ./app app
COPY ./database database
COPY ./scripts/app_entrypoint.sh entrypoint.sh
COPY ./alembic alembic
COPY ./pyproject.toml pyproject.toml
COPY ./uv.lock uv.lock
COPY ./alembic.ini alembic.ini
COPY ./settings settings

# Install the application dependencies.
RUN uv sync --locked --group app

# Run the application.
CMD ["/bin/sh", "entrypoint.sh"]
