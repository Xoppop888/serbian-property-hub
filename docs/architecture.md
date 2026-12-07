# Serbian Property Hub — Architecture & Roadmap

## 1. Architectural Style
- **Monorepo** (`backend/`, `frontend/`, `infrastructure/`, `docs/`).
- **Modular Monolith** on the backend (`backend/app/`), strictly separating domain modules:
  - `core/` — Settings, Celery app, security, logging, rate limiting.
  - `db/` — SQLAlchemy 2 async/sync engines, 15+ domain models, Alembic migrations.
  - `api/` — Versioned FastAPI REST endpoints (`/api/v1/...`).
  - `parsers/` — `BaseParser` contract + isolated adapters (`4zida.rs`, `nekretnine.rs`, `halooglasi.com`, `cityexpert.rs`, `sasomange.rs`).
  - `deduplication/` — Multi-stage matching (source ID, URL, address, area, rooms, price, coordinates, text similarity, media hashes where permitted) + manual review queue.
  - `translation/` — SR (Latinica) <-> RU localization dictionary + AI translation service (preserving original SR text, never altering numeric facts).
  - `search/` — Multi-filter search, sorting, similar properties, suspiciously cheap detection.
  - `notifications/` — Saved search matching, price drop alerts, city alerts.
  - `bot/` — `aiogram` 3 Telegram Bot (welcome, Mini App launcher, notification delivery, language & alert settings).
  - `admin/` — Admin & Moderator RBAC endpoints, parser controls, duplicate review, translation management, audit logs.

## 2. Commercialization Readiness (Post-MVP)
Database and domain boundaries are designed to support future:
- Subscription tiers & user entitlements
- Agency cabinets & verified agency badges
- Promoted listings & ad placements
- Market analytics & price-per-m² indices

## 3. 14-Phase Implementation Plan
1. **PHASE 1** — Repository and Infrastructure *(current)*
2. **PHASE 2** — Database and Models
3. **PHASE 3** — Backend API
4. **PHASE 4** — Telegram Authentication and Bot
5. **PHASE 5** — Mini App Frontend
6. **PHASE 6** — First Authorized Source Adapter
7. **PHASE 7** — Additional Source Adapters
8. **PHASE 8** — Normalization and Deduplication
9. **PHASE 9** — Translation Service
10. **PHASE 10** — Search and Filters
11. **PHASE 11** — Favorites and Notifications
12. **PHASE 12** — Admin Panel
13. **PHASE 13** — Security and Testing
14. **PHASE 14** — Cloud Deployment
