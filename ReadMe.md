# Task Manager API

FastAPI application for managing tasks with Docker and PostgreSQL.

## Running with Docker Compose

1. If `.env` does not exist, copy `.env.example` to `.env`; otherwise use the
   example as a template and preserve your existing local settings.
2. Set a strong `SECRET_KEY` and `POSTGRES_PASSWORD` in `.env`.
3. Start the API and database:

   ```sh
   docker compose up --build
   ```

Compose waits for PostgreSQL to become healthy, runs `alembic upgrade head`,
then starts the API. The database connection URL is assembled for the
Compose network; the local `DATABASE_URL` in `.env` can use `localhost`.

## Documentation

Open `http://localhost:8000/docs`.