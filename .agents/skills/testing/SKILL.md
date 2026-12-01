---
name: testing
description: >-
  Writing, running and speeding up tests in digimuza apps built from
  system-template: the Vitest tiers (unit, database, integration), the
  Playwright browser scenarios against the release image, and the isolated runs
  of them (`pnpm ci:test`, `pnpm ci:e2e`; GitHub runs no CI).
  Use when adding or changing a test, choosing which tier a test belongs to,
  running tests before a PR, collecting test evidence, debugging a slow or flaky
  test, or touching `vitest.config.ts`, `playwright.config.ts`, `apps/web/e2e`,
  `test/support` or `scripts/isolated-ci.mjs`.
---

# Testing

`docs/testing.md` is the reference for the tiers, their commands and their
prerequisites. Read it first. This skill adds the rules for writing tests that
stay fast and stable, and for running them without overloading a shared machine.

## Pick the tier

| The behavior needs | Tier | Where |
| --- | --- | --- |
| Nothing but code | unit | next to the code, or `apps/web/test` |
| Real SQL, RLS, grants, jobs | database | `apps/web/test/modules` (`test/perf` for query budgets) |
| S3/MinIO, the OIDC provider, SMTP/Mailpit | integration | `apps/web/test/integration` |
| A rendered page or a user journey | browser | `apps/web/e2e/tests` |

Test at the lowest tier that can prove the behavior. A browser test is for what
only a browser can prove (rendering, navigation, hydration, a whole journey),
not for logic a module test already covers.

## Database tests

- Get a database from `isolatedDatabase()` (`test/support/database.ts`) and call
  `cleanup()` in `afterAll`. It copies a template database that is migrated once
  per migration set, so a new database costs milliseconds. Never replay
  migrations in a test; only the migration and release-path tests
  (`migrateDatabase`) run them on purpose.
- Prefer one database per file (`beforeAll`). Use `beforeEach` only when tests
  truly need an empty database.
- Each file has its own database, so files run in parallel
  (`TEST_MAX_WORKERS`, default half the Docker daemon's CPUs). Never depend on another file's
  data or on test order. Never create or grant shared roles without a unique
  suffix.
- Tests run on their own Postgres (`postgres-test`, port 56323: in memory,
  durability off), never the dev database on 56322. A changed migration builds
  a new template automatically (the name is a hash of `drizzle/*.sql`);
  restarting `postgres-test` empties it.

## Browser tests (Playwright)

- **Wait for a state, never for time.** No `page.waitForTimeout` and no new
  `networkidle` waits. Use web-first assertions (`await expect(locator)...`),
  `expect.poll` for values, and `settle(page)` after navigation. A fixed delay is
  acceptable only to prove that something does *not* happen (e.g. hover opens
  nothing); add a comment saying so.
- **Locators:** `getByRole` with the accessible name first, then `getByLabel`,
  `getByText`, and `getByTestId` for elements with no accessible name. Avoid CSS
  selectors and `.nth()` / `.first()` / `.last()`: they break on harmless layout
  changes.
- **Own your data.** Create what the test needs with a unique name (`stamp()` from
  `e2e/support/email-templates.ts`)
  and find it by that name. Never assume a list is empty or an item is first.
  The shared Super session from `data.setup.ts` is read-mostly; a test that
  changes user-wide state (theme, onboarding, "What's new") must say why in the
  project config.
- **Evidence:** `snap(page, testInfo, name)` stores a named full-page
  screenshot. Other screenshots and videos are kept only for failed tests;
  `E2E_EVIDENCE=1` records them for
  every test when the PR needs them.
- Traces stay off: they retain cookies and bearer links.
- Never raise `timeout`, add `retries` or `test.slow()` to make a test pass. A
  test that passes only on retry is flaky: find the race.

## Running tests

Run the smallest command that proves the change, then the full suite once before
the PR.

| Need | Command |
| --- | --- |
| One unit file | `pnpm --filter @app/web exec vitest run --project unit <file>` |
| Database tier, or one file | `pnpm test:database`; `pnpm --filter @app/web exec vitest run --project database <file>` with the stack up |
| Everything the CI test job runs, isolated | `pnpm ci:test` |
| Browser scenarios, filtered | `docker build -t app-e2e .`, then `pnpm ci:e2e --grep "<title>"` |
| Everything before a merge (GitHub runs no CI) | `pnpm lint`, `pnpm typecheck`, `pnpm ci:test`, then `docker build -t app-e2e .` and `pnpm ci:e2e` |

- `pnpm ci:test` and `pnpm ci:e2e` start `apps/web/compose.yaml` on the local
  Docker daemon; run them only where the stack holds no data you need.
- **Machines are shared.** Run one full suite at a time per agent, and
  never several in parallel from one agent. Iterate with focused commands; run
  the full suite once at the end.
- After `pnpm ci:e2e`, check `apps/web/e2e-artifacts/exit-code`
  (`0` means every test passed) and open `playwright-report/index.html` for
  failures.

## Slow or flaky tests

1. Measure first: Vitest prints per-file durations; Playwright's
   `e2e-artifacts/results.json` has per-test durations.
2. Look for the usual causes: replayed migrations, fixed sleeps, waits that run
   out their timeout (`.catch(() => {})` after a wait hides this), one shared
   record many tests change, and work done in `beforeEach` that could run once.
3. Fix the cause, then run the file several times
   (`--repeat-each=5` in Playwright, a loop for Vitest) under parallel load.

## Evidence

Record in the PR (see `sdlc`): each command you ran, its result line (`Test
Files 86 passed`, Playwright's summary), and what you could not run and why. A
unit pass proves only the unit tier.
