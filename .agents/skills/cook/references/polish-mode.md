# Cook `--polish` Mode (Audit-to-Cook for Existing Apps)

Use when the user asks to `full cook` / polish an **already-working app** that
does not yet have `docs/product/` (for example: *"full cook, make this app
awesome, focus on 8–10 items: UI, bug-free, CLI, memory"*).

## Step 1: 2-Minute Parallel Recon (Read-Only)

Spawn 2–3 read-only subagents in parallel scoped to the user's focus areas:
1. **UI & Runtime Audit:** Boot the app locally, walk every primary screen at `1440px` + `390px`, capture screenshots, record all console/network errors, broken states, and visual-bar violations.
2. **Core Architecture / CLI / Reliability Audit:** Inspect the focused subsystems (e.g., CLI commands, memory/storage, API error handling, test gaps, dead code) for concrete bugs and UX rough edges.

## Step 2: Write a Focused Mini-Blueprint (`docs/product/`)

Create lightweight versions of:
- `docs/product/PRODUCT.md` — concise current-state summary + core invariants
- `docs/product/DESIGN.md` — locked polish rules & target aesthetic (derived from existing UI + `references/visual-bar.md`)
- `docs/product/ROADMAP.md` — **8–10 concrete, high-impact items** grouped into **2–4 thin milestones** (`P1`, `P2`, `P3`, each ≤ ~1,500 net LOC) with `Given / When / Then` acceptance journeys. Mark `M0` as `[x] Existing UI baseline captured`.
- `docs/product/STATE.md` *(local-only, gitignored — add to `.gitignore` and never commit in PRs)* — starting at `P1`.

## Step 3: Single Founder Approval → Full Cook

Check `gh pr list --state open` if teammates are active on the repo so polish milestones don't collide with in-flight PRs. Show the ranked 8–10 item list + milestone grouping in one compact table and ask for a single **"go"** (or quick swaps). Once confirmed, jump straight into **Phase 3 (Autonomous Cooking Loop)** in `SKILL.md`.
