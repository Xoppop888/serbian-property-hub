#!/usr/bin/env bash
set -euo pipefail

BACKUP_DIR="/backups"
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
RETENTION_DAYS="${BACKUP_RETENTION_DAYS:-14}"
FILENAME="${BACKUP_DIR}/sph_${POSTGRES_DB}_${TIMESTAMP}.sql.gz"

mkdir -p "${BACKUP_DIR}"

echo "[$(date -Iseconds)] Starting PostgreSQL backup for ${POSTGRES_DB}..."

PGPASSWORD="${POSTGRES_PASSWORD}" pg_dump \
  -h "${POSTGRES_HOST:-postgres}" \
  -p "${POSTGRES_PORT:-5432}" \
  -U "${POSTGRES_USER:-sph_user}" \
  -d "${POSTGRES_DB:-serbian_property_hub}" \
  --no-owner \
  --no-acl \
  | gzip > "${FILENAME}"

echo "[$(date -Iseconds)] Backup saved to ${FILENAME}"

find "${BACKUP_DIR}" -type f -name "sph_*.sql.gz" -mtime +"${RETENTION_DAYS}" -delete
echo "[$(date -Iseconds)] Old backups (> ${RETENTION_DAYS} days) pruned."
