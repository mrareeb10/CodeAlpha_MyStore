# CodeAlpha_MyStore

## PostgreSQL Setup

This project uses PostgreSQL when `POSTGRES_DB` is set. The connection settings are read from these environment variables:

- `POSTGRES_DB`
- `POSTGRES_USER` (defaults to `postgres`)
- `POSTGRES_PASSWORD`
- `POSTGRES_HOST` (defaults to `localhost`)
- `POSTGRES_PORT` (defaults to `5432`)

If `POSTGRES_DB` is not set, Django will continue using the existing local `db.sqlite3` database.

1. Install the Python dependencies:

```bash
pip install -r requirements.txt
```

2. Start PostgreSQL, then create the database. From a `psql` terminal, run:

```bash
psql -U postgres -f postgresql_setup.sql
```

Or create it directly:

```sql
CREATE DATABASE mystore_db;
```

3. Set the connection variables in PowerShell. Use the password for your local PostgreSQL installation:

```powershell
$env:POSTGRES_DB = "mystore_db"
$env:POSTGRES_USER = "postgres"
$env:POSTGRES_PASSWORD = "your-postgres-password"
$env:POSTGRES_HOST = "localhost"
$env:POSTGRES_PORT = "5432"
```

4. Create the Django tables with migrations:

```bash
python manage.py migrate
```

Then start the application:

```bash
python manage.py runserver
```

The variables set with `$env:` apply to the current PowerShell window. If `POSTGRES_DB` is not set, Django continues using the local `db.sqlite3` database.
