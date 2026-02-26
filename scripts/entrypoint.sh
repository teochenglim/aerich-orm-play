#!/bin/bash
set -e

# Wait for postgres to be ready
echo "Waiting for postgres..."
until PGPASSWORD=$DB_PASS psql -h $DB_HOST -p $DB_PORT -U $DB_USER -d $DB_NAME -c "SELECT 1" > /dev/null 2>&1; do
  sleep 2
done
echo "Postgres is ready."

# Check if aerich table exists (means DB was already initialized)
if PGPASSWORD=$DB_PASS psql -h $DB_HOST -p $DB_PORT -U $DB_USER -d $DB_NAME \
    -c "SELECT 1 FROM aerich LIMIT 1" > /dev/null 2>&1; then
    echo "DB already initialized, skipping init-db..."
else
    echo "Fresh DB detected, creating aerich table..."
    uv run python -m app.aerich_check
fi

echo "Running aerich upgrade..."
uv run aerich upgrade
