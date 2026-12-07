FROM postgres:16-alpine

RUN apk add --no-cache bash tzdata

COPY infrastructure/scripts/backup.sh /usr/local/bin/backup.sh
COPY infrastructure/scripts/restore.sh /usr/local/bin/restore.sh
RUN chmod +x /usr/local/bin/backup.sh /usr/local/bin/restore.sh

# Run daily backup at 03:00 UTC
RUN echo "0 3 * * * /usr/local/bin/backup.sh >> /var/log/backup.log 2>&1" > /etc/crontabs/root

CMD ["crond", "-f", "-l", "2"]
