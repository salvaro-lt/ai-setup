---
name: kickstart
description: >-
  Provision a new client system's whole infrastructure from system-template: GitHub repo with
  develop / staging / production branches, Infisical project + machine identities + secrets
  (database roles, OIDC client, S3 bucket keys), a Postgres database per environment (dev,
  staging, production), Coolify web and worker apps built from each branch with a push webhook,
  self-hosted n8n per environment. Use when the user wants to
  start, set up, kick start, bootstrap or provision a new client/app/project, add its infra or
  environments, or tear down a test client.
---

# Kickstart a client system

Provisioning moved out of this template to **https://console.digimuza.ai** (repo `digimuza/console`):
the wizard there runs the kickstart engine (`packages/kickstart`). The engine itself now lives in this
repository too, as `packages/kickstart` (`@digimuza/kickstart`, ported from `digimuza/console`), so a
terminal run here works the same way.

- **Wizard:** console.digimuza.ai → *Naujas klientas* → name and slug → **Plan** (no changes) →
  **Kurti** (create or complete; re-running is safe and resumes after a failure). The client page
  has *Planas*, *Kurti / tęsti* and *Ištrinti…* (test clients only; type the slug to confirm).
- **Terminal:** `pnpm kickstart plan|up|down <app>`, in a checkout of `digimuza/console` or of this
  repository (the same engine, the same command).

## Hard rules

- Show the plan and ask before *Kurti*: it creates a GitHub repo, three databases, storage buckets and
  resources on the production server. Approval for one app is not approval for another.
- Delete only test clients the user names, and only with their yes. Delete removes only what kickstart
  recorded as created. Deleting an environment's database or bucket deletes its data and files for good.
- Never print secret values; check key names and HTTP statuses.

## What a client needs (per app `acme`)

| Where | What |
| --- | --- |
| GitHub | private `digimuza/acme` from `digimuza/system-template`; branches `develop` (default) → `staging` → `production`; read-only deploy key; push webhook to Coolify |
| Infisical | project `acme` (`dev`, `staging`, `prod`, each with `/ci`); identities `acme-runtime` (`/`) and `acme-ci` (`/`, `/ci`); app config, generated secrets, `OIDC_*`, `S3_*` + `PRIVATE_STORAGE_BUCKET`, n8n keys |
| Postgres | one database per environment (`acme-dev`, `acme-staging`, `acme-production`), roles `app_runtime` (`DATABASE_URL`) + NOLOGIN `app_authority` and the migrator (`MIGRATION_DATABASE_URL` in `/ci`) |
| Storage | one private S3 bucket and key pair per environment (Hetzner Object Storage or MinIO) |
| Identity provider | an OIDC client per environment at the client's IdP, redirect `<SITE_URL>/api/identity/callback/oidc`, post-logout `<SITE_URL>/sign-in` (see the `auth` skill) |
| Coolify | project `acme`, environments `dev` / `staging` / `production`, each with web `acme-<env>` (Dockerfile from the env's branch, `/api/health`, migrates on start: `MIGRATE_ON_START`) and worker `acme-<env>-worker`, and n8n `acme-n8n-<env>` |

Hosts: `acme.dev.digimuza.ai`, `acme.staging.digimuza.ai`, `acme.digimuza.ai`. After creation: brand the
app (`packages/brand`) and push to `develop`; see README → Releasing.

The template no longer uses Supabase: the env names the app reads are in `apps/web/.env.example`.
If the console's engine still creates Supabase projects or writes `SUPABASE_*` keys, it is out of
date with this template; fix it in `digimuza/console`, not here.
