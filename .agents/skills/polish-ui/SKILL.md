---
name: polish-ui
description: "End-to-end UI polish chain connecting impeccable, frontend-design, design-taste-frontend, Emil Kowalski's UI/animation skills, cook visual-bar, nextjs, and live verification. Use for 'awesome ui', 'polish ui', '/polish-ui', or 'make the ui awesome'."
user-invocable: true
argument-hint: "[target] [--redesign | --variants | --audit-only | --ship]"
---

# Polish UI — Full UI Craft Chain

One trigger (`awesome ui`, `polish ui`, `/polish-ui`) that connects every UI skill — `impeccable`, `frontend-design`, `design-taste-frontend` (Taste Skill), Emil Kowalski's design-engineering & motion suite (`emil-design-eng`, `animate`, `review-animations`, `improve-animations`, `animation-performance`, `break-ui`, `fix-layout-shift`, `mobile-native`, `gestures`, `choreograph`, `apple-design`, `remove-animations`, `learn-taste`, and more), `cook` visual-bar, `nextjs`, and live browser proof — into one bounded pipeline.

## Modes & Flags

| Request | Mode | Behavior |
| :--- | :--- | :--- |
| `awesome ui [target]` / `/polish-ui [target]` *(default)* | **Elevate & Polish** | Preserve incumbent product truth, behavior, and factual copy; run full diagnosis → targeted craft chain → motion & mobile polish → live visual verification. |
| `awesome ui --redesign [target]` (or explicit redesign / new surface) | **Redesign / New Surface** | Run `impeccable` `shape` + `new-work`, `frontend-design` aesthetic direction, and `design-taste-frontend` on marketing/landing/company/product sites; lock direction once, then execute Stages 2–5. |
| `awesome ui --variants [target]` | **Interactive Variants** | Use the `prototype` skill to build multiple distinct live versions behind a switcher before polishing the chosen winner. |
| `awesome ui --audit-only [target]` | **Diagnose Only** | Run Stages 0–1 (baseline screenshots + `critique` + `audit` + `detect` + `break-ui` + `fix-layout-shift` + `improve-animations` + 10-point visual bar) and output the ranked UI Polish Plan without editing code. |
| `awesome ui --ship [target]` | **Polish & Ship** | Run Stages 0–5, then hand off to the `code-review`, `definition-of-done`, and `file-pr` (or `full-send`) skills. |

## Core Rules

1. **Launch the chain — never stall on a menu.** Invoking this skill is explicit permission to execute the entire pipeline end-to-end. Never stop at `impeccable`'s bare command menu or `ask-emil`, and never ask permission between stages. Ask one concise question only when a missing product/copy or redesign-vs-refinement decision would materially change the result.
2. **Never judge UI from JSX alone.** Always inspect the real rendered app at desktop (`1440×900`) and mobile (`390×844`) widths in both light and dark themes (where dark theme exists).
3. **Batch browser trips & cap loops.** Run at most **2 screenshot trips** by default (Before baseline + After verification), plus **at most 1 bounded fix pass** if P0/P1 visual, CLS, responsive, or runtime defects remain. Never loop endlessly on subjective taste tweaks.
4. **Load craft floors before the first edit.** Read `impeccable` `reference/craft-floor.md` AND the `emil-design-eng` skill immediately before editing UI code. On new/reshaped or marketing/company/product surfaces (`Persuade` / `Experience`), also load the `frontend-design` and `design-taste-frontend` skills.
5. **Clean teardown.** Stop every dev server, watcher, or `impeccable live-server` you started before reporting.

---

## Stage 0: Scope, Context, Taste & Stack Rules

1. **Resolve target:** Use the user-named route/component/surface; otherwise target changed UI files (`git status --short`, `git diff --name-only`) or the app's primary user-facing screens.
2. **Load `impeccable` context:** Run `<impeccable-dir>/scripts/impeccable context` once (with `--target <path>` when scoped). If unavailable, read `PRODUCT.md`, `DESIGN.md` / `docs/product/DESIGN.md`, design tokens, and shared primitives directly.
   - Missing `PRODUCT.md` on a greenfield surface → run `impeccable` `init`.
   - Missing `DESIGN.md` on an existing styled repo → infer from tokens/code (and run `impeccable` `document` / `learn-taste` at finish).
3. **Set the surface mode** (from the `impeccable` skill):
   - **`Operate`** (app UI, dashboards, CRUD, editors, admin, settings) — precision, scanability, calm restraint; lead with `impeccable` + `emil-design-eng` + `cook` visual-bar.
   - **`Persuade` / `Experience`** (landing pages, company/product/SaaS/shop/studio/game sites, portfolios, showcases) — full creative commitment; activate the `frontend-design` and `design-taste-frontend` skills (distinct subject-matter identity, anti-slop layout, 1-section-per-screen pacing, equal edges, real product UI/photos, dealt moments) alongside `impeccable`.
   - **`Read`** (docs, articles, guides, changelogs) — reading measure `65–75ch`, calm hierarchy, minimal motion.
4. **Load stack & library rules:**
   - Read `AGENTS.md`, `LESSONS.md`, and `.agents/cook.config.md` if present.
   - On Next.js / system-template repos, apply the `nextjs` skill UI rules (shadcn/ui, Lucide icons, Tailwind v4 semantic tokens, full-width `content-frame.tsx`, `getT()`/`useT()` `lt`+`en` i18n).
   - If adding or replacing UI primitives (toasts, drawers, dialogs, command menus, OTP, charts, virtualization), consult the `pick-ui-library` skill (and the `ask-sonner` skill for Sonner toasts) instead of hand-rolling fragile components.
5. **Redesign / Variants gate:**
   - `--redesign`: run `impeccable` `shape` + `new-work` + `frontend-design` (plus `design-taste-frontend` page plan on `Persuade`/`Experience`) and get one direction lock.
   - `--variants`: use the `prototype` skill to build distinct live options behind a switcher and lock the winner before Stage 2.

---

## Stage 1: Live Baseline & Multi-Lens Diagnosis

Diagnose before editing so every pass fixes verified evidence.

1. **Capture live baseline:** Start or connect to the app locally and open the target view(s) (prefer J5 `preview_*` tools when available; otherwise Playwright/headless browser). Capture **Before** screenshots at:
   - Desktop `1440×900` (light + dark if supported)
   - Mobile `390×844` (light + dark if supported)
   - Record runtime cleanliness: console errors, uncaught rejections, React hydration warnings, unexpected `4xx`/`5xx` requests.
2. **Run multi-lens audit:**
   - **Design & UX Critique (`impeccable` + `cook`):** Apply `impeccable` `critique` criteria + the `cook` skill's **10-Point Visual Bar** (`cook/references/visual-bar.md`).
   - **Technical & Detector Audit (`impeccable`):** Run `impeccable` `audit` checks (a11y/contrast/keyboard, perf, theming, responsive, integrity) + `<impeccable-dir>/scripts/impeccable detect --json <target>` on web markup.
   - **Worst-Case Data & Layout-Shift Audit (Emil):** Check edge-case failure modes from the `break-ui` skill (long names, unbreakable strings, `0` / huge counts, empty/missing fields) and layout jumps from the `fix-layout-shift` skill (font/image/async-data CLS).
   - **Motion Audit (Emil):** Spot missing purposeful transitions (`find-animation-opportunities` skill) AND noisy animations that should be cut (`remove-animations` skill — e.g., keyboard shortcuts, high-frequency CRUD tables, repetitive section fade-ins); use the `improve-animations` skill for animation-heavy codebases.
3. **Build the UI Polish Plan:** Triage strictly in priority order:
   1. **P0 — Broken / Runtime / A11y / CLS:** broken interactions, console/network/hydration errors, inaccessible focus/contrast, horizontal overflow at `390px`, jarring layout shifts.
   2. **P1 — States, Structure, Edge Cases & System Drift:** missing 6 states, `break-ui` overflow/truncation failures, card-in-card soup, weak hierarchy, hardcoded colors, one-off widgets.
   3. **P2 — Craft, Taste, Motion, Mobile & Delight:** typography/measure/`tabular-nums`, color restraint, microcopy/i18n, tactile Emil motion/gestures, `mobile-native` feel, themed browser surfaces.
   - Select exact passes from [references/chain-matrix.md](references/chain-matrix.md).
   - If `--audit-only`, stop here, tear down any started server, and present the plan + baseline screenshots.

---

## Stage 2: Foundation, Taste & Structure Pass

Load `impeccable` `reference/craft-floor.md` and the `emil-design-eng` skill now — before any UI edit.

Apply only the structural passes triggered by Stage 1 (see [references/chain-matrix.md](references/chain-matrix.md)):

- **`frontend-design` + `design-taste-frontend` skills** *(on `Persuade` / `Experience` or reshaped surfaces)* — Ground identity in the subject matter, refuse generic AI tells (template card grids, cliché cream/neon defaults, single-word italic accents, unnecessary eyebrows), enforce 1 section per screen, equal edges, real product UI/photos, and intentional dealt moments.
- **`impeccable` `layout`** — Fix spacing scale, visual rhythm, alignment, edge-to-edge data density, and optical alignment.
- **`impeccable` `distill`** — Strip card-inside-card soup, redundant eyebrows/kickers, decorative chrome, and unnecessary modals.
- **`impeccable` `bolder` OR `quieter`** *(mutually exclusive per surface)* — `bolder` for bland `Persuade`/`Experience`; `quieter` for noisy `Operate`/`Read`. Never run both on the same region.
- **`impeccable` `extract`** — Consolidate repeated one-off styles/markup into shared tokens and primitives.

---

## Stage 3: Craft, States, Edge-Case & Mobile Pass

Batch the relevant passes into cohesive edits (never rewrite the same file repeatedly):

- **`impeccable` `typeset`** — Crisp focal hierarchy, size/weight steps, `tabular-nums` on numbers/tables, `65–75ch` prose measure, balanced headings.
- **`impeccable` `colorize`** — Semantic tokens only, WCAG contrast (`≥4.5:1` / `≥3:1`), single primary accent restraint, semi-transparent shadows/borders over harsh solid lines (`emil-design-eng`), light + dark parity.
- **`impeccable` `clarify`** — Human microcopy in target language, action-named buttons, errors stating **what happened + how to fix**, zero raw enum keys. Preserve factual/commercial copy unless asked.
- **`impeccable` `adapt` + `mobile-native` skill** — Fluid `1440px` + `390px`, zero horizontal scroll, `≥44×44px` touch targets, `100dvh` (no `100vh` jump), safe areas, no sticky hover on touch, no tap-highlight flash, no iOS input zoom.
- **`impeccable` `harden` & `onboard` + `break-ui` skill** — Complete all 6 states (populated, loading, empty, error, disabled, optimistic), survive worst-case data (long names, unbreakable emails, 0/huge counts, missing fields) with clean truncation + tooltips, keyboard focus rings, logical tab order, ARIA.
- **`fix-layout-shift` skill** — Fix root causes of CLS (explicit dimensions/aspect ratios, skeleton parity, stable font fallbacks, non-jumping buttons).

---

## Stage 4: Motion, Gestures, Delight & Performance Pass

Elevate feel without slowing down power users — pick only what the surface earns:

- **`emil-design-eng` + `animate` skill** *(or `animate-expo` on React Native/Expo)* — Decision-ordered motion: animate only when purposeful, tactile button press feedback, never `scale(0)` entrances, origin-aware popovers, smart tooltip groups (skip delay on rapid sibling hover), `ease-out` entrances, interruptible CSS/spring transitions, `@starting-style` where supported.
- **`choreograph` skill** — Coordinate multi-element entrances/transitions (what leads, what follows, overlap, and what stays still).
- **`gestures` & `apple-design` skills** — When drag, swipe, drawers, sheets, or fluid physical interactions exist: 1:1 finger tracking, release velocity carryover, mid-motion catch/interruptibility.
- **`remove-animations` skill** — Remove motion that hurts speed (keyboard shortcuts, high-frequency actions, gratuitous fade-ins on every section).
- **`animation-performance` & `review-animations` skills** — Strict composite-only animation audit (60fps frame budget, off-main-thread when busy, intentional `prefers-reduced-motion`).
- **`impeccable` `delight` & `optimize`** — Theme browser surfaces (`::selection`, carets, scrollbars, focus rings, underline offsets) from the palette; eliminate image/render bottlenecks. Use `overdrive` only when explicitly requested on `Persuade`/`Experience`.

---

## Stage 5: Final Polish, Visual Proof, Taste Capture & Ship Gate

1. **Final `polish` sweep:** Follow `impeccable` `reference/polish.md` — whole-path check (arrival → action → empty → error → recovery), strip debug logs/dead CSS/unused imports, close any cleared `impeccable` critique snapshot.
2. **Automated UI detectors & gates:**
   - Run `<impeccable-dir>/scripts/impeccable detect --json <changed-files>` on web markup and fix real findings.
   - If `design-taste-frontend` scripts are installed for this surface, run its checker/gate (`scripts/gate.mjs` / `scripts/copy-lint.mjs` / `scripts/consistency.mjs`) and fix gate failures.
3. **Capture After screenshots & re-score:** Re-inspect the live rendered app at desktop (`1440×900`) and mobile (`390×844`) in light & dark modes. Confirm:
   - All 10 checks in `cook/references/visual-bar.md` pass.
   - **0** console errors, **0** uncaught rejections, **0** hydration warnings, **0** unexpected `4xx`/`5xx` requests, **0** visible layout shifts.
   - If any P0/P1 defect remains, run **at most 1 targeted fix pass** and re-capture only the affected view(s).
4. **Teardown:** Stop any dev server, watcher, or `impeccable live-server` you started.
5. **Fresh verification gate:** Follow the `verification-before-completion` skill (and the `testing` skill when UI/E2E specs apply) — run project `typecheck`, `lint`, relevant tests, and `build`, and verify fresh passing output.
6. **Capture durable taste & design rules:**
   - If the session surfaced reusable design corrections or updated tokens/shells, run the `learn-taste` skill (and `feedback` / `impeccable document`) to record those rules with their *why* in `DESIGN.md` / `docs/product/DESIGN.md`.
7. **Optional review / ship (`--ship` or user asked):**
   - Run an independent visual + diff review via the `code-review` skill (1 reviewer from a distinct provider, `≤150` words, blocking defects only, max 1 fix round) with desktop + mobile screenshots.
   - Run the `definition-of-done` skill and open/ship the PR via the `file-pr` or `full-send` skill.

---

## Final Report Format

Keep the report crisp and evidence-backed:
- **Target & Mode:** route/component(s), surface mode (`Operate`/`Persuade`/`Read`/`Experience`), chain mode.
- **Chain Executed:** skills/passes run vs skipped (1 line each, with reason).
- **Before → After Scorecard:** `impeccable detect` count, `design-taste-frontend` gate (if applicable), CLS/runtime errors (`0/0/0`), animation review status, and `cook` 10-Point Visual Bar pass summary.
- **Verification:** exact commands run and pass/fail results.
- **Visual Proof:** before & after desktop (`1440px`) + mobile (`390px`) screenshots (light/dark).
