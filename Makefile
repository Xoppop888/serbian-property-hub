.PHONY: help up down build logs ps test lint format migrate backup

help:
	@echo "Serbian Property Hub — Available Commands:"
	@echo "  make up       - Start all services in detached mode"
	@echo "  make down     - Stop all services"
	@echo "  make build    - Build Docker images"
	@echo "  make logs     - Tail service logs"
	@echo "  make ps       - Show running containers"
	@echo "  make test     - Run backend tests"
	@echo "  make lint     - Run linters (ruff, mypy)"
	@echo "  make migrate  - Run Alembic database migrations"
	@echo "  make backup   - Trigger manual PostgreSQL backup"

up:
	docker compose up -d

down:
	docker compose down

build:
	docker compose build

logs:
	docker compose logs -f

ps:
	docker compose ps

test:
	docker compose exec backend pytest -v

lint:
	docker compose exec backend ruff check app tests
	docker compose exec backend mypy app

migrate:
	docker compose exec backend alembic upgrade head

backup:
	docker compose exec backup /usr/local/bin/backup.sh
