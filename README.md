# Organization Structure API

## Stack

- FastAPI
- PostgreSQL
- SQLAlchemy
- Alembic
- Docker

## Run

```bash
docker compose up --build
```

## Migrations

```bash
alembic upgrade head
```

## Swagger

http://localhost:8000/docs