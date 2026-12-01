# Sentinel database image: the official PostgreSQL 16 image, with Alpine's security updates applied at every build,
# running as the postgres user from the start. The official entrypoint starts as root only to fix the data folder's
# owner and then steps down with gosu; started as postgres it skips that step, so the container needs no Linux
# capabilities, and gosu (a Go program the image scans flag for its Go runtime) is removed.
# Build from deploy/db:  docker build -t sentinel-db:<version> deploy/db
# The minor release is pinned and kept the same as the backup image's (deploy/backup): its pg_dump must not be older
# than the server.
FROM postgres:16.16-alpine
RUN apk upgrade --no-cache && rm -f /usr/local/bin/gosu /usr/local/bin/su-exec
ARG SENTINEL_VERSION=dev
LABEL org.opencontainers.image.title="Sentinel database" org.opencontainers.image.version="${SENTINEL_VERSION}"
USER postgres
