# Sentinel front door for a server Sentinel has to itself (production on NITDA's VM): Caddy on ports 80/443 in front of
# the gateway. One configuration per TLS mode (SENTINEL_TLS, chosen by compose.standalone.yaml):
#   auto      HTTPS with a Let's Encrypt certificate (the hostname resolves to this server; 80/443 open to the internet)
#   files     HTTPS with a certificate NITDA provides (/certs/fullchain.pem and /certs/privkey.pem)
#   internal  HTTPS with Caddy's own certificate authority (internal-only access)
#   off       plain HTTP on port 80 behind NITDA's load balancer, which terminates TLS and must send
#             X-Forwarded-Proto: https (trusted from SENTINEL_TRUSTED_PROXIES, private ranges by default)
# Build from deploy/edge:  docker build -t sentinel-edge:<version> deploy/edge
# Base image pinned to a patch release; refreshed when the release scans (Grype over the SBOMs) find fixable issues,
# and Alpine's own security updates are applied at every build.
FROM caddy:2.11.9-alpine
RUN apk upgrade --no-cache
ARG SENTINEL_VERSION=dev
LABEL org.opencontainers.image.title="Sentinel edge" org.opencontainers.image.version="${SENTINEL_VERSION}"
COPY edge-*.caddyfile /etc/caddy/
# Syntax check of every mode at build time (adapt, not validate: the "files" certificate exists only at run time).
RUN for f in /etc/caddy/edge-*.caddyfile; do \
      SENTINEL_HOSTNAME=example.org caddy adapt --config "$f" --adapter caddyfile >/dev/null || exit 1; done
HEALTHCHECK --interval=15s --timeout=4s --start-period=20s --start-interval=2s --retries=3 \
  CMD wget -q -O /dev/null http://127.0.0.1:2019/config/ || exit 1
