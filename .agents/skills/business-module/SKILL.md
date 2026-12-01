---
name: business-module
description: >-
  Design and build a reusable business module for digimuza client apps
  (system-template): manifest, permissions, subroles, flags, Drizzle tables
  with RLS, server services and procedures, Next.js pages with useAppData,
  LT/EN strings, tests. Use when the user asks to add a module or feature area
  (finance, CRM, documents, reporting…), or to make existing backend logic
  reusable.
---

# Reusable business module

A module is written once and installed in many client apps. Treat each one like
a library with a stable contract, not like app code. Backend details (schema,
migrations, RLS, jobs, tests): the `postgres` skill.

## Rules

- **Stable contract.** The module ID and every permission ID
  (`module:object:action`) never change meaning. Add new IDs; deprecate old
  ones. Existing subroles never gain permissions automatically.
- **No client specifics.** No client names, domains, IDs or branches in module
  code. Per-client differences are configuration: env keys, feature flags,
  roles composed from the module's subroles, `@app/brand`.
- **Depend on the platform's public API** (`@app/platform/*`) and the app's
  runtime (`server/runtime/context.ts`). No imports from another business
  module's services; declare `dependsOn` if you need one (it never grants its
  permissions).
- **Generic code goes to `packages/platform`**, not into the module.
- **Server enforces, UI hints.** Every procedure guards with `requirePermission`
  first; pages use `requireSession({ permission })` and `<Can>` / `useCan`.
- Business modules register **disabled**; only a Super enables them. Exception: an app may list core modules in
  `ENABLED_ON_INSTALL` (`server/modules/system/install-defaults.ts`), which bootstrap enables only when it first
  creates their row (Anyidea: `delivery`, `console`). And `DEVELOPMENT_DEFAULTS` (same file): with
  `APP_ENV=development` only, bootstrap switches listed modules and flags on once per database (marker
  `developmentDefaults`), so the team sees work in progress on dev while staging and production stay off.

## Shape

| Part | Where |
| --- | --- |
| Manifest: id, kind `business`, name, description, permissions, initial subroles, feature flags, `dependsOn` | `apps/web/modules/<id>.ts` (`defineModule` from `@app/platform/modules`, a `<Id>Permissions` map); or `packages/<id>/src/manifest.ts` when the module is a package (`packages/crm`) |
| Install | add it to `appModules` in `apps/web/modules/index.ts` |
| Pure domain logic (validation, calculations, field types, renderers) | optional package `packages/<id>` (`@digimuza/<id>`), no database or Next imports, own unit tests |
| Tables | `apps/web/server/modules/<id>/schema.ts` on `appSchema`, `.enableRLS()`, indexes for every query; export from `server/db/schema.ts`; list in `server/modules/database-authorization/table-inventory.ts`; `pnpm db:generate` |
| Services | `server/modules/<id>/service.ts`: guard → object checks → write → `recordAudit`, return `operationId`; provider calls only in jobs |
| Procedures | `server/modules/<id>/procedures.ts`: `module.verb` → `query` / `mutation`, Zod input; wire into `extra` in `server/application.ts` |
| Contracts for the browser | `lib/api/<id>-contracts.ts`, added to `lib/api/contracts.ts` |
| Jobs | handlers in `scripts/worker.ts`, schedules in `server/jobs/recurring.ts` |
| Pages | `app/app/<id>/`: server `page.tsx` with `requireSession({ permission })` and optional `prefetchAppQuery`; client views with `useAppData("<id>.list", args)` and `useAppCommand("<id>.create")`; nav entry in `components/app/nav-model.tsx` (the sidebar and the command palette both render it) |
| Strings | keys `<id>.…` in `lib/i18n/messages.ts` or a `lib/i18n/<id>-messages.ts` it imports, `lt` and `en` |
| Tests | `apps/web/test/modules/<id>.test.ts` (Postgres), package unit tests, an e2e route in `e2e/` (route coverage fails without one) |

`apps/web/modules/delivery.ts` with `server/modules/delivery/*` is the reference
for an app module; `packages/crm` with `server/modules/crm/*` for a package module.

## Feature flags

Declare them in the manifest (`featureFlags: [{ id: "<id>:part", default: true }]`).
Check them in the service *in addition to* the permission; a flag never grants
access. Pages can require one with `requireSession({ flag })`.

## AI tools

A module exposes actions to the assistant in `server/modules/ai/<id>-tools.ts`
and adds them to the catalog in `server/modules/ai/tools.ts`:

- id `module.verb_object` (`delivery.list_projects`); a description for the model.
- The tool's permission is the module's own, never `ai:chat:use`.
- Anything that writes needs approval: the person approves each call.
- The handler reuses the module's service and **validates everything before
  its first write**; failed writes roll back to a savepoint, the audit stays.
- Tool routing (`server/modules/ai/routing.ts`) groups tools by their id prefix,
  so keep the `module.` prefix.

## Checklist

1. Linear issue (`linear` skill), `feature/DIG-…` branch.
2. Manifest with permissions and at least one read-only and one full subrole; add to `appModules`.
3. Tables with RLS, indexes, inventory entry; `pnpm db:generate`; read the SQL.
4. Services: guard → object checks → write → audit, `operationId`; side effects through jobs.
5. Procedures wired in `server/application.ts`; contracts in `lib/api`.
6. Agent support: procedures work with an API key actor where agents should act.
7. Pages, empty states and errors through `useAction` / `useAppCommand` (toasts show the operation ID); all strings in both languages.
8. Tests: unauthenticated, forbidden, disabled module, flag off, happy path, audit. With AI tools: permission filter, approval, validation before write.
9. `pnpm dev` registers the catalog on start (`pnpm db:bootstrap`); releases do it in `start.mjs bootstrap`. A Super enables the module under *Moduliai*.
