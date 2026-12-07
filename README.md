# Serbian Property Hub

Bilingual (**Srpski Latinica** / **Русский**) Serbian real estate aggregator and Telegram Mini App.

## Tech Stack
- **Backend:** Python 3.12+, FastAPI, SQLAlchemy 2, Alembic, Pydantic 2, Celery, Redis, PostgreSQL 16, `aiogram` 3
- **Frontend:** React 18, TypeScript, Vite, Tailwind CSS, Telegram Web Apps SDK
- **Infrastructure:** Docker, Docker Compose, Nginx (HTTP dev / HTTPS prod), GitHub Actions, Sentry, Automated PostgreSQL Backups

## Quick Start (Local Development)
1. Copy environment variables and configure `.env`:
   ```bash
   cp .env.example .env
   ```
2. Build and start all services:
   ```bash
   make build
   make up
   ```
3. Apply migrations and seed Serbian cities & sources:
   ```bash
   make migrate
   docker compose exec backend python -m app.db.seed
   ```
4. Verify health and readiness:
   ```bash
   curl http://localhost:8000/health
   curl http://localhost:8000/ready
   ```

For production HTTPS deployment, see `docs/deployment.md`.

## Project Structure
- `backend/app/api/` — Versioned REST API (`/api/v1/auth`, `users`, `locations`, `sources`, `properties`, `favorites`, `saved-searches`, `notifications`, `admin`)
- `backend/app/db/` — SQLAlchemy 2 models (15 tables), Alembic migrations, seed data (11 Serbian cities, 5 sources)
- `backend/app/parsers/` — `BaseParser` + isolated adapters (`4zida`, `nekretnine`, `halooglasi`, `cityexpert`, `sasomange`)
- `backend/app/deduplication/` — Multi-signal deduplication engine & anomaly detector
- `backend/app/translation/` — SR/RU real estate glossary & AI translation service
- `backend/app/search/` — Bilingual search, map pins, and Redis caching
- `backend/app/notifications/` — Saved search matching & Telegram alert delivery
- `backend/app/bot/` — `aiogram` 3 Telegram bot
- `backend/app/admin/` — Admin & Moderator RBAC API
- `frontend/src/` — React + TypeScript Telegram Mini App & Admin view
- `docs/` — Architecture (`architecture.md`), Source Compliance (`sources_compliance.md`), Cloud Deployment (`deployment.md`)

## Authorized public-page collection

When an operator has permission to collect listing data from a source, set that source to `authorized_scrape` and enable it in the admin panel. Configure allowed listing-page URLs using the `SCRAPE_*_URLS` variables in `.env` if the built-in first-page defaults do not match your agreement. The parser extracts visible HTML cards, obeys `robots.txt`, and stops on access-denied/CAPTCHA responses; it does not bypass anti-bot controls. See `docs/sources_compliance.md` for field limits and setup details.
