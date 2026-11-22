# Repository Guidelines

## Project Structure

- `apps/api/app`: FastAPI entry point, shared database/security utilities, and `identity` and `market_data` modules.
- `apps/api/alembic`: versioned PostgreSQL migrations; `apps/api/tests`: pytest unit and integration tests.
- `apps/web/src/app`: Next.js routes, layouts, UI, and the backend health proxy. Follow `apps/web/AGENTS.md` and the installed Next.js guidance before frontend changes.
- `infrastructure/postgres`: database initialization; `.github/workflows/ci.yml`: CI checks; `docs/architecture-baseline.md`: approved architecture constraints.

## Build, Test, and Development

- `docker compose config` validates local configuration; `docker compose up --build` starts PostgreSQL, applies Alembic migrations, and serves the API and web app.
- From `apps/api`, run `python -m pytest -p no:cacheprovider`. PostgreSQL integration tests require `OMNEX_RUN_PG_TESTS=1` and a migrated, disposable `omnex_test` database.
- From `apps/web`, run `npm ci`, `npx tsc --noEmit --incremental false`, `npm run lint`, and `npm run build` to install, type-check, lint, and production-build the frontend.

## Style and Naming

Use four spaces for Python indentation, type hints, `snake_case` Python modules/functions, and descriptive pytest names beginning `test_`. Use strict TypeScript, React components in PascalCase, and camelCase for variables/functions. ESLint is configured for Next.js; no separate formatter or coverage threshold is configured.

## Tests and Changes

Keep unit tests runnable without PostgreSQL; mark database-dependent tests and run them only against the dedicated disposable test database. Never reset or delete a persistent database to fix a test or migration issue. CI runs API/PostgreSQL tests plus frontend type-check, lint, and build checks.

Recent commits use short Conventional Commit prefixes, such as `feat:`, `test:`, and `chore:`. Keep changes focused. Pull requests should describe behavior and scope, list commands and actual results, include UI screenshots for visible changes, and explain migration or security impacts.

## Security and Product Boundaries

Keep `.env`, credentials, virtual environments, dependencies, and generated output untracked. Preserve cookie-based session, CSRF, MFA, ownership, and RLS requirements in `docs/architecture-baseline.md`. Label simulated market data `MOCK`. Do not add live broker connections, real-money orders, or prediction engines without an approved milestone.

## Code Quality, Reliability & Bug Prevention

### Code Quality Standards

- Write clean, readable, maintainable and production-quality code, even during rapid development.
- Follow established language conventions, framework best practices and existing project architecture.
- Prefer simple, well-structured solutions over quick hacks or unnecessary complexity.
- Avoid duplicated logic, dead code, unused variables, magic numbers and unnecessary dependencies.
- Use appropriate types, interfaces, validation and error handling.
- Keep functions, components and modules focused on clearly defined responsibilities.
- Use meaningful names and add comments only where they improve understanding.

### Bug Prevention

- Understand the existing logic before modifying it.
- Identify potential side effects before changing shared components, APIs, database models or business logic.
- Handle expected failure scenarios, null values, invalid inputs, network failures and unexpected responses.
- Never hide errors, suppress important warnings or use arbitrary fallbacks to make functionality appear successful.
- Do not introduce temporary fixes or hardcoded values as permanent solutions.
- Preserve backward compatibility unless a requirement explicitly calls for a breaking change.

### Testing and Verification

- Test every meaningful code change before declaring it complete.
- Write or update tests for new functionality and bug fixes.
- Cover normal cases, edge cases and important failure scenarios.
- Run targeted tests first and relevant regression tests afterward.
- Run TypeScript checks, linting and production builds for relevant frontend changes.
- Run Python tests and appropriate database integration tests for relevant backend changes.
- Verify database migrations against a disposable test database before applying them to the development database when appropriate.
- Never claim a feature works if it has not been verified.
- Fix all bugs and test failures introduced by your changes.

### Definition of Done

A task is complete only when:

1. The requested functionality is implemented correctly.
2. Existing related functionality still works.
3. No known critical or high-severity bugs remain.
4. Relevant tests pass.
5. No new linting or type errors are introduced.
6. Security and data integrity are preserved.
7. The implementation is maintainable and consistent with OMNEX architecture.

### Technical Debt

- Do not leave unfinished code, temporary debugging statements or unnecessary TODO comments.
- Document unavoidable limitations and technical debt.
- Do not sacrifice long-term maintainability for a minor reduction in implementation time.

### Final Engineering Principle

Optimize development time by reducing unnecessary investigation, repeated work and inefficient processes — never by reducing code quality, testing or engineering standards.

**Fast development means implementing the correct solution efficiently, not writing code carelessly.**
