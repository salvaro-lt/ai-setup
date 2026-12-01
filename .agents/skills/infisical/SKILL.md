---
name: infisical
description: >-
  Secrets and env vars through the `infisical` CLI against the self-hosted
  instance https://infiscal.digimuza.ai. Use when the user mentions Infisical,
  secrets, env vars, API keys, a project's dev/staging/prod environment, or a
  value an app or CI needs. Never print secret values; never put secrets in
  .env files, git, chat, Linear, or Coolify by hand.
---

# Infisical via the `infisical` CLI

> **New client?** the console wizard (https://console.digimuza.ai, see the `kickstart` skill) sets up the Infisical project, identities and every key. Use this skill for changes after that.

Infisical is the source of truth for every secret and env var. The instance is
**https://infiscal.digimuza.ai** (no second "i" in `infiscal`). The CLI is
`~/.local/bin/infisical` (v0.45.4).

## Hard rules

- **Never print a secret value** into chat, logs, commit messages, Linear,
  PR descriptions, or files that are not git-ignored. List names, not values.
  Never pass `--show-values`. Never `cat` an env file to "check" it.
- **Never put a value on the command line** (`secrets create KEY=value` lands in
  shell history and `ps`). Write values to a temporary file (`umask 077`), pass
  `--file`, delete the file in the same command.
- Generate random secrets locally and never echo them:
  `openssl rand -base64 32`.
- One Infisical project per app, environments `dev`, `staging`, `prod`.
  Staging and prod never share a value (database, bucket, S3 key, OIDC client,
  session secret, encryption key).
- Do not use Infisical cloud. Always point the CLI at the self-hosted instance:

  ```sh
  export PATH=$HOME/.local/bin:$PATH
  export INFISICAL_DOMAIN=https://infiscal.digimuza.ai/api
  ```

## Before every call

1. `infisical --version`. If missing, stop and tell the user.
2. Auth:
   - Human: the user runs `infisical login` (browser). Do not run it for them.
   - Agent: a Machine Identity with Universal Auth. With the client ID and
     secret in the environment (never typed into the command):
     `infisical login --method=universal-auth --client-id "$INFISICAL_CLIENT_ID" --client-secret "$INFISICAL_CLIENT_SECRET" --silent --plain`
     prints an access token; pass it with `--token` or `INFISICAL_TOKEN`.
   If neither works, stop and ask. Never ask the user to paste a secret into chat;
   use the harness secret prompt if one exists.
3. Know the target: `--projectId`, `--env` (`dev`/`staging`/`prod`) and `--path`.

## Layout (apps from system-template)

| Path | Holds | Read by |
| --- | --- | --- |
| `/` | runtime config: `APP_ENV`, `SITE_URL`, `DATABASE_URL` (runtime role), `DATABASE_IDENTITY_KEY_ID`, `DATABASE_IDENTITY_KEY`, `OIDC_ISSUER`, `OIDC_CLIENT_ID`, `OIDC_CLIENT_SECRET`, `OIDC_SCOPES`, `OIDC_PROVIDER_NAME`, `S3_ENDPOINT`, `S3_REGION`, `S3_ACCESS_KEY_ID`, `S3_SECRET_ACCESS_KEY`, `S3_FORCE_PATH_STYLE`, `PRIVATE_STORAGE_BUCKET`, `SESSION_SECRET`, `SUPER_USER_EMAILS`, `MAIL_FROM`, `MAIL_TRANSPORT`, `MAIL_ENCRYPTION_KEY`, `INGEST_ENCRYPTION_KEY`, `RESEND_API_KEY`, `N8N_URL`, `N8N_API_KEY`, `N8N_TAG`, `OPENAI_*`, `AI_MODEL`, `OTEL_EXPORTER_OTLP_ENDPOINT`, `OTEL_SERVICE_NAME` | the running app, web and worker (runtime machine identity) |
| `/ci` | migrations and operators only: `MIGRATION_DATABASE_URL` (migrator, inherits the owner role), `DATABASE_RUNTIME_ROLE`, `DATABASE_AUTHORIZATION_OWNER`, `DATABASE_PASSWORD`, `DATABASE_RUNTIME_PASSWORD`, `N8N_OWNER_EMAIL`, `N8N_OWNER_PASSWORD`; `dev` also `COOLIFY_WEBHOOK_SECRET` | the web container's migration on start (CI machine identity) |

The app's own bootstrap variables are spelled `INFISCAL_*` (`INFISCAL_BASE_URL`,
`INFISCAL_CLIENT_ID`, `INFISCAL_SECRET`, `INFISCAL_PROJECT_ID`, `INFISCAL_ENV`,
`INFISCAL_PATH`). They live in Coolify and GitHub, never in Infisical itself.

## Command map

| Intent | Command |
| --- | --- |
| List projects | `infisical secrets-manager projects get` |
| Create a project (default dev/staging/prod) | `infisical secrets-manager projects create --help`, then run it |
| List secret **names** | `infisical secrets-manager secrets get --projectId <id> --env staging --path / -o json \| python3 -c 'import json,sys; print("\n".join(s["secretKey"] for s in json.load(sys.stdin)))'` |
| Create secrets | `umask 077; f=$(mktemp); printf 'KEY=%s\n' "$value" > "$f"; infisical secrets-manager secrets create --file "$f" --projectId <id> --env staging --path /; rm -f "$f"` |
| Update secrets | same with `secrets update --file` (fails if a key doesn't exist) |
| Delete | `infisical secrets-manager secrets delete KEY --projectId <id> --env staging` (ask first) |
| Folders (`/ci`) | `infisical secrets-manager folders --help` |
| Run with secrets | `infisical secrets-manager run --projectId <id> --env dev -- pnpm dev` |

For any flag not listed, run `infisical secrets-manager <cmd> --help` and use
only flags it prints.

## Access after creating a project

A project created by a machine identity has that identity as its only member,
so Andrius won't see it. Add him right after: Project → Access Control →
Members, or `POST /api/v2/workspace/<projectId>/memberships` with
`{"usernames":["andrius@digimuza.ai"],"roleSlugs":["admin"]}`.

## After the call

Report what changed by **key name and environment only**, for example
"created `SESSION_SECRET` in `staging` `/`". A write succeeded only when
the CLI exited 0.
