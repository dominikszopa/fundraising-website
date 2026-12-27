#!/bin/sh

echo "Waiting for PostgreSQL to be ready..."

# Wait for PostgreSQL to be ready, showing the real error on each failure and
# giving up after MAX_ATTEMPTS so that a broken deploy fails visibly
MAX_ATTEMPTS=30
attempt=1
until python -c "
import os
import psycopg2
psycopg2.connect(
    host=os.getenv('DATABASE_HOST') or 'db',
    port=os.getenv('DATABASE_PORT') or '5432',
    user=os.getenv('DATABASE_USER') or 'fundraiser',
    password=os.getenv('DATABASE_PASSWORD', ''),
    dbname=os.getenv('DATABASE_NAME') or 'fundraising',
    connect_timeout=5,
)
"; do
  if [ "$attempt" -ge "$MAX_ATTEMPTS" ]; then
    echo "Database check failed after $MAX_ATTEMPTS attempts - exiting"
    exit 1
  fi
  echo "Database check failed (attempt $attempt of $MAX_ATTEMPTS) - retrying"
  attempt=$((attempt + 1))
  sleep 1
done

echo "PostgreSQL is up - executing commands"

# Apply database migrations FIRST
python manage.py migrate

# Collect static files AFTER migrations
python manage.py collectstatic --noinput --clear

# Create the superuser if it doesn't exist
python manage.py createsuperuser --noinput --username admin --email foo@bar.com || true

# REMOVED: loaddata causes duplicate data on every restart
# Only load starting data manually when setting up a new environment
# python manage.py loaddata startingdata || true

echo "Initialization complete - starting server"

# Start the server
exec "$@"