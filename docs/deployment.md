# Cloud Deployment Guide — Serbian Property Hub

## 1. Server Prerequisites
- Ubuntu 22.04 / 24.04 LTS (2+ vCPU, 4 GB RAM, 30+ GB SSD)
- Docker Engine 26+ & Docker Compose v2
- Domain name (`A` record pointing to the server IP) for Telegram Mini App HTTPS

## 2. Environment Configuration
```bash
cp .env.example .env
```
Set production values in `.env`:
- `APP_ENV=production`, `DEBUG=false`
- `SECRET_KEY` (64+ random characters)
- `DOMAIN=your-domain.com`, `MINI_APP_URL=https://your-domain.com`
- `POSTGRES_PASSWORD` (strong password, update `DATABASE_URL` and `DATABASE_URL_SYNC`)
- `TELEGRAM_BOT_TOKEN` & `TELEGRAM_ADMIN_IDS`
- `TRANSLATION_API_KEY` (for SR -> RU AI translation)
- `SENTRY_DSN` (optional error tracking)

## 3. SSL/TLS Certificate & Production Launch
1. Issue Let's Encrypt certificate:
   ```bash
   chmod +x infrastructure/scripts/init-ssl.sh
   ./infrastructure/scripts/init-ssl.sh your-domain.com admin@your-domain.com
   ```
2. Build and start all production containers:
   ```bash
   docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d --build
   ```
3. Run database migrations and seed initial Serbian cities & sources:
   ```bash
   docker compose exec backend alembic upgrade head
   docker compose exec backend python -m app.db.seed
   ```
4. Verify health and readiness:
   ```bash
   curl -fsS https://your-domain.com/health
   curl -fsS https://your-domain.com/ready
   ```

## 4. Telegram Bot & Mini App Registration
- In `@BotFather`, set the Menu Button / Web App URL to `https://your-domain.com`.
- Test `/start` in Telegram: the bot responds in SR/RU and opens the Mini App.

## 5. Backups & Maintenance
- Daily PostgreSQL backups run automatically at `03:00 UTC` via the `backup` container (`./backups/`).
- Manual backup: `make backup`
- Restore: `./infrastructure/scripts/restore.sh backups/<filename>.sql.gz`
