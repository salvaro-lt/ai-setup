---
name: postgres
description: >-
  Backend work in digimuza apps built from system-template: server modules and
  procedures, plain Postgres 17 with the Drizzle schema and migrations, RLS and
  the table inventory, the runtime and owner database roles, jobs and the
  worker, the local compose stack (Postgres, Mailpit, MinIO, Dex), tests and
  deploys. Use when the user mentions Postgres, Drizzle, a migration, a table,
  RLS, a database role, a procedure, `/api/rpc`, the worker or a job,
  `compose.yaml`, `pnpm stack:*`, `pnpm db:*`, or backend logic. Backend code
  must be reusable across client apps.
---

# Postgres backend

Every client app is one Next.js app (`apps/web`) with its server in the same
process, on plain Postgres 17 (schema `app`, Drizzle), private S3-compatible
storage and sign-in through the client's OIDC provider (the `auth` skill). The
platform (users, roles, permissions, invites, API keys, audit, config) is
`packages/platform` (`@app/platform`), owned in this repo. Backend logic is
written **for reuse**: the same module ships to many client apps.

## Where things live (`apps/web`)

| What | Where |
| --- | --- |
| Wiring: config, database, auth, every module's procedures | `server/application.ts` |
| Request runtime: one serializable transaction, actor loaded from SQL | `server/runtime/context.ts` (`readRequest`, `writeRequest`) |
| HTTP transport `POST /api/rpc/<procedure>` | `app/api/rpc/[procedure]/route.ts` → `server/api/http.ts` |
| A module's tables, services, procedures | `server/modules/<id>/schema.ts`, `service.ts`, `procedures.ts` |
| All tables (re-exports module schemas) | `server/db/schema.ts`; Better Auth's broker tables: `server/db/identity-schema.ts` (schema `identity`) |
| Platform store over Postgres | `server/db/platform-store.ts` |
| Table inventory (every table must be listed) | `server/modules/database-authorization/table-inventory.ts` |
| Migrations | `drizzle/` (baseline `0000_baseline.sql`), config `drizzle.config.ts` |
| Migrator and runtime grants | `scripts/lib/migrate.ts`; deploys run it when the new web container starts (`MIGRATE_ON_START`: `start.mjs migrate`, then `bootstrap`) |
| Catalog, first admin, CRM blueprint, identity key, storage bucket | `scripts/bootstrap.ts` |
| Jobs and the worker | `server/jobs/*` (queue, recurring schedules), `scripts/worker.ts` (handlers) |
| Env schema | `server/config.ts` (web), `scripts/worker.ts` (worker); names in `.env.example` |
| Database TLS | `server/db/tls.ts`: plaintext only on loopback; remote hosts verify CA and hostname |
| Local stack | `compose.yaml` (Postgres, Mailpit, MinIO, Dex), `dev/dex.yaml`, `scripts/dev.mjs` |

## Hard rules

- **Write for reuse, not for one client.** No client names, hard-coded IDs or
  one-off branches in backend code; differences between clients are
  configuration (env, feature flags, roles, `@app/brand`). Generic code
  (access, audit, config, roles, errors) goes into `packages/platform`; pure
  domain logic of a module into its package (`packages/<id>`); SQL services
  into `server/modules/<id>`.
- **Every procedure checks access on the server, first.**
  `await requirePermission(ctx.sys, ctx.actor, "module:object:action")`
  (from `@app/platform/core`), then object checks, then the write, then
  `recordAudit(ctx.sys, actor, …)`, all in the same transaction. Return
  `operationId: ctx.sys.operationId` from writes.
- **No network I/O inside a transaction callback.** Serializable transactions
  retry, so the callback may run again. Provider calls (mail, n8n, AI, S3,
  Resend) go into a job: `ctx.jobs.enqueue({ kind, dedupeKey, payload })` in the
  write, the effect in the job handler's `execute`, SQL follow-up in `finalize`.
- Errors are `SystemError`s with a stable code (`unauthenticated`, `forbidden`,
  `notFound`, `validation`, `conflict` from `@app/platform/core`). A record the
  actor may not see is `NOT_FOUND`, same as missing. Postgres constraint errors
  become `CONFLICT` / `VALIDATION` in the runtime.
- **The database stays closed.** Every `app` and `app_authz` table has RLS on;
  the only exception is the four Better Auth tables in `identity` (broker state
  with no SQL authority, plain DML for the runtime role). The app connects as a
  runtime role that owns nothing; the browser never talks to Postgres. Never
  widen a grant or loosen a policy to make a test pass.
- Never deploy or migrate dev, staging or production by hand: Coolify does it on push
  (the web container migrates on start). Never print env values or connection strings.

## Schema and migrations

1. Add the table in `server/modules/<id>/schema.ts` on `appSchema` with
   `.enableRLS()`, an index for every lookup, and checks for enums.
2. Export it from `server/db/schema.ts`.
3. Add the table name to `LEGACY_APPLICATION_TABLES` in
   `table-inventory.ts` and its policy group to `TABLE_POLICIES` in
   `table-policy.ts`. The migrator refuses an unlisted or unclassified table.
   Give it actor policies in its migration (see "Actor RLS" below) and add it to
   the runtime grants in `scripts/lib/migrate.ts`.
4. `pnpm db:generate` (drizzle-kit) writes `drizzle/NNNN_<name>.sql`. Read the
   SQL; edit it only to add what drizzle-kit can't express (policies, functions).
5. Apply locally: restart `pnpm dev`, which runs `drizzle-kit migrate` first.

Migrations are **forward-only** and must stay compatible with the previous
release: a rollback redeploys an older version on the newer schema. Add columns
nullable or with defaults; drop in a later release. Never edit a released
migration.

**Runtime role and owner.** Migrations run as the migrator (`MIGRATION_DATABASE_URL`,
Infisical `/ci`). `scripts/lib/migrate.ts` checks the runtime role
(`DATABASE_RUNTIME_ROLE`, e.g. `app_runtime`: login, no inherit, no memberships,
owns nothing) and the NOLOGIN owner (`DATABASE_AUTHORIZATION_OWNER`, e.g.
`app_authority`, inherited by the migrator only), revokes runtime schema access
before migrating, refuses any unclassified table, sequence, function or command,
grants the reviewed ACLs and hands every schema (`app`, `app_authz`,
`app_commands`, `app_read`, `identity`), table and function to the owner. The
`identity` schema gets plain DML on exactly its four Better Auth tables (`user`,
`session`, `account`, `verification`); a fifth table there fails the install.
The app and the worker connect as the runtime role (`DATABASE_URL`). Create the
roles once per database, e.g. `create role app_runtime login noinherit password '…';`
and `create role app_authority nologin;` granted to the migrator.

**Actor RLS.** There is no blanket `server_role` policy. Every transaction carries a
proof signed with `DATABASE_IDENTITY_KEY` (bound to the transaction; users, API
keys, MCP tokens, workers, jobs and public capabilities each have their own kind),
and every policy asks SQL: `app_authz.can('<permission>')` for people and keys, or a
narrow scope for jobs and capabilities. Authority records (users, roles, keys,
grants, audit) change only through `app_commands.*`, listed in
`command-inventory.ts`. A new job kind needs a row in `app_authz.job_kinds` and an
`enqueue_job` rule. See `server/modules/database-authorization/README.md`.

## Procedures

`procedures.ts` maps names (`module.verb`) to `query(...)` (read-only
transaction) or `mutation(name, ...)` (write transaction, optional
`commandKey`: a repeated committed command is `CONFLICT`, never a replay).
Validate the input with Zod first. Register the map in
`server/application.ts` (`extra`), and add its types to `lib/api/contracts.ts`
(via `lib/api/<id>-contracts.ts`) so `useAppData` / `useAppCommand` are typed.
Only names in a procedure map are reachable over HTTP; internal helpers and
job handlers are not.

## Jobs and the worker

The `jobs` table is the durable queue; the worker (`APP_PROCESS=worker`,
`scripts/worker.ts`) claims, runs and finalizes jobs with leases. Register a
new handler kind in `scripts/worker.ts`; a recurring schedule is a row of
`app_authz.job_schedules` inserted by the module's migration plus the same entry
in `server/jobs/schedules.ts` (never rewrite `schedule_jobs()`). Job kinds are versioned (`<module>.<verb>.v1`);
add a new version instead of changing the payload of an old one. Details:
`server/jobs/README.md`.

## Local stack

```bash
pnpm dev                              # from the root: stack up + migrate + bootstrap + next (127.0.0.1:3100) + worker
pnpm --filter @app/web stack:up       # only the services (docker compose up -d --wait)
pnpm --filter @app/web stack:down     # stop them; add -v to the compose command to drop the volumes
```

`apps/web/compose.yaml`: Postgres 17 on 56322 (`postgres` / `postgres`), a separate in-memory test Postgres on 56323 (`postgres-test`, what the test tiers use), Mailpit
(web 56324, SMTP 56325), MinIO (S3 API 56331, console 56332, `minioadmin`) and Dex
(issuer `http://127.0.0.1:56340/dex`, users in `dev/dex.yaml`, password `password`).
Ports are a fixed contract with `scripts/lib/test-environment.mjs` and `dev/dex.yaml`.
`pnpm dev` (`scripts/dev.mjs`) passes these values and fresh in-memory secrets itself;
nothing goes to a `.env` file. All mail lands in Mailpit (http://127.0.0.1:56324).
`DEV_WORKER=false pnpm dev` skips the worker. Demo data:
`pnpm --filter @app/web exec tsx scripts/seed-demo.ts` with the local
`DATABASE_URL` (see `server/jobs/README.md`).

## Command map

| Intent | Command |
| --- | --- |
| New migration from the schema | `pnpm db:generate` |
| Apply migrations with runtime grants | `pnpm db:migrate` (needs `APP_ENV`, `DATABASE_URL`; `pnpm dev` migrates on start) |
| Register catalog, first admin, CRM blueprint, identity key, bucket | `pnpm db:bootstrap` (needs `DATABASE_URL`; `pnpm dev` runs it on start) |
| Run the worker once | `pnpm --filter @app/web exec tsx scripts/worker.ts --once` |
| Unit tests (no services) | `pnpm test:unit` (same as `pnpm test`) |
| SQL tier (test Postgres 56323) | `pnpm test:database`; only `test/modules`: `pnpm test:modules` |
| Integration (S3/MinIO, OIDC/Dex, Mailpit) | `pnpm test:integration` |
| Everything (what CI runs) | `pnpm test:all` |
| Deploy migration (Coolify only) | `node start.mjs migrate`, then `node start.mjs bootstrap`, in the new web container before it starts (`MIGRATE_ON_START`, CI identity) |

## Tests

Module tests live in `apps/web/test/modules/<id>.test.ts` and run against the
local Postgres. Cover for every procedure: anonymous → `UNAUTHENTICATED`,
missing permission → `FORBIDDEN`, module disabled, flag off where one applies,
the happy path and its audit record. For jobs: the handler runs outside SQL,
a retry does not repeat the effect. `test/modules/migrations.test.ts` and
`database-grants.test.ts` catch a table missing from the inventory or a grant
that leaks.

Tiers are Vitest projects in `apps/web/vitest.config.ts`; every test file
belongs to exactly one. Real S3, the OIDC provider or Mailpit goes in
`test/integration`. Service tiers fail on missing prerequisites; never guard a
suite with `describe.skip`. See `docs/testing.md`.

## Deploys

A push to `develop`, `staging` or `production` makes Coolify build that branch for
the environment's web and worker apps. The new web container runs `start.mjs
migrate`, then `bootstrap`, with the CI identity before it starts (`MIGRATE_ON_START`;
Coolify's pre-deployment command would run in the old container); it takes traffic
once `/api/health` passes. A failed migration stops the start: the previous version
keeps running.
