---
name: feedback
description: >-
  Process founder or user feedback, bug reports, UX dislikes, screenshots, or
  feature ideas and automatically update docs/product/PRODUCT.md,
  docs/product/ROADMAP.md, docs/product/DESIGN.md, and local
  docs/product/STATE.md with zero contradictions. Use when the user says
  "feedback", "/feedback", "update roadmap", "update product", "I don't like X",
  "add this to roadmap", or drops product notes/screenshots.
---

# Feedback — Auto-Update Product Blueprint & Roadmap

Turn raw founder/user feedback (single tweak, screenshot, or a messy dump of
10 thoughts in any language) into clean, contradiction-free updates to
`docs/product/` — keeping committed `PRODUCT.md`, `DESIGN.md`, and `ROADMAP.md`
as the single source of truth (with `STATE.md` kept local-only / gitignored)
before any code changes.

## When to Use

- Founder shares dislikes, bug reports, screenshots, or new requirements during
  playtesting, at a `cook` batch checkpoint, or anytime between milestones.
- Founder dumps ideas and wants `PRODUCT.md` and `ROADMAP.md` updated
  automatically (without writing code yet, OR right before running `cook`).

## Step 1: Read Current Blueprint, Repo Adapter & Open PRs

Read (whichever exist):
- `docs/product/PRODUCT.md`
- `docs/product/ROADMAP.md`
- `docs/product/DESIGN.md`
- `docs/product/STATE.md` *(local-only, gitignored)*
- `.agents/cook.config.md` (if present)

**Multi-player guard:** Run `gh pr list --state open` before editing `DESIGN.md`
/ locked UI shells or `ROADMAP.md`. If an in-flight teammate PR overlaps those
files, shells, or milestones, warn the user explicitly so work can be
coordinated before merging.

If `docs/product/` does not exist yet, initialize minimal `PRODUCT.md`,
`ROADMAP.md`, and local `STATE.md` from the `cook` skill templates (pre-filled
from a 30-second repo scan) and add `docs/product/STATE.md` to `.gitignore`
before applying the feedback.

> **Work source Bebras.** If `.agents/cook.config.md` has `work_source: bebras`, roadmap items (bugs, features, priority shifts) do not go into `ROADMAP.md`. Create or update GitHub issues with `bebras work create|update --json` (existing milestone, `Priority`, `Status: Backlog`, Given/When/Then acceptance in the body). Never create milestones; propose them to the founder. `PRODUCT.md` and `DESIGN.md` rules below still apply. See `cook/references/work-source-bebras.md`.

## Step 2: Triage Every Feedback Item

Break the user's message (and any attached screenshots) into discrete items and
classify each one:

| Category | Target File(s) | Exact Update Rule |
| :--- | :--- | :--- |
| **Product behavior, workflow, entity, invariant, or non-goal** | `docs/product/PRODUCT.md` | Update the matching journey, entity table, invariant, or non-goal. Never append a contradictory rule — edit or replace the old one. |
| **Visual taste, layout, shell, density, copy, or interaction pattern** | `docs/product/DESIGN.md` (+ `docs/product/references/`) | Save any attached reference screenshot to `docs/product/references/<slug>.png`. Update tokens, locked shell rules, or forbidden patterns so every screen inherits the fix. |
| **Bug fix, polish tweak, priority shift, or new feature** | `docs/product/ROADMAP.md` | Route to the right slot (see **Roadmap Routing** below) with explicit slices and `Given / When / Then` acceptance journeys. |
| **Urgent blocker or change affecting active work** | `docs/product/STATE.md` *(local-only, gitignored)* | Record locally under `Open Issues / Blockers` or `Founder Feedback Queue`; flag if your active `cook` milestone/worktree or an open teammate PR is invalidated. |

### Roadmap Routing Rules

1. **Small fix / polish on an unshipped milestone (`[ ] M<N>`):** Fold directly into that milestone's slices + acceptance journeys.
2. **Small fix / polish on an already-shipped milestone (`[x] M<N>`):** Add a focused `Fix / Polish` milestone (e.g., `M<next>-feedback-<slug>`, ≤ 1,500 net LOC) at the **top** of remaining `[ ]` milestones (unless the user marked it low priority).
3. **New feature or major scope addition:**
   - If urgent / current cycle: insert as a new vertical milestone `[ ] M<next>: <Name>` (split into `a`/`b` if > ~1,500 net LOC) with 3–5 concrete `Given / When / Then` acceptance journeys and explicit `Shells used`.
   - If "later / nice-to-have / vNext": add to a `## Parked / vNext` section at the bottom of `ROADMAP.md` so it's never lost and never bloats the active cycle.
4. **Dropped / cancelled scope:** Strike or remove the `[ ]` item from `ROADMAP.md` and record it under `Explicit Non-Goals` in `PRODUCT.md` so future agents don't re-invent it.

## Step 3: Contradiction & Completeness Audit (Mandatory)

Before finishing edits, check across all `docs/product/*.md` files:
- **Zero contradictions:** If feedback reversed an earlier decision (e.g., "use centered modal instead of right drawer"), grep `PRODUCT.md`, `DESIGN.md`, and `ROADMAP.md` for the old wording and update EVERY occurrence.
- **Testable criteria:** Every new or modified `[ ]` roadmap item has at least one concrete `Given / When / Then` journey (including reload/edge state where relevant).
- **Size guard:** No newly edited milestone exceeds ~1,500 net LOC; split into `a`/`b` if it grew too big.
- **Feedback log (local-only):** Append a compact dated entry (1 line per item) to a `## Feedback Log` section at the bottom of local `docs/product/STATE.md` (`YYYY-MM-DD — <summary> → <file(s) updated>`). Never commit `docs/product/STATE.md` in shared PRs.

## Step 4: Git & Handoff Mode

Choose based on user intent (ask only if genuinely ambiguous):

- **Docs-only capture (default when user asks to "update roadmap/product" or dumps backlog feedback):**
  - Keep committed changes strictly inside `docs/product/` (`PRODUCT.md`, `DESIGN.md`, `ROADMAP.md`, `references/` — never stage or commit `docs/product/STATE.md`).
  - Show a crisp **Blueprint Diff Summary** table:
    `| Feedback item | Files updated | Roadmap slot / action |`
  - Call out any open-PR overlap warnings discovered in Step 1.
  - If on a clean working tree and the repo uses PRs, offer (or commit if asked) `docs(product): apply founder feedback (<slug>)`.
- **Immediate fix (`"/cook change"` or user asks to fix/implement right now):**
  - Complete Steps 1–3 first, then immediately proceed with **Phase 5** of the `cook` skill to implement, prove, review, and ship the fix to `dev`.

## Anti-Patterns (Forbidden)

- Never rewrite unrelated sections of `PRODUCT.md` or `ROADMAP.md` that the feedback didn't touch.
- Never silently drop a user point — every single sentence or screenshot from the user must appear in the summary table (even if routed to `Parked / vNext`).
- Never leave vague roadmap bullets like *"improve UI"* — always translate into concrete shell/behavior changes + `Given / When / Then` proof.
