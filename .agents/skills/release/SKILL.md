---
name: release
description: >-
  Run the full 7-phase production release lifecycle across Digimuza apps
  (anyidea and system-template client apps): cut release/X.Y.Z or hotfix/X.Y.Z,
  audit migrations & Infisical parity, hard-assert MAIL_PLAYGROUND=true on
  staging, run local gates + 1080p E2E video proofs, restore a fresh production
  DB copy onto staging, deploy & verify live staging UI + Mail Playground email
  and automation soak + Coolify/SigNoz logs & metrics, pause once for founder
  sign-off, then roll out to production with backup, rollback UUID, GitHub
  Release, and auto back-merge. Use when the user says "/release", "cut a
  release", "deploy to staging", "ship to production", "hotfix", or "rollback".
---

# Release — Production-Copy Staging Dress-Rehearsal & Audited Rollout

Ship changes from integration (`develop` or `main`) to `production` with **zero customer email leak risk**, real migration proof against a fresh production database copy on staging, live UI & Mail Playground soak verification, and **one** crisp Founder Release Sign-Off pause before touching production.

## Core Communication Rule (Zero Customer Leak Risk)

Every app built from `system-template` (including `anyidea`) MUST support a dev/staging **Mail Playground** (`MAIL_PLAYGROUND=true`, hard-enforced `APP_ENV !== "production"`):
- **Outbound capture:** Outbound emails sent *from* the system never leave the app — they are captured and inspectable in `/app/admin/testing/mail` (backed by private storage / DB, admin/super-gated).
- **Inbound injection:** Inbound test emails can be sent *to* the system from `/app/admin/testing/mail` through the **real** ingest/webhook → Postgres queue → worker → automation/AI → outbound reply pipeline.
- **Why this unlocks real-data staging:** Because staging runs with `MAIL_PLAYGROUND=true`, we can safely restore a **fresh production database copy** into staging and verify migrations, real data shapes, UI flows, email replies, and automations without ever emailing real customers.

## Subcommand Modes

| Invocation | Behavior |
|---|---|
| `/release` *(default)* | Full 7-phase lifecycle (`Phase 0 → Phase 6`), pausing **once** at **Phase 5** for founder sign-off before Phase 6 production rollout. |
| `/release hotfix` | Cut `hotfix/X.Y.Z` from `origin/production`, apply targeted fix(es), run full safety + prod-copy staging dress-rehearsal + soak (`Phases 0–5`), then roll out to production and auto back-merge to integration branch (`Phase 6`). |
| `/release staging` | Run `Phases 0–4` and stop with the complete Staging Verification Report (do not open or merge the production PR yet). |
| `/release prod` | Resume at `Phase 6` for an already-verified `release/X.Y.Z` or `hotfix/X.Y.Z` branch after explicit founder sign-off. |
| `/release rollback` | Immediately roll production web + worker back to the recorded known-good Coolify deployment UUIDs, verify `/api/health` + `/api/health/ready` + logs, document DB rollback steps if needed, and record a 2-line `LESSONS.md` entry. |

## Repo Auto-Detection (Portable Across All Digimuza Apps)

Never hardcode app names, URLs, or branch assumptions — detect them at the start of Phase 0:
1. **Integration branch (`<BASE>`):**
   - If `origin/develop` exists (`git show-ref --verify --quiet refs/remotes/origin/develop`) → `develop` (e.g., `anyidea`).
   - Otherwise → `main` (standard client apps built from `system-template`).
2. **Production branch:** `production`.
3. **Target URLs, Coolify UUIDs & Infisical project:** Resolve from `anyidea.json`, GitHub Actions variables (`gh variable list`), Infisical (`infisical secrets-manager projects get`), and Coolify (`coolify resource list` / `coolify app list --format json`).
4. **Local E2E runner:** If `anyidea.json` exists, use `anyidea e2e --full --video` (native `1920x1080` `.webm` videos in `e2e-artifacts/videos/`). Otherwise run `pnpm e2e` with video recording enabled.
5. **Optional repo hooks:**
   - In-app *"Kas naujo"* / *"What's new"* release notes (`pnpm ci:release-notes` if present in `package.json`).
   - `@digimuza/anyidea-cli` npm publish (`.github/workflows/anyidea-cli.yml`) when `packages/anyidea-cli/` changed in `origin/production..HEAD`.

## Hard Safety Rules (Non-Negotiable)

1. **NEVER print secrets:** Infisical audits compare **key names only** — never pass `--show-values`, never `cat` `.env`, never paste tokens/URLs-with-passwords into chat, PRs, commits, or logs. If a human-only credential is missing, call T3 Code's `request_secret` (never ask in plain chat).
2. **NEVER boot staging worker (or web) on a production DB copy without hard-asserting `MAIL_PLAYGROUND=true` on staging first:**
   - Stop the staging worker BEFORE restoring the production database copy.
   - Verify `MAIL_PLAYGROUND=true` is set in Infisical `staging` `/` (and `APP_ENV=staging`, NEVER `production`), AND verify the codebase hard-enforces `APP_ENV !== "production"` for Mail Playground.
   - If `MAIL_PLAYGROUND=true` is missing or cannot be verified on staging, **ABORT Phase 2 immediately** — never restore production customer data onto a staging environment that can send real mail.
3. **NEVER mutate production data during production verification:** Phase 6 production checks are strictly **read-only** (health/readiness endpoints, read-only page loads, logs/traces). Never create test records or send test emails in production.
4. **NEVER run local `docker build` or Docker-based `ci:e2e`:** Run local verification with `pnpm verify:fast`, `pnpm test:database`, and `anyidea e2e --full --video`; let Coolify / GitHub Actions build release Docker images.
5. **T3-native PR watching & zero polling:**
   - Always call `link_pull_request` immediately after opening or pushing to any PR.
   - When waiting on PR checks, the **parent thread** calls `watch_pull_request` and ends its turn (calling `unwatch_pull_request` before handing back to the user). Delegated children NEVER call `watch_pull_request`.
   - Never run `gh pr checks --watch`, `sleep` polling loops, or blocking 600s `gh run watch`.
6. **THE ONE PAUSE (Phase 5):** Execute Phases 0–4 autonomously until staging is 100% green (stopping earlier ONLY if a hard safety gate, unrecoverable failure, or missing secret blocks progress). Never merge to `production` without explicit founder sign-off.
7. **Environment isolation:** `staging` and `prod` NEVER share a database, S3 bucket, S3 key, OIDC client, session secret, or encryption key.

See `references/release-checklist.md` for copy-pasteable commands, SQL health queries, and the Phase 5 Sign-Off template.

---

## Phase 0 — Cut, Diff Review & Safety Preflight

1. **Sync & cut branch:**
   - Fetch `origin` with tags (`git fetch origin --tags --prune`) and verify a clean working tree.
   - Cut the branch using `pnpm release:cut`:
     - Standard release: `pnpm release:cut <major|minor|patch|X.Y.Z>` → cuts `release/X.Y.Z` from `origin/<BASE>` (`origin/develop` or `origin/main`) and bumps root `package.json` + `apps/web/package.json`.
     - Hotfix: `pnpm release:cut hotfix [patch|X.Y.Z]` → cuts `hotfix/X.Y.Z` from `origin/production`, bumps versions, then cherry-pick or commit the targeted fix(es).
2. **Review full release diff (`origin/production..HEAD`):**
   - Inspect commit log, merged PRs, touched modules, and net LOC (`git log --oneline origin/production..HEAD`, `git diff --stat origin/production..HEAD`).
   - Identify all user-facing changes (for LT + EN release notes) and high-risk areas (auth/RLS, worker/queues, email/ingest, billing/quoting, migrations).
3. **Audit SQL migrations (`apps/web/drizzle/`):**
   - List every SQL migration added since `origin/production` (`git diff --name-only origin/production..HEAD -- 'apps/web/drizzle/*.sql'`).
   - Classify each migration (refer to `database-migrations-sql-migrations` skill):
     - **Additive / zero-downtime safe** (new tables, nullable columns, `CREATE INDEX CONCURRENTLY`, new RLS policies) vs.
     - **Destructive / locking / stateful** (column drops/renames, `NOT NULL` without default, table rewrites, data backfills).
   - Verify Drizzle journal order, RLS enablement, `table-inventory` / `table-policy`, and document the exact rollback plan before touching staging.
4. **Audit Infisical key-name parity (`dev` / `staging` / `prod`):**
   - Using the `infisical` skill (key names ONLY — NEVER values), diff keys across `dev`, `staging`, and `prod` in `/` and `/ci` against `.env.example` and newly referenced `process.env.*` / config schema keys in `origin/production..HEAD`.
   - Flag any missing `staging` or `prod` key upfront (using `request_secret` if a human-only secret value is needed).
5. **Hard-assert `MAIL_PLAYGROUND=true` and non-prod-only `TEST_AUTH_SECRET`:**
   - Confirm `MAIL_PLAYGROUND` key exists in Infisical `staging` `/` and is configured as `true` for staging (and NOT enabled in `prod`).
   - Confirm `TEST_AUTH_SECRET` (optional `TEST_AUTH_EMAILS`) is set ONLY in `dev`/`staging` and is **NEVER** present in Infisical `prod` `/` (the app refuses to boot in `production` if `TEST_AUTH_SECRET` is set, and returns `404` on `/api/auth/test-session`).
   - Confirm the app enforces both `MAIL_PLAYGROUND` and `POST /api/auth/test-session` ONLY when `APP_ENV !== "production"`.
6. **Cross-model release diff review (1 focused pass):**
   - Call `orchestrator_capabilities` once, then dispatch **1 parallel read-only `delegate_task` round** across distinct models (`claude-opus-5-5`, `gpt-6.2-astra`, `gemini-4-argon` — minimum 2 distinct models if quota limits one).
   - Scope strictly to `origin/production..HEAD`: migration/downtime hazards, data loss, auth/RBAC/RLS gaps, missing env vars, customer email leak paths, worker/queue deadlocks, and regressions. Forbid style nitpicks and `/10` scores.
   - Fix any concrete blockers directly on `release/X.Y.Z` (or `hotfix/X.Y.Z`) in **one** focused pass.

---

## Phase 1 — Full Local Gate + 1080p Video Proof Pack

Run synchronously in-turn (never local `docker build` or Docker-based `ci:e2e`):
1. `pnpm verify:fast` (`pnpm lint && pnpm typecheck && pnpm test:unit` — including `repo-guards.test.ts` and migration journal tests).
2. `pnpm test:database` (real Postgres migrations, RLS, module tests).
3. `anyidea e2e --full --video` (native `1920x1080` `.webm` proof videos saved under `e2e-artifacts/videos/` covering changed & core user journeys; fall back to `pnpm e2e` when no `anyidea.json`).
4. Confirm 100% green and record exact paths to the key `1920x1080` `.webm` proof videos for Phase 5.

---

## Phase 2 — Production DB Copy → Staging Deploy

Run the real migrations and new release against **real production data shape** safely on staging:

1. **Stop staging worker first:**
   - Verify Coolify access (`coolify context verify`) and stop the staging worker container (`coolify app stop <staging-worker-uuid>`) so no old worker runs against the DB during restore or before `MAIL_PLAYGROUND=true` is verified.
2. **Double-check `MAIL_PLAYGROUND=true` on staging (Hard Gate):**
   - Re-confirm `MAIL_PLAYGROUND=true` is active in staging Infisical `/` and `APP_ENV=staging`. **Do NOT proceed to Step 3 if unverified.**
3. **Restore fresh production DB copy into staging DB:**
   - Take a fresh logical dump from production Postgres (`pg_dump --format=custom --no-owner --no-privileges`) and restore into staging Postgres (`pg_restore --clean --if-exists --no-owner --no-privileges`), ensuring staging roles/privileges remain intact and zero prod-only secrets or external webhook endpoints point back at prod.
   - Never print database URLs, passwords, or customer PII to chat/logs.
4. **Push `release/X.Y.Z` (or `hotfix/X.Y.Z`) to `origin`:**
   - `git push -u origin <release-branch>` triggers `.github/workflows/deploy.yml`.
   - `coolify-deploy.mjs` points staging web + worker apps to `<release-branch>`, deploys **web** first (running `start.mjs migrate` + `bootstrap` against the restored production DB copy), verifies `/api/health`, deploys **worker**, verifies worker stability, and checks `/api/health/ready`.
5. **Track Deploy & Verify Staging Health/Readiness:**
   - Track the GitHub Actions `Deploy` run cleanly (`gh run list --workflow=deploy.yml --branch <release-branch> --limit 1`; inspect `--log-failed` immediately if anything fails).
   - Verify:
     - `GET <STAGING_URL>/api/health` → HTTP `200`, `status: "ok"`, `revision` matches `HEAD` commit SHA.
     - `GET <STAGING_URL>/api/health/ready` → HTTP `200` (migrations applied, worker heartbeat fresh; note warning only if an older app has not yet implemented `/api/health/ready`).

---

## Phase 3 — Live Staging Login, Visual & Interactive Verification

Verify the running staging release directly against the restored production-shaped data:
1. **Sign in automatically via non-prod `POST /api/auth/test-session`:**
   - Pull `TEST_AUTH_SECRET` from Infisical `staging` `/` directly into a shell/Playwright variable (NEVER echo or print it) and send **1 POST call** to `<STAGING_URL>/api/auth/test-session` with header `x-test-auth-secret` and JSON body `{"email":"<allowlisted-email>","deviceLabel":"Release Verification"}` (an email in staging `TEST_AUTH_EMAILS` or `SUPER_USER_EMAILS`).
   - Because `issueTestSession` reuses existing `oidc` identities and admits via `app_commands.admit`, this issues a genuine 2-hour signed `HttpOnly` Better Auth session cookie immediately — even right after restoring a fresh production DB copy — with zero passkey/IdP friction.
   - Verify `GET <STAGING_URL>/api/auth/session` returns `200` with the expected actor (see `references/release-checklist.md` for `curl` and Playwright examples).
2. Inspect both **desktop (`1440px`)** and **mobile (`390px`)** viewports.
3. Click through **every changed flow + core journeys** on real prod-shaped data:
   - Verify data rendering, empty/error states, module gating, and RBAC boundaries.
   - Verify interactive state changes and **page-reload persistence**.
4. Capture live staging screenshots (desktop + mobile) and `1920x1080` live staging video proof of key journeys.
5. Assert **`0` console errors, `0` React hydration warnings, `0` uncaught exceptions/promise rejections, and `0` unexpected 4xx/5xx responses**.

---

## Phase 4 — Live Mail Playground Soak, Automations, Logs & Metrics on Staging

Verify email pipelines, background jobs, automations, and observability end-to-end on staging:
1. **Open `<STAGING_URL>/app/admin/testing/mail`** using the authenticated staging session from `POST /api/auth/test-session` (confirm admin/super auth gating and confirm `/api/rpc/*` works with the issued cookie jar).
2. **Send a structured inbound test batch INTO the system:**
   - New inquiry / form submission / notification trigger
   - Threaded reply to an existing conversation/record
   - Edge cases (HTML body, attachment, Lithuanian diacritics / UTF-8, unrecognized sender)
   - Confirm each email traverses the **real** ingest/webhook → Postgres queue → worker → automation/AI → outbound reply pipeline.
3. **Verify outbound emails captured FROM the system:**
   - Confirm every expected outbound reply/notification appears inside `/app/admin/testing/mail` with accurate recipients, subjects, rendered HTML/text, and headers — proving `MAIL_PLAYGROUND=true` intercepted 100% of outbound mail with **zero** real customer emails sent.
4. **Verify automations & worker job health:**
   - Inspect worker/job queue health on staging: assert **`0` failed/dead jobs**, **`0` expired/stuck leases**, fresh worker heartbeat, and expected automation runs succeeded cleanly.
5. **Inspect Coolify logs & OTel / SigNoz telemetry:**
   - Check `coolify app logs <staging-web-uuid> -n 200` and `coolify app logs <staging-worker-uuid> -n 200` (plus Postgres logs for migration/lock warnings).
   - Check OTel / SigNoz traces & metrics for staging (`0` unhandled exceptions, healthy DB/RPC latencies, clean worker spans).
   - If any bug appears, fix on `release/X.Y.Z`, push, re-verify on staging, and re-run affected checks until staging is 100% green.

---

## Phase 5 — Founder Release Sign-Off Package (THE ONE PAUSE)

**Only notify the founder once Phases 0–4 are completely green and staging looks great.**

Present one crisp, self-contained **Release Sign-Off Package** containing:
1. **Release Header:** Version `vX.Y.Z`, branch (`release/X.Y.Z` or `hotfix/X.Y.Z`), commit range (`origin/production..HEAD`), PR/commit count, net LOC (`+added / -deleted`).
2. **Client-Ready Release Notes (LT + EN):** Plain business language suitable for customers and *"Kas naujo"* (no internal ticket jargon or stack internals).
3. **Visual & Video Proof Pack:**
   - Embedded Full HD `1920x1080` `.webm` proof videos (`![journey](/abs/path/video.webm)`) from local full E2E + live staging
   - Desktop (`1440px`) and mobile (`390px`) live staging screenshots
4. **Production-DB Migration & Parity Proof:**
   - Migrations executed on staging against real prod DB copy (names, classification, timing, `0` errors, rollback plan)
   - Infisical key-name parity (`dev` / `staging` / `prod`) status + `MAIL_PLAYGROUND=true` confirmed on staging
5. **Mail Playground & Automation Soak Results:**
   - Inbound scenarios injected → outbound emails captured in `/app/admin/testing/mail` (`0` real emails leaked)
   - Automations & worker health (`0` failed/dead jobs, `0` expired leases)
6. **Logs, Metrics & Cross-Model Review Summary:**
   - Coolify web/worker/DB log check + SigNoz/OTel trace summary
   - Distinct models consulted in Phase 0 diff review and concrete findings resolved
7. **Live Staging URL:** `<STAGING_URL>` for optional founder spot-check.

**Pause cleanly and ask the founder to reply with one of:**
- **`ship to production`** → execute Phase 6
- **`fix X on release/X.Y.Z`** → apply fix on the release branch, re-deploy & re-verify staging, then re-present delta
- **`abort`** → close/discard release branch without touching production, clean up worktree

---

## Phase 6 — Production Rollout, Verification & Close-Out

Execute **only after explicit founder sign-off** (`ship to production` or `/release prod`):

1. **Pre-Rollout Safety Snapshot & Rollback Anchor:**
   - Trigger/verify a fresh **production database backup** before deploying (`pg_dump` to Hetzner S3 backup prefix / verified backup target).
   - Record the current known-good production **Coolify deployment UUIDs** for both web and worker (`coolify app deployments list <prod-web-uuid>` and `<prod-worker-uuid>`) so `/release rollback` is 1 command away.
2. **Open & Merge Release PR (`release/X.Y.Z` or `hotfix/X.Y.Z` → `production`):**
   - Open PR against `production` containing the LT + EN release notes and staging proof summary.
   - Immediately call **`link_pull_request`**.
   - If remote checks exist, call **`watch_pull_request`** and end turn to wait cleanly (never poll).
   - Merge the PR into `production` (regular merge commit so `production` history preserves the release PR for `release-tag.mjs`).
3. **Track Production Deploy:**
   - Track `.github/workflows/deploy.yml` on `production` cleanly (`gh run list --workflow=deploy.yml --branch production --limit 1`).
   - If deploy fails, inspect `--log-failed` + Coolify logs immediately and execute `/release rollback` if production is impacted.
4. **Strictly Read-Only Production Verification:**
   - `GET <PROD_URL>/api/health` → HTTP `200`, `status: "ok"`, `revision` matches deployed `production` HEAD SHA.
   - `GET <PROD_URL>/api/health/ready` → HTTP `200` (migrations applied, worker heartbeat fresh).
   - Perform **read-only** production smoke check (verify login/key screens load cleanly with `0` console/5xx errors; **NEVER** create/mutate customer data or send test mail in prod).
   - Inspect Coolify prod web + worker logs and SigNoz/OTel telemetry for `0` startup/runtime errors.
5. **Confirm Release Artifacts & Repo Hooks:**
   - Confirm git tag `vX.Y.Z` was created on the deployed production commit by `release-tag.mjs`.
   - Confirm the **GitHub Release** (`vX.Y.Z`) exists (`gh release view vX.Y.Z`), and polish its body with the approved LT + EN release notes if needed (`gh release edit vX.Y.Z --notes-file ...`).
   - **Repo hooks:**
     - Verify *"Kas naujo"* / in-app release notes if configured (`pnpm ci:release-notes`).
     - If `packages/anyidea-cli/` changed since the previous production release, trigger `.github/workflows/anyidea-cli.yml` (`publish=true`, exact `version`) or confirm with founder before publishing `@digimuza/anyidea-cli`.
6. **Auto Back-Merge & Cleanup:**
   - Confirm `deploy.yml` automatically back-merged `production` → `<BASE>` (`develop` or `main`). If branch protection or conflicts caused `deploy.yml` to open a back-merge PR instead, link it (`link_pull_request`), resolve any minor conflicts (e.g. `package.json` version), verify `pnpm verify:fast`, and merge it cleanly so `<BASE>` stays in sync with `production`.
   - Remove temporary release worktree and local release branch (`git worktree remove` / `git branch -d`).
   - Call **`unwatch_pull_request`** on any watched PR before final handback.
   - Post the final **Production Release Complete** report (version `vX.Y.Z`, GitHub Release URL, live prod `/api/health` revision, recorded rollback deployment UUIDs, and back-merge confirmation).

---

## Rollback Runbook (`/release rollback`)

If production shows errors, failed readiness, or regressions after rollout:
1. **Immediate code rollback (Coolify):** Redeploy the previously recorded known-good production deployment UUIDs for **web** and **worker** via Coolify UI/CLI (ask/confirm if invoked outside an active incident).
2. **Verify recovery:** Confirm `<PROD_URL>/api/health` reports the prior known-good `revision`, `/api/health/ready` returns `200`, and Coolify/SigNoz error rates drop to `0`.
3. **Database compatibility:** Because additive migrations follow expand-contract, old code should run cleanly against the migrated schema. Only restore the pre-deploy production DB backup if a destructive/corrupting migration occurred — and **always** require explicit founder confirmation before any production DB restore.
4. **Post-incident hygiene:** Document root cause + prevention in `LESSONS.md` (2-line rule) and add a regression test before cutting the next release.
