# salvaro-lt/ai-setup

Shared AI agent skills (`cook`, `feedback`, `sdlc`, `release`, `sol-loop`, `full-send`, stack skills) and zero-dependency auto-sync tooling for **T3 Code**, **Claude Code**, **Codex**, and **Antigravity**.

Every target repository keeps `.agents/skills/` committed in Git (with `.claude/skills -> ../.agents/skills`) so anyone who clones the repo immediately gets the full workflow with zero local setup.

## Quick Start (Any Repository)

### Option A — One-line CLI (`npx`)
```sh
# First-time setup (installs skills, .claude/skills symlink, starter cook.config.md, and GitHub Action)
npx github:salvaro-lt/ai-setup init --packs core,postgres-nextjs

# Subsequent syncs (reads .agents/ai-setup.json)
npx github:salvaro-lt/ai-setup sync
```

### Option B — Zero-Node (`curl | python3`)
```sh
curl -fsSL https://raw.githubusercontent.com/salvaro-lt/ai-setup/main/scripts/sync-skills \
  | python3 - init --packs core
```

## Skill Packs (`packs.json`)

| Pack | Includes |
| :--- | :--- |
| `core` | `cook` (v2 — full-cook + `--polish`), `feedback` (auto-updates `PRODUCT.md`/`ROADMAP.md`/`DESIGN.md`), `release`, `sdlc`, `full-send`, `full-stop`, `sol-loop`, `council`, `file-pr`, `babysit-pr`, `fix-review`, `code-review`, `first-principles`, `diagnosing-bugs`, `break-ai-fix-loops`, `verification-before-completion`, `testing`, `security-and-hardening`, `impeccable`, `polish-ui` (`awesome ui` full UI craft chain), and more |
| `postgres-nextjs` | `nextjs`, `postgres`, `database-migrations-sql-migrations`, `auth`, `business-module`, `coolify`, `infisical`, `kickstart` |
| `convex-nextjs` | `nextjs`, `convex`, `workos`, `business-module`, `module-verify`, `coolify`, `infisical`, `linear` |
| `design` | `polish-ui` (`awesome ui` master chain), `awesome-docs` (single-file HTML documents for one audience: CEO, sales, engineers…, with house style guides and diagrams), `impeccable`, `frontend-design` (Anthropic), `design-taste-frontend` (Taste Skill), and all 21 `emilkowalski/skills` (`emil-design-eng`, `animate`, `review-animations`, `improve-animations`, `animation-performance`, `fix-layout-shift`, `break-ui`, `mobile-native`, `choreograph`, `gestures`, `apple-design`, `learn-taste`, `prototype`, and more) |
| `infra` | `coolify`, `infisical`, `security-and-hardening` |
| `all` | Every skill in `.agents/skills/` |

## How Repo-Specific Customization Stays Safe

- **`.agents/ai-setup.json`** — declares which packs/skills this repo syncs (`packs`, `include`, `exclude`).
- **`.agents/.ai-setup-lock.json`** — tracks which skills are managed by `ai-setup` + upstream SHA. Sync **only** updates/prunes managed skills; repo-local custom skills are never touched.
- **`.agents/cook.config.md`** — repo-owned adapter (verify commands, E2E flags, `dev` health URL, stack rules). Created once as a starter and **never overwritten** on sync.

## Auto-Sync via GitHub Actions

Running `init` (or passing `--with-workflow`) installs `.github/workflows/sync-ai-skills.yml`. It runs every Monday (and on manual `workflow_dispatch`) using only the repo's default `GITHUB_TOKEN` and opens a clean PR whenever `salvaro-lt/ai-setup` updates.

## Worktree Hygiene Utility

Clean stale/merged git worktrees safely across your machine (never deletes uncommitted changes or unpushed commits):

```sh
# Dry run first
npx github:salvaro-lt/ai-setup prune-worktrees

# Apply cleanup + remove merged local branches
npx github:salvaro-lt/ai-setup prune-worktrees --apply --delete-merged-branches
```

## Checks

```sh
scripts/check-skills
python3 .agents/skills/babysit-pr/tests/test_pr_wait.py
```
