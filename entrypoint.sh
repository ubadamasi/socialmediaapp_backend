#!/bin/bash
set -e

# Wait for any dependent services (if needed in future)
# echo "Waiting for database..."
# sleep 2

# Run database migrations
echo "Running database migrations..."
python manage.py migrate --noinput

# Collect static files (for production)
if [ "$DJANGO_SETTINGS_MODULE" = "project_sentinel.settings.production" ]; then
    echo "Collecting static files..."
    python manage.py collectstatic --noinput
fi

# Execute the command passed to the container
exec "$@"
