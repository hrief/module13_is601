# IS601 Module 13

A FastAPI calculator app with PostgreSQL-backed registration, JWT login, and Playwright browser tests.

[GitHub repository](https://github.com/hrief/module13_is601) · [Docker Hub repository configured by default](https://hub.docker.com/r/hrief/module13_is601)

## Run the front end

Copy `.env.example` to `.env` in the repository root. Set `POSTGRES_PASSWORD`, `JWT_SECRET_KEY`, and `JWT_REFRESH_SECRET_KEY` to three different random values. Run `python -c "import secrets; print(secrets.token_hex(32))"` once for each value. Hexadecimal values can be used directly in the database URL. If you already have a local PostgreSQL volume, use its existing database password.

Start Docker and run:

```sh
docker compose up --build web
```

Open http://localhost:8000/register to create an account or http://localhost:8000/login to sign in. Registration needs a username, email, first name, last name, and a password of 8–128 characters with uppercase, lowercase, a digit, and a special character. Password confirmation is optional.

To run pgAdmin, also set the two `PGADMIN_DEFAULT_*` values in `.env`, then run `docker compose --profile admin up -d pgadmin`.

The registration form posts JSON to `/register` and displays a success message after HTTP 201. The login form posts the email and password to `/login`. Successful login returns a bearer JWT, stores it in browser local storage, and opens the dashboard. Incorrect credentials return HTTP 401.

## Run Playwright tests

Use Python 3.11 and run these commands from the repository root with Docker running:

```sh
docker compose up -d --wait db
python -m pip install -r requirements.txt
python -m playwright install chromium
```

Point the tests at the dedicated Compose test database. Pytest recreates tables in the database selected by `DATABASE_URL` and starts its own FastAPI server.

PowerShell:

```powershell
$dbPassword = (Get-Content .env | Where-Object { $_ -like 'POSTGRES_PASSWORD=*' }) -replace '^POSTGRES_PASSWORD=', ''
$env:DATABASE_URL = "postgresql://postgres:${dbPassword}@localhost:5432/fastapi_test_db"
python -m pytest tests/e2e
```

Bash:

```sh
db_password=$(sed -n 's/^POSTGRES_PASSWORD=//p' .env)
DATABASE_URL="postgresql://postgres:${db_password}@localhost:5432/fastapi_test_db" python -m pytest tests/e2e
```

Use `tests/e2e/test_auth_pages.py` to run just the authentication browser tests.

## GitHub Actions and Docker Hub

Pushes and pull requests targeting main run the unit, integration, and Playwright suites against a PostgreSQL container. After the tests and Trivy image scan pass, pushes to main publish `latest` and the commit SHA tag for amd64 and arm64.

Configure the `DOCKERHUB_USERNAME` and `DOCKERHUB_TOKEN` GitHub Actions secrets with Docker Hub push access. The workflow defaults to `hrief/module13_is601`. Set the `DOCKERHUB_IMAGE` GitHub Actions variable if your Docker Hub namespace or repository differs.
