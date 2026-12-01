---
name: coolify
description: >-
  Hosting and deploys on the Hetzner server through Coolify
  (https://coolify.digimuza.ai) and the `coolify` CLI. Use when the user
  mentions Coolify, deploy, staging/production app, the server, logs, domains,
  the proxy. Read-only by default: ask before any change.
  Never Vercel, Netlify, or hand-run docker on the server.
---

# Coolify via the `coolify` CLI

> **New client?** the console wizard (https://console.digimuza.ai, see the `kickstart` skill) sets up the Coolify project, the web and worker apps and the n8n services. Use this skill for changes after that.

One Hetzner box runs everything through Coolify. The CLI is
`~/.local/bin/coolify` (v1.11.0), context `digimuza`.

## Hard rules

- **Read-only by default.** The server is a root login on production. Ask the
  user before anything that changes state: create, update, deploy, restart,
  stop, delete, env changes, proxy or server settings. Approval for one change
  is not approval for the next.
- Change Coolify-managed config through Coolify (CLI/API/UI), never by editing
  files in `/data/coolify` over SSH: Coolify keeps its own copy and overwrites
  them.
- Proxy config is Docker Compose. Traefik settings go under `command:` as
  `--flags`, never as YAML keys on the service (a stray `entryPoints:` block
  once took every domain down).
- Never pass `-s` / `--show-sensitive`, never print env values or tokens. Never
  type secret values into Coolify: they come from Infisical.
- App images are built by Coolify from the repo's `Dockerfile`. The per-client services the console
  creates use pinned upstream images (`n8nio/n8n`, `postgres:16-alpine`).

## Before every call

```sh
export PATH=$HOME/.local/bin:$PATH
coolify context verify        # must say: Connection successful, Authentication valid
```

If it fails, stop. The user adds the token (Coolify → Keys & Tokens → API
tokens) with `coolify context add digimuza https://coolify.digimuza.ai "$COOLIFY_TOKEN" -d`.
Never write the token into a file or repo.

## How apps from system-template run

| | |
| --- | --- |
| Apps | `<app>-dev`, `<app>-staging`, `<app>-production` (+ `-worker` each), build pack **Dockerfile** from the private repo (read-only deploy key `<app>-github-deploy`), branch `develop` / `staging` / `production` |
| Port / health | 3000, `/api/health` (reports `version` and `revision`) |
| Env set in Coolify | only `APP_ENV` and the `INFISCAL_*` bootstrap (runtime machine identity), plus `INFISCAL_CI_*` and `MIGRATE_ON_START=true` on the web app for its migration on start; all runtime-only (never build variables); everything else is read from Infisical at container start |
| Deploys | **Push-driven**: the repo's GitHub webhook makes Coolify build and deploy the pushed branch; the new web container runs `start.mjs migrate` and `bootstrap` before it starts (`MIGRATE_ON_START`; Coolify's pre-deployment command runs in the *old* container, so it is not used). Promote by merging PRs (`develop → staging → production`); deploy or redeploy by hand only when the user asks |

## Command map

| Intent | Command |
| --- | --- |
| Look around | `coolify resource list`, `coolify app list --format json`, `coolify server list` |
| One app | `coolify app get <uuid> --format json` |
| Logs | `coolify app logs <uuid> -n 200` |
| Deployments | `coolify deploy list`, `coolify app deployments list <uuid>` |
| Env names | `coolify app env list <uuid>` (names only; no `-s`) |
| Deploy the branch head (ask first) | `coolify deploy uuid <uuid>` |
| Restart (ask first) | `coolify app restart <uuid>` |
| Roll back (ask first) | Coolify UI → the app → *Deployments* → redeploy an earlier deployment |
| Native Infisical integration (alternative to the app's own bootstrap) | `coolify integration-token create --provider infisical …` then `coolify app secret-manager set <uuid> --integration-token <uuid> --settings '{"project_id":"…","environment":"staging","secret_path":"/"}'` |

For anything not listed, run `coolify <cmd> --help` and use only flags it prints.

## After the call

Report the app name, uuid, and what changed. For a deploy, wait for the
deployment to finish (`coolify deploy get <uuid>`), then check
`<site>/api/health` shows the expected `revision`.
