# Sentinel gateway image: Caddy with the stack's routing (deploy/gateway/Caddyfile). Build from deploy/gateway:
#   docker build -t sentinel-gateway:<version> deploy/gateway
# Base image pinned to a patch release; refreshed when the release scans (Grype over the SBOMs) find fixable issues,
# and Alpine's own security updates are applied at every build.
FROM caddy:2.11.9-alpine
RUN apk upgrade --no-cache
ARG SENTINEL_VERSION=dev
LABEL org.opencontainers.image.title="Sentinel gateway" org.opencontainers.image.version="${SENTINEL_VERSION}"
COPY Caddyfile /etc/caddy/Caddyfile
# The gateway listens on 8080 only, so it runs with no capabilities at all: the binary's own cap_net_bind_service file
# capability would make exec fail under cap_drop ALL + no-new-privileges, so it is removed.
RUN setcap -r /usr/bin/caddy && caddy validate --config /etc/caddy/Caddyfile --adapter caddyfile
EXPOSE 8080
HEALTHCHECK --interval=15s --timeout=4s --start-period=10s --start-interval=2s --retries=3 CMD wget -q -O /dev/null http://127.0.0.1:8080/gateway-health || exit 1
