#!/bin/sh
# serve    the API (gunicorn)
# migrate  apply migrations, create the shared cache table, collect static files, then Django's deployment checks;
#          run once per release, before serve and worker
# worker   the Django-Q2 cluster: queued flows, alert emails and scheduled flows; run exactly one
# manage   any management command, e.g. `manage ensure_admin --email admin@example.org`
set -eu
cmd="${1:-serve}"
[ "$#" -gt 0 ] && shift
case "$cmd" in
  serve)   exec gunicorn --config /app/deploy/api/gunicorn.conf.py project_sentinel.wsgi:application ;;
  migrate) python manage.py migrate --noinput
           python manage.py createcachetable
           python manage.py collectstatic --noinput --clear -v 0
           exec python manage.py check --deploy --fail-level WARNING ;;
  worker)  exec python manage.py qcluster ;;
  manage)  exec python manage.py "$@" ;;
  *)       exec "$cmd" "$@" ;;
esac
