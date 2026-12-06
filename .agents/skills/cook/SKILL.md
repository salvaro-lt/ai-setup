---
name: cook
description: >-
  Define a product's vision, visual taste, and milestone roadmap once, lock the
  UI shells, and let AI autonomously build, test, visually critique, and ship
  milestones end-to-end with minimal interruption. Use when the user says
  "cook", "full cook", "let it cook", "cook --polish", or "build the whole
  product".
---

# Cook — Blueprint-Driven Autonomous Delivery

Replace feature-by-feature micromanagement and improvised AI UI with a durable
blueprint (`docs/product/`) and an autonomous milestone factory.

Read **`.agents/cook.config.md`** first if it exists — it overrides repo-specific
commands, deploy targets, health URLs, E2E flags, and stack conventions. Never
assume another repo's CLI, DB, or admin routes unless `.agents/cook.config.md`
or the codebase defines them.

## Core Principles

1. **Repo adapter first:** Obey `.agents/cook.config.md`, `AGENTS.md`, and `LESSONS.md`.
2. **One blueprint, zero drift (multi-player safe):** `PRODUCT.md`, `DESIGN.md`, and `ROADMAP.md` are the committed source of truth; `docs/product/STATE.md` is **local-only** (gitignored, never committed in PRs). Derive shared global progress from `ROADMAP.md` (`[x]` shipped) + open GitHub PRs (in-flight). Any founder change updates `docs/product/` first via the `feedback` skill. **Exception:** with `work_source: github` (legacy `bebras` alias) in `.agents/cook.config.md`, or when a repository has a GitHub Project, the project is the authoritative queue, not `ROADMAP.md`. Follow [the direct GitHub CLI protocol](references/work-source-bebras.md).
3. **Visual quality locked upfront:** Never build business features before locking tokens & shells (Milestone 0) — or in `--polish` mode, before capturing live baseline screenshots.
4. **Thin vertical milestones (≤ 1,500 net LOC):** Split anything larger into `M<N>a` / `M<N>b`. Keep net codebase size flat or shrinking via a dead-code sweep before review.
5. **Real proof, never green mocks:** Static checks + real DB/module tests + E2E journeys (with Full HD video if configured) + live browser walkthrough (desktop `1440px` + mobile `390px`, 0 console/network errors).
6. **Dynamic cross-model review:** Resolve live providers via `orchestrator_capabilities` and consult **2–3 distinct providers** (never hardcode model version IDs; never let the implementer be the sole reviewer; max 1 fix round; no `/10` scores).
7. **T3-native orchestration (zero polling):**
   - Call `link_pull_request` immediately on every PR opened/pushed.
   - Coordinator calls `watch_pull_request` and ends its turn while CI runs; calls `unwatch_pull_request` before user handback. Never run `gh pr checks --watch`, `sleep`, or `task_status` loops.
   - Delegated children **never** call `watch_pull_request`; they run commands synchronously until exit and end their final line with `PR <full URL>, head <SHA>, checks and reviews <state>`.
8. **Clean worktrees & fresh coordinator context:**
   - Remove temporary worktrees and merged local branches immediately after each shipped milestone.
   - When the coordinator thread crosses ~400–500 items (or 2 batch checkpoints), persist exact local state in `docs/product/STATE.md` (untracked) and tell the user to continue in a fresh thread (`/cook`) so context stays crisp.

---

## Mode Selection

| Trigger | Mode | Start At |
| :--- | :--- | :--- |
| New product / no `docs/product/` | **Full Kickoff** | Phase 1 → Phase 2 (M0) → Phase 3 |
| Existing app + `"cook --polish"` or *"make this app awesome / 8–10 items"* | **Audit-to-Cook (`--polish`)** | [references/polish-mode.md](references/polish-mode.md) → Phase 3 |
| `docs/product/` exists & `M0` unchecked | **Visual Lock** | Phase 2 (M0) |
| `docs/product/` exists & `M0` `[x]` (or explicit target, e.g. `full cook M12` / `full cook M10-M11`) | **Autonomous Loop** | Phase 3 (`M1..MN`) |
| One GitHub issue, start to merged PR | **Single issue** | The `sdlc` skill; its issue mode uses the same GitHub Projects workflow |
| Founder feedback / *"I don't like X"* / `"/cook change"` | **Feedback & Course-Correct** | Run `feedback` skill → Phase 5 |

---

## Phase 1: Founder Kickoff (Once per Product)

1. **Silent recon (30s):** Read `.agents/cook.config.md`, `package.json`, `AGENTS.md`, `LESSONS.md`, routes, schema, and UI primitives. Never ask what the repo already answers.
2. **One crisp interview (max 5–6 questions, clickable options with `(Recommended)` defaults):**
   - Finished product & primary daily user
   - Visual North Star (2–3 reference products or screenshots saved to `docs/product/references/`)
   - 3–5 hero end-to-end journeys
   - Explicit V1 non-goals
   - Language, realistic demo/seed data, roles/flags
   - Autonomy cadence: `full-cook` (`checkpoint_every: 2` milestones, default) vs `milestone` (pause every 1) vs `unattended`
3. **Write `docs/product/`** using [references/templates.md](references/templates.md): commit `PRODUCT.md`, `DESIGN.md`, `ROADMAP.md`; keep `docs/product/STATE.md` local-only and add `docs/product/STATE.md` to `.gitignore`.
4. Present a concise summary and wait for **one** approval before M0.

---

## Phase 2: Milestone 0 — Lock Visual System & Shells

1. Lock design tokens (surfaces, single primary accent, typography, spacing, dark/light) and 4–6 canonical UI shells needed by `PRODUCT.md`.
2. Render a dev-only `/_design` gallery showing all shells with realistic, empty, loading, and error states.
3. Polish with the `impeccable` skill + [references/visual-bar.md](references/visual-bar.md).
4. Merge, verify (live `dev` if deployed, else local), show desktop (`1440px`) + mobile (`390px`) screenshots alongside `docs/product/ROADMAP.md`, and **STOP ONCE** for founder sign-off. Mark `M0` `[x]` once approved.

---

## Phase 3: Autonomous Cooking Loop (`M1..MN`)

### 3.0 Preflight & Hygiene (Before Spawning Any Worker)
1. **Remote claim check & worktree hygiene:** Run `git fetch origin --prune`, `git worktree prune`, and inspect open PRs (`gh pr list --state open --json number,title,headRefName,author`), remote branches (`git branch -r`), and local branches (`git branch --list <branch>`). Skip any `[ ] M<N>` already claimed by an open PR or remote `feat/m<N>-*` branch unless explicitly asked to take over, and ensure no stale local branch breaks worktree creation.
2. **Optional skill freshness ping:** If `.agents/.ai-setup-lock.json` exists, note if a sync is needed (never block cooking on it).
3. **CI & `dev` health:** Verify default branch CI and live `dev` health URL (from `.agents/cook.config.md`) are green; fix red baseline first.
4. **Upfront blocker audit:** Check upcoming milestones for missing secrets, external accounts, or undecided product calls. Record blockers locally in `docs/product/STATE.md` (untracked) and keep shipping independent unblocked milestones; only pause with `request_secret` if **no** unblocked milestone remains.

### 3.1 Pick & Dispatch
> In GitHub Project mode, select and transition the issue to In Progress via [the direct GitHub CLI protocol](references/work-source-bebras.md) before dispatch. One issue is the work unit; the milestone is context.

- Pick next unclaimed, unblocked `[ ] M<N>` — or the explicit milestone/range requested (e.g., `full cook M12` or `full cook M10-M11`) for disjoint teammate tracks. Skip any `[ ] M<N>` claimed by an open PR or remote `feat/m<N>-*` branch unless explicitly asked to take over. Split if > ~1,500 net LOC (`M<N>a`, `M<N>b`).
- Never dispatch a milestone concurrently with another in-flight milestone (yours or a teammate's open PR) if they overlap files, locked UI shells (`DESIGN.md` / M0), or sequential DB migrations. Launch **up to 2** milestones in parallel **only** when completely disjoint; otherwise run strictly sequentially.
- **Do not write feature code in the coordinator.** Spawn each milestone via `delegate_task` (`isolation: "worktree"`) with `PRODUCT.md`, `DESIGN.md`, `ROADMAP.md`, `AGENTS.md`, `LESSONS.md`, and `.agents/cook.config.md`. End the coordinator turn immediately and let T3 wake you.

### 3.2 Inside Each Milestone Worktree
1. **Claim immediately via Draft PR (after the GitHub Project In Progress transition in issue mode):** As soon as the worktree is created (before coding), push an initial branch/WIP commit (`feat/m<N>-<slug>`), open a **Draft PR** (`WIP: M<N> <title>`), and call `link_pull_request` so teammates/coordinators see `M<N>` is claimed immediately.
2. **Risky-milestone pre-check (if touching DB migrations, auth/RLS, workers, or cross-module contracts):** One parallel read-only consult across 2 distinct providers (max 10 lines each) before coding.
3. **Vertical slices:** Schema/Migrations → Auth/Permissions → API/RPC → UI composed strictly from locked shells → Repo-specific hooks from `.agents/cook.config.md` (e.g. admin testing playground, onboarding tour, AI tools) → Real tests. For DB migrations, prefer timestamped filenames; if the repo uses sequential numbers, check `origin/<default>` and open PRs first and rebase/renumber before merging if another PR landed first.
4. **Minimal code & dead-code sweep:** Delete retired routes, unused exports, dead styles, and superseded components so net size stays tight.
5. **4-Layer Verification Gate (run all applicable layers from `.agents/cook.config.md`):**
   - **L1 Static + Unit:** typecheck, lint, unit/invariant tests
   - **L2 Real DB / Integration:** real database/module tests (upgrade shallow mocks you touch)
   - **L3 E2E Journeys:** Playwright/CLI specs covering every `Given / When / Then` journey + reload persistence + empty/error states (+ Full HD `1920x1080` video proof if configured)
   - **L4 Live Dogfooding:** desktop `1440px` + mobile `390px`, 0 console errors, 0 uncaught rejections, 0 unexpected `4xx`/`5xx`, screenshots captured
6. **Cross-Model Single-Pass Review (Parallel, Max 1 Fix Round):**
   Call `orchestrator_capabilities` and pick **top available models from distinct providers** (never the implementer alone):
   - **Visual/UX reviewer (e.g., Antigravity top Gemini or Claude):** inspects `1440px` + `390px` screenshots against `DESIGN.md` + [references/visual-bar.md](references/visual-bar.md).
   - **Correctness/Security/Dead-Code reviewer(s) (e.g., Codex top GPT + Claude):** inspects `git diff` for data loss, auth/RLS/security holes, race conditions, broken callers, dead code, and missing roadmap journeys. No style nitpicks, no `/10` scores.
   Fix concrete findings in **one** focused pass, re-verify affected checks/screenshots, update `ROADMAP.md` (`[x]`, unless in GitHub Project mode, where you update the issue and Project status via `gh` instead) and `LESSONS.md` (never commit `docs/product/STATE.md`).
7. **Mark Ready & Link PR:** Update the Draft PR with the Milestone Proof Pack, mark it ready for review (`gh pr ready`), call `link_pull_request`, and end final line with:
   `PR <full URL>, head <SHA>, checks and reviews <state>`

### 3.3 Coordinator Merge, Live `dev` Verification & Cleanup
1. **Serialized merge:** Before merging, rebase onto latest `origin/<default>` (renumbering sequential DB migrations if another PR landed first) — or use GitHub Merge Queue — and verify green CI on the updated head. Call `watch_pull_request` if checks are pending and end turn; merge only once green on the latest head.
2. **Safe shared `dev` verification:** If `.agents/cook.config.md` configures a per-PR preview environment, verify there; otherwise on shared live `dev`, track deploy cleanly (no 600s blocking watch) and confirm the deployed commit SHA includes your merged commit before running health/browser checks (0 console/network errors). If a teammate's deploy is mid-rollout, wait for the rollout containing your SHA instead of misdiagnosing their rollout as a failure or trying to "fix" someone else's change. Fix immediately if your commit breaks `dev` — never move on while `dev` is red.
3. Remove the temporary worktree (`git worktree remove`) and local feature branch, call `unwatch_pull_request`, update local `docs/product/STATE.md` (untracked), post a 3-line progress ping, and increment `completed_in_batch`.
4. **Batch Checkpoint (default every 2 milestones):** Present merged PRs, net LOC, live `dev` URLs, screenshots/videos (`![journey](/abs/path/video.webm)`), and any blocked items. Pause for founder sign-off or `/feedback`.

---

## Phase 4: Finish Line

In GitHub Project mode the loop ends when no eligible Ready issue remains. Report merged issues, PRs and blockers; do not fall back to roadmap selection. The report below is for `roadmap` mode.

When all milestones are `[x]` and verified:
1. Present the **Finished Product Report** (live URL + health, merged PRs, verified journeys, dead code removed, key screenshots/videos).
2. Offer the next step: run the `release` skill for staging/production rollout, or capture next-cycle ideas via the `feedback` skill.

---

## Phase 5: Founder Feedback & Course Correction (`/cook change`)

1. Check open PRs (`gh pr list --state open`) first — warn if any in-flight teammate PR overlaps `DESIGN.md`, locked UI shells, or affected `ROADMAP.md` milestones.
2. Run the `feedback` skill FIRST so `docs/product/PRODUCT.md`, `DESIGN.md`, and `ROADMAP.md` (plus local untracked `STATE.md`) reflect the change cleanly (never patch code without updating the blueprint).
3. If an in-flight worker conflicts with the change, cancel or let it finish cleanly — never let two branches fight over the same files.
4. Fix at the right layer (fix locked shells for visual/layout critiques, delete superseded code, lock with regression tests), verify, PR → merge → live `dev` check → clean up worktree, and resume cooking if requested.
