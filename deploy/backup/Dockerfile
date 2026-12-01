# Sentinel backup image: PostgreSQL 16's client tools, age, and deploy/backup/sentinel-backup (nightly dumps with
# retention, optionally encrypted).
# Build from deploy/backup:
#   docker build -t sentinel-backup:<version> deploy/backup
# Base image pinned to a patch release; refreshed when the release scans (Grype over the SBOMs) find fixable issues,
# and Alpine's own security updates are applied at every build.
FROM postgres:16.16-alpine
# age: encryption of the dumps to an offline key (SENTINEL_BACKUP_AGE_RECIPIENT)
# gosu: the root step-down helper of the official image, never used here (the container runs as postgres)
RUN apk upgrade --no-cache && apk add --no-cache age && rm -f /usr/local/bin/gosu /usr/local/bin/su-exec
ARG SENTINEL_VERSION=dev
LABEL org.opencontainers.image.title="Sentinel backup" org.opencontainers.image.version="${SENTINEL_VERSION}"
COPY --chmod=0755 sentinel-backup /usr/local/bin/sentinel-backup
USER postgres
ENTRYPOINT ["sentinel-backup"]
CMD ["serve"]
