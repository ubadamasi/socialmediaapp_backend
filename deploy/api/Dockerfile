# Sentinel API image: the Django application served by gunicorn. The same image runs the one-off migrate step and the
# Django-Q2 worker (deploy/api/entrypoint.sh). Build from the backend repository root:
#   docker build -f deploy/api/Dockerfile -t sentinel-api:<version> .
FROM python:3.13-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_DISABLE_PIP_VERSION_CHECK=1 LC_ALL=C.UTF-8 \
    DJANGO_SETTINGS_MODULE=project_sentinel.settings.production

# Debian's security updates, applied at every build (the base tag also brings Python's latest 3.13 patch release).
RUN apt-get update && apt-get upgrade -y --no-install-recommends && rm -rf /var/lib/apt/lists/*

RUN groupadd --gid 10001 sentinel && useradd --uid 10001 --gid sentinel --home-dir /app --shell /usr/sbin/nologin sentinel \
    && install -d -o sentinel -g sentinel /var/lib/sentinel/static

WORKDIR /app
COPY requirements.txt constraints.txt ./
RUN pip install --no-cache-dir -r requirements.txt -c constraints.txt

COPY . .
# Tests stay in the repository; the image carries only what runs.
RUN find . -path ./deploy -prune -o \( -type d -name tests -prune -exec rm -rf {} + \) \
    && find . -maxdepth 2 -name tests.py -delete \
    && chmod -R a+rX,go-w /app && chmod 0755 deploy/api/entrypoint.sh \
    && python -m compileall -q .

ARG SENTINEL_VERSION=dev
ENV SENTINEL_VERSION=${SENTINEL_VERSION}
LABEL org.opencontainers.image.title="Sentinel API" org.opencontainers.image.version="${SENTINEL_VERSION}"

USER sentinel
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=30s --start-interval=3s --retries=3 \
  CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8000/health/', timeout=4).status == 200 else 1)"
ENTRYPOINT ["/app/deploy/api/entrypoint.sh"]
CMD ["serve"]
