# Cook Repo Adapter

Project-specific overrides read by the `cook`, `feedback`, and `release` skills.
This file is owned by this repository and is NEVER overwritten by `ai-setup sync`.

## Work Source
- work_source: roadmap *(default: milestones in `docs/product/ROADMAP.md`)*, or bebras *(the repo's GitHub Project served by `bebras work`; see `cook/references/work-source-bebras.md` for the loop and `sdlc/references/work-source-bebras.md` for one issue)*

## Stack & Commands
- **Default branch:** `main`
- **Fast static + unit gate:** `pnpm typecheck && pnpm lint && pnpm test`
- **Real DB / integration gate:** *(leave blank if not applicable)*
- **E2E / browser proof command:** *(e.g. `pnpm e2e` or `<cli> e2e --changed --video`)*
- **Local app URL:** `http://localhost:3000`

## Dev Deployment & Live Verification
- **Dev URL:** *(e.g. `https://dev.example.com`)*
- **Health endpoint:** *(e.g. `https://dev.example.com/api/health/ready` — include deployed commit SHA if available for multi-player rollout checks)*
- **Preview environment:** *(optional, e.g. per-PR preview URL pattern to avoid shared `dev` contention)*
- **Deploy workflow:** *(e.g. GitHub Actions `Deploy` -> Coolify)*

## Repo-Specific Platform Conventions
- *(e.g. admin playground route, onboarding tour, AI assistant tool registry, auth/RLS rules, or Electron/CLI specifics)*
