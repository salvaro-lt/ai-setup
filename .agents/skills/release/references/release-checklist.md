# Release Verification Checklist & Command Reference

Copy-pasteable operational reference for the `/release` skill. Portable across `anyidea` (`develop`) and `system-template` client apps (`main`). **Never print secret values or paste tokens into chat, PRs, or logs.**

---

## 0. Repo Auto-Detection & Phase 0 Preflight

```sh
# 1. Detect base integration branch (develop vs main)
BASE_BRANCH=$(git show-ref --verify --quiet refs/remotes/origin/develop && echo develop || echo main)
echo "Base integration branch: $BASE_BRANCH"

# 2. Fetch latest refs & tags, confirm clean worktree
git fetch origin --tags --prune
git status --short

# 3. Cut release or hotfix branch (bumps root package.json + apps/web/package.json)
pnpm release:cut minor                 # -> release/X.Y.0 from origin/$BASE_BRANCH
# pnpm release:cut patch               # -> release/X.Y.Z from origin/$BASE_BRANCH
# pnpm release:cut 1.4.0               # -> release/1.4.0 from origin/$BASE_BRANCH
# pnpm release:cut hotfix              # -> hotfix/X.Y.(Z+1) from origin/production
# pnpm release:cut --dry-run minor     # preview without creating branch

# 4. Inspect full release diff & SQL migrations since production
git log --oneline origin/production..HEAD
git diff --stat origin/production..HEAD
git diff --name-only origin/production..HEAD -- 'apps/web/drizzle/*.sql'
```

### Infisical Key-Name Parity Audit (Names ONLY — Never Values)

```sh
export PATH=$HOME/.local/bin:$PATH
export INFISICAL_DOMAIN=https://infiscal.digimuza.ai/api

# Compare key names across dev, staging, prod for "/" and "/ci"
for secret_path in "/" "/ci"; do
  echo "=== Infisical path: $secret_path ==="
  for env in dev staging prod; do
    infisical secrets-manager secrets get \
      --projectId "$INFISICAL_PROJECT_ID" --env "$env" --path "$secret_path" -o json \
      | node -e 'const s = JSON.parse(require("fs").readFileSync(0,"utf8")); console.log(s.map(x=>x.secretKey).sort().join("\n"))' \
      > "/tmp/infisical-${env}-$(echo "$secret_path" | tr '/' '_').keys"
  done
  diff -u "/tmp/infisical-dev-$(echo "$secret_path" | tr '/' '_').keys" \
          "/tmp/infisical-staging-$(echo "$secret_path" | tr '/' '_').keys" || true
  diff -u "/tmp/infisical-staging-$(echo "$secret_path" | tr '/' '_').keys" \
          "/tmp/infisical-prod-$(echo "$secret_path" | tr '/' '_').keys" || true
done
rm -f /tmp/infisical-*.keys
```

### Hard Assert: `MAIL_PLAYGROUND=true` & Non-Prod-Only `TEST_AUTH_SECRET`

- [ ] `MAIL_PLAYGROUND` key exists in Infisical `staging` `/` (and is set to `true` for staging; **NOT** enabled in `prod`).
- [ ] `TEST_AUTH_SECRET` (optional `TEST_AUTH_EMAILS`) exists ONLY in `dev`/`staging` and is **NOT** set in Infisical `prod` `/` (production refuses boot if set and returns `404` on `/api/auth/test-session`).
- [ ] `APP_ENV` is `staging` on staging and `production` on prod.
- [ ] Codebase hard-enforces `APP_ENV !== "production"` for both Mail Playground and `POST /api/auth/test-session`.
- [ ] Phase 0 cross-model release diff review completed (1 parallel read-only round, ≥ 2 distinct models, concrete blockers fixed).

---

## 1. Phase 1 — Full Local Gate + 1080p Video Proof Pack

```sh
pnpm verify:fast
pnpm test:database
anyidea e2e --full --video     # native 1920x1080 .webm proof videos in e2e-artifacts/videos/
# Fallback for repos without anyidea.json: pnpm e2e
```

- [ ] `pnpm verify:fast` green (`lint`, `typecheck`, `test:unit`, `repo-guards.test.ts`).
- [ ] `pnpm test:database` green against real Postgres.
- [ ] `anyidea e2e --full --video` green and key `1920x1080` `.webm` proof paths collected.

---

## 2. Phase 2 — Production DB Copy → Staging Deploy

```sh
export PATH=$HOME/.local/bin:$PATH
coolify context verify

# 1. Stop staging worker BEFORE DB restore
coolify app stop "$STAGING_WORKER_UUID"

# 2. Hard-confirm MAIL_PLAYGROUND=true on staging BEFORE restoring prod DB
#    (verify via Infisical staging / + Coolify app env names; ABORT if missing/false)

# 3. Restore fresh logical prod DB copy into staging DB (never echo credentials)
#    Run via operator DB tunnel / server context:
#    pg_dump "$PROD_MIGRATION_DATABASE_URL" --format=custom --no-owner --no-privileges -f "$TMP_DUMP"
#    pg_restore --dbname="$STAGING_MIGRATION_DATABASE_URL" --clean --if-exists --no-owner --no-privileges "$TMP_DUMP"
#    rm -f "$TMP_DUMP"

# 4. Push release/hotfix branch -> triggers .github/workflows/deploy.yml -> Coolify staging web + worker
git push -u origin "$(git branch --show-current)"

# 5. Track Deploy workflow (non-blocking check; inspect --log-failed on failure)
gh run list --workflow=deploy.yml --branch "$(git branch --show-current)" --limit 1

# 6. Verify staging /api/health (exact SHA) + /api/health/ready
curl -fsS "${STAGING_URL%/}/api/health"
curl -fsS "${STAGING_URL%/}/api/health/ready" || echo "WARN: /api/health/ready not implemented or unavailable"
```

- [ ] Staging worker stopped before DB restore.
- [ ] `MAIL_PLAYGROUND=true` hard-confirmed on staging before DB restore.
- [ ] Production DB copy restored cleanly into staging DB.
- [ ] Staging web migrated on start against real prod data shape (`0` migration errors).
- [ ] `<STAGING_URL>/api/health` returns `200`, `status: "ok"`, and exact `revision` = `HEAD` SHA.
- [ ] `<STAGING_URL>/api/health/ready` returns `200` with fresh worker heartbeat.

---

## 3. Phase 3 — Live Staging Login, Visual & Interactive Verification

### Automated Staging Sign-In via `POST /api/auth/test-session` (Never Print Secret)

Works immediately after restoring a fresh production DB copy (no passkeys, reuses existing `oidc` subject or admits an allowlisted email in `TEST_AUTH_EMAILS` / `SUPER_USER_EMAILS` with a 2-hour signed `HttpOnly` Better Auth cookie):

```sh
# Pull TEST_AUTH_SECRET from staging Infisical into a local variable (NEVER echo it)
export PATH=$HOME/.local/bin:$PATH
export INFISICAL_DOMAIN=https://infiscal.digimuza.ai/api
TEST_AUTH_SECRET=$(infisical secrets-manager secrets get TEST_AUTH_SECRET \
  --projectId "$INFISICAL_PROJECT_ID" --env staging --path / --plain --silent)

# 1-POST curl sign-in -> cookie jar for /api/auth/session, /api/rpc/*, and Mail Playground checks
COOKIE_JAR=$(mktemp)
curl -fsS -c "$COOKIE_JAR" -X POST "${STAGING_URL%/}/api/auth/test-session" \
  -H "content-type: application/json" \
  -H "x-test-auth-secret: ${TEST_AUTH_SECRET}" \
  -d "{\"email\":\"${STAGING_TEST_EMAIL}\",\"deviceLabel\":\"Release Verification\"}" \
  | node -e 'const r = JSON.parse(require("fs").readFileSync(0,"utf8")); console.log("Signed in:", r.session?.actor)'

# Confirm GET /api/auth/session succeeds with the issued cookie jar
curl -fsS -b "$COOKIE_JAR" "${STAGING_URL%/}/api/auth/session" > /dev/null && echo "Session active"
```

```ts
// Playwright: sign a BrowserContext into live staging in 1 POST call
const res = await context.request.post(`${stagingUrl}/api/auth/test-session`, {
  headers: { "x-test-auth-secret": process.env.TEST_AUTH_SECRET! },
  data: { email: process.env.STAGING_TEST_EMAIL!, deviceLabel: "Release Playwright" },
})
expect(res.ok()).toBe(true)
// context now holds the signed HttpOnly Better Auth session cookie for all page.goto() & /api/rpc/* calls
```

- [ ] Signed in to live `<STAGING_URL>` via `POST /api/auth/test-session` (without ever printing `TEST_AUTH_SECRET`) and verified `GET /api/auth/session` returns `200`.
- [ ] Inspected desktop (`1440px`) and mobile (`390px`) layouts (`0px` horizontal overflow).
- [ ] Exercised all changed features + core journeys, verifying UI state changes and page-reload persistence.
- [ ] Captured live staging desktop + mobile screenshots and key `1920x1080` video proof.
- [ ] Confirmed `0` console errors, `0` React hydration warnings, `0` uncaught exceptions, `0` unexpected 4xx/5xx responses.

---

## 4. Phase 4 — Live Mail Playground Soak, Automations, Logs & Metrics

### Mail Playground Soak Matrix (`/app/admin/testing/mail`)

Use the same authenticated staging Playwright context / `$COOKIE_JAR` from Phase 3 (`POST /api/auth/test-session`) to open `/app/admin/testing/mail` and exercise `/api/rpc/*`.

| Scenario | Inbound Action | Expected Pipeline & Outbound Proof |
|---|---|---|
| New inquiry / form | Inject fresh external email | Ingested → queued → worker processed → record/automation triggered → outbound reply captured in `/app/admin/testing/mail` |
| Threaded reply | Inject reply with `In-Reply-To` / `References` | Attached to existing thread/record (no duplicate record) → expected follow-up / notification captured |
| Edge case | Inject HTML + attachment + LT diacritics (`ąčęėįšųūž`) | Clean UTF-8 parsing, private S3 attachment stored, zero worker crashes |
| Zero leak proof | Check Mail Playground outbound tab + logs | 100% outbound mail captured locally in Mail Playground; `0` SMTP/Resend external sends |

### Worker, Queue & Telemetry Checks

```sh
# Coolify staging web + worker logs
coolify app logs "$STAGING_WEB_UUID" -n 200
coolify app logs "$STAGING_WORKER_UUID" -n 200
```

- [ ] `/app/admin/testing/mail` admin/super-gated (403/404 for non-admin roles).
- [ ] All soak scenarios passed end-to-end through real ingest → Postgres queue → worker → automation/AI → Mail Playground outbound capture.
- [ ] Worker health verified: **`0` failed/dead jobs**, **`0` expired/stuck leases**, fresh heartbeat.
- [ ] Coolify web, worker, and Postgres logs reviewed (`0` unhandled exceptions or lock timeouts).
- [ ] OTel / SigNoz traces & metrics reviewed (`0` error spikes or broken spans).

---

## 5. Phase 5 — Founder Release Sign-Off Template (THE ONE PAUSE)

```markdown
## Release Sign-Off Ready: `vX.Y.Z` (`release/X.Y.Z`)

- **Live Staging:** <STAGING_URL>
- **Diff:** `origin/production..HEAD` (<N> commits, +<A> / -<D> lines)

### Release Notes (LT)
- ...

### Release Notes (EN)
- ...

### Proof Videos (`1920x1080`) & Screenshots
![Local E2E Proof](/abs/path/to/local-1080p.webm)
![Staging Live Proof](/abs/path/to/staging-1080p.webm)

### Verification Summary
- **Local Gate:** `pnpm verify:fast` ✅ | `pnpm test:database` ✅ | `anyidea e2e --full --video` ✅
- **Prod-DB Copy Staging Migration:** <N> migration(s) applied cleanly against fresh prod DB copy (`MAIL_PLAYGROUND=true` verified) ✅
- **Infisical Parity (`dev`/`staging`/`prod`):** Key names in sync ✅
- **Mail Playground & Automation Soak:** <N> inbound scenarios → <M> outbound emails captured in `/app/admin/testing/mail` (`0` real emails sent), `0` failed/dead jobs, `0` expired leases ✅
- **Logs & Telemetry:** Coolify web/worker/DB logs & SigNoz traces clean ✅
- **Cross-Model Diff Review:** <models consulted> — <summary of blockers fixed or none found> ✅

**Reply to proceed:**
- `ship to production`
- `fix <X> on release/X.Y.Z`
- `abort`
```

---

## 6. Phase 6 — Production Rollout, Verification & Close-Out

```sh
# 1. Record current known-good production deployment UUIDs (rollback anchor)
coolify app deployments list "$PROD_WEB_UUID"
coolify app deployments list "$PROD_WORKER_UUID"

# 2. Take fresh pre-deploy production DB backup (never echo credentials)
#    pg_dump "$PROD_MIGRATION_DATABASE_URL" --format=custom --no-owner --no-privileges -> Hetzner S3 backup prefix

# 3. Open PR release/X.Y.Z -> production (call link_pull_request + watch_pull_request as parent)
gh pr create --base production --head "$(git branch --show-current)" \
  --title "release: vX.Y.Z" --body-file "$PR_BODY_FILE"

# 4. After merge, track Deploy workflow & verify strictly read-only prod health
gh run list --workflow=deploy.yml --branch production --limit 1
curl -fsS "${PROD_URL%/}/api/health"
curl -fsS "${PROD_URL%/}/api/health/ready" || echo "WARN: /api/health/ready not implemented"
coolify app logs "$PROD_WEB_UUID" -n 200
coolify app logs "$PROD_WORKER_UUID" -n 200

# 5. Confirm git tag & GitHub Release
git fetch origin --tags
gh release view "vX.Y.Z"

# 6. Confirm auto back-merge production -> $BASE_BRANCH (or resolve/merge back-merge PR)
git fetch origin "$BASE_BRANCH" production
git merge-base --is-ancestor origin/production "origin/$BASE_BRANCH" && echo "Back-merge complete"
```

- [ ] Fresh production DB backup taken & verified before merge.
- [ ] Previous production web & worker Coolify deployment UUIDs recorded for rollback.
- [ ] Release PR linked (`link_pull_request`) and merged to `production`.
- [ ] Prod `/api/health` returns `200`, `status: "ok"`, exact deployed SHA; `/api/health/ready` returns `200`.
- [ ] Strictly read-only production smoke passed (`0` mutations, `0` console/5xx errors, clean Coolify/SigNoz logs).
- [ ] Git tag `vX.Y.Z` and polished GitHub Release verified.
- [ ] Optional hooks handled (*"Kas naujo"* release notes; `@digimuza/anyidea-cli` publish if CLI changed).
- [ ] Auto back-merge `production` → `develop`/`main` verified.
- [ ] Temporary release worktree/branch cleaned up and `unwatch_pull_request` called.
