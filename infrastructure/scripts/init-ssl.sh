#!/usr/bin/env bash
set -euo pipefail

if [ $# -lt 2 ]; then
  echo "Usage: $0 <domain> <email>"
  exit 1
fi

DOMAIN="$1"
EMAIL="$2"

mkdir -p infrastructure/certbot/conf infrastructure/certbot/www

docker run --rm \
  -p 80:80 \
  -v "$(pwd)/infrastructure/certbot/conf:/etc/letsencrypt" \
  -v "$(pwd)/infrastructure/certbot/www:/var/www/certbot" \
  certbot/certbot certonly --standalone \
  --preferred-challenges http \
  -d "${DOMAIN}" \
  --email "${EMAIL}" \
  --agree-tos \
  --non-interactive

echo "SSL certificate issued for ${DOMAIN}. Now start production stack:"
echo "docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d --build"
