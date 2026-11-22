# OMNEX

**Smarter Signals. Better Decisions.**

OMNEX is an AI-powered options intelligence and swing-trading research platform for Indian markets. Milestone 1 establishes the web/API/PostgreSQL foundation and uses mock market data only. It does not connect to live brokers, place real-money orders, or run prediction engines.

## Architecture

- `apps/web`: Next.js application shell.
- `apps/api`: FastAPI application, identity and market-data modules, shared database/security utilities, and API tests.
- `apps/api/alembic`: versioned PostgreSQL schema and role grants. Compose runs migrations as a one-shot service before API startup.
- `infrastructure/postgres`: PostgreSQL role initialization and database ownership configuration.
- `docker-compose.yml`: local PostgreSQL, migration, API, and web services.

The approved foundation keeps event idempotency distinct from prediction identity, underlying prediction identity distinct from option prediction identity, and candle-colour prediction distinct from execution-cost tradeability. Milestone 1 does not implement the future prediction or trading engines. The two-second P95 target is a measurement target; it is not claimed as met without a representative benchmark.

## Development prerequisites

- Docker Desktop with the WSL2 backend for the Compose environment.
- Python 3.12 for API development and tests.
- Node.js 20 and npm for the web application.

## Start local services

From the repository root, copy `.env.example` to `.env` and replace the placeholder values with local-only credentials/secrets. Keep `.env` untracked. Then run:

```powershell
docker compose config
docker compose up --build
```

Compose waits for PostgreSQL health, applies Alembic migrations with `omnex_migrator`, and starts FastAPI with the restricted `omnex` runtime role. The web app is served at `http://localhost:3000`, the API at `http://localhost:8000`, and the API health endpoint is `http://localhost:8000/health`.

The migration service is designed to be repeatable through `alembic upgrade head`. It does not drop or reset the database. Do not remove/reset the PostgreSQL volume to resolve migration errors. Inspect the current Alembic revision before manually changing migration state, and use a separate disposable database for destructive integration tests. The local `omnex_test` database is reserved for PostgreSQL integration tests.

The web page shows **Welcome to OMNEX**, **Backend Connected**, **Database Connected**, and **Market Data Not Configured** when services respond as expected. A same-origin Next.js health route calls FastAPI at the internal Compose URL `http://api:8000`; standalone web development defaults to `http://localhost:8000`.

## Market data and service status

Market endpoints currently return simulated data. Responses and the web shell label it `MOCK`. The health response reports `market_data_provider: NOT_CONFIGURED`; this means no live provider is configured and does not mean mock fixtures are live data.

Database status is only shown as connected after FastAPI successfully executes a PostgreSQL query. Market responses include `MOCK` origin and simulated quality metadata. The foundation does not include live feeds, live brokers, real-money order placement, or prediction engines.

## Identity and sessions

- Registration hashes passwords with Argon2id.
- Login issues a short-lived signed access cookie and a high-entropy refresh cookie. Only a SHA-256 fingerprint of the refresh value is stored in PostgreSQL.
- Refresh rotates and revokes the prior session. Logout and session revocation are persisted.
- Cookies are HttpOnly where applicable, SameSite=Lax, and Secure outside development/test environments. Production must supply distinct `SESSION_SECRET` and `MFA_ENCRYPTION_SECRET` values over TLS.
- State-changing cookie-authenticated endpoints require the CSRF cookie value in the `X-CSRF-Token` header.
- TOTP MFA enrollment is available; its secret is encrypted at rest with the separate MFA key. Sensitive session revocation requires recent MFA verification.
- Role/permission checks and transaction-local `app.current_user_id` context are combined with PostgreSQL RLS on sessions, MFA credentials, audit events, and user-role assignments.
- Audit entries store actor/owner identity, event and entity identity, a payload digest, and the request trace ID.

The dev Compose file uses local-only credentials and a development signing/encryption key. Replace these before any non-development use. Never commit `.env` files or real credentials.

## Run API tests

From `apps/api`:

```powershell
python -m pytest -p no:cacheprovider
```

The default API suite runs unit tests and skips PostgreSQL integration tests unless `OMNEX_RUN_PG_TESTS=1` is set. Integration tests require `DATABASE_URL` to point at the dedicated `omnex_test` database after migrations have been applied. Example from `apps/api` in PowerShell:

```powershell
$env:DATABASE_URL = "postgresql+asyncpg://omnex:YOUR_LOCAL_RUNTIME_PASSWORD@localhost:5432/omnex_test"
$env:OMNEX_RUN_PG_TESTS = "1"
python -m pytest -p no:cacheprovider
```

The integration suite covers market-data persistence, registration/login, cookies, refresh rotation/replay rejection, CSRF, MFA, permissions, session revocation, and RLS user isolation. It does not reset or drop the test database.

## Check the web application

From `apps/web`:

```powershell
npm ci
npx next typegen
npx tsc --noEmit --incremental false
npm run lint
npm run build
```

The TypeScript check, ESLint, and production build completed successfully in the current workspace using an execution context with access to the Node installation and workspace. Generated dependencies and build output must not be committed.

## CI

`.github/workflows/ci.yml` provisions PostgreSQL, initializes the two database roles, applies migrations, runs the full API/PostgreSQL test suite, generates Next.js route types, and checks web TypeScript, ESLint, and the production build on pushes and pull requests. GitHub Actions run `45080879346` passed for commit `a8e18ff` after route-type generation was added before TypeScript checking; check the latest run before relying on subsequent changes.

## Environment and secrets

`.env.example` contains development examples only. Never commit actual `.env` files, credentials, virtual environments, `node_modules`, or generated build/test output. Use CI secret storage for any future CI credentials.
