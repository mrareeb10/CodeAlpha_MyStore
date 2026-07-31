-- Run this file with psql as a PostgreSQL administrator.
-- Django creates the application tables when `python manage.py migrate` runs.
SELECT 'CREATE DATABASE mystore_db'
WHERE NOT EXISTS (
    SELECT FROM pg_database WHERE datname = 'mystore_db'
)\gexec