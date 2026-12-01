# Blueprint Templates (`docs/product/`)

Keep every file tight, scannable, and concrete. Long prose gets ignored; crisp tables and checklists get followed.

---

## 1. `docs/product/PRODUCT.md`

```markdown
# Product Blueprint: <Product Name>

## Vision & Target User
- **What it is:** <1-2 sentences>
- **Primary daily user(s):** <roles + what they spend 80% of their day doing>
- **UI Language:** <e.g., Lithuanian (LT) / English (EN)>

## Core Domain Entities
| Entity | Purpose | Lifecycle / States | Key Relations |
| :--- | :--- | :--- | :--- |
| `<entity>` | <purpose> | `<draft -> active -> archived>` | `<belongs to / links to>` |

## Core End-to-End Journeys (Definition of Finished)
1. **<Journey Name>:** <User starts at A -> does B -> gets outcome C -> persists across reload>
2. **<Journey Name>:** ...

## System Invariants (Never Violate)
- **Clients are non-technical — pure solutions only:** Client-facing UI never leaks technical jargon, raw JSON, AI prompts, model names, queue internals, or developer controls.
- **Admin-only Technical Playgrounds (`/app/admin/testing`):** Complex backend/AI/email/pricing/automation workflows add/upgrade tabs inside `/app/admin/testing` with safe dry-run simulation and full technical X-ray traces (hidden & 404/403 for client users).
- **Extend & improve existing systems first (continuation & consistency):** Always update, improve, and extend existing platform systems — **extensible CRM** (objects/fields/connections/timeline), **Automations** (triggers/tools/workflows), **Files/Storage** (private S3/MinIO + record links), **Documents/Email Templates**, **Security Controls** (`requirePermission`/RBAC, Postgres RLS, tenant isolation, audit logging), and **Feature Flags / Module Gating** — instead of building parallel new silos.
- **AI-Native on every corner (JEV + configured LLMs):** Embed contextual AI help throughout the product — use **JEV** (`@app/platform/typesafe`) for fast structured routing/classification/gating/NL builders and **configured LLMs** (`Administration → AI models`, `AiTextarea`, smart drafts/prefills/summaries) plus typed `/app/ai` assistant tools with permission & write-approval guards.
- **Interactive Onboarding & Demo Wizard ("Animatable Educational Movie"):** Extend and maintain the in-app spotlight Wizard (`product-tour.tsx` / `onboarding.tsx`) with smooth focus animations, `[data-tour-target]` anchors, and temporary in-memory illustrative demo data (zero DB writes) so users can click to learn any area and founders can run captivating customer demos.
- **Perceived Performance & Reload-Safe Live Progress:** Never block/hide the UI for multi-second operations — show instant shells, optimistic mutations, and animated step-by-step live progress (`✓ X → ● Y → ○ Z`) backed by server-persisted job state so browser reloads or tab navigation NEVER cancel work and always re-attach seamlessly.
- Disabled modules & off feature flags show zero nav items, zero panels, and return 403/404 on routes/RPCs.
- Every mutation enforces auth + tenant RLS and handles optimistic rollback on error.
- Background/scheduled jobs fail loud on missing config/auth rows (never silently process 0).
- Retiring any field/route/view deletes all call sites, saved views, and fallbacks repo-wide.

## Explicit Non-Goals (V1)
- <What we are NOT building yet>
```

---

## 2. `docs/product/DESIGN.md`

```markdown
# Visual System & Locked UI Shells

## Visual North Star
- **Reference products:** <e.g., Linear (density & typography), Attio (tables & record drawers), Superhuman (inbox triage)>
- **Reference screenshots:** `docs/product/references/`
- **Aesthetic summary:** <3 bullet points max, e.g., high-craft calm neutral surfaces, crisp 1px hairlines, restrained single accent>

## Hard Design Tokens
- **Surfaces:** Primary canvas `<token>`, subtle elevated surface `<token>`, hairline border `<token>`
- **Accent:** Exactly ONE primary action color `<token>`; semantic colors (`success`, `warning`, `danger`) reserved strictly for status/feedback
- **Typography:** `<font family>`, tight heading tracking, `tabular-nums` for numbers/dates/counts
- **Density & Spacing:** 4px grid; compact operational density (never bloated marketing padding)

## Locked Page Shells (ALL Screens Must Compose From These)
> **Rule:** Never invent ad-hoc page layouts. Every route uses one of these canonical shells.

| Shell | Component Path | Use For |
| :--- | :--- | :--- |
| App Frame & Nav | `<path>` | Persistent sidebar/topbar, workspace switcher, module-gated nav |
| Split-Pane Inbox | `<path>` | Triage list + reading/action pane + keyboard navigation |
| Data Table & Views | `<path>` | Filter bar, saved views, clean columns, bulk actions |
| Record Detail | `<path>` | Header + main timeline/content + right properties inspector |
| Settings & Drawers | `<path>` | Clean 2-column settings sections, create drawers, `Cmd+K` |
| Guided Onboarding & Demo Wizard | `<existing product-tour.tsx / onboarding.tsx path>` | On-demand animated spotlight walkthrough ("educational movie") with Play/Pause/Next controls and temporary in-memory illustrative demo data (zero DB pollution) |
| Admin Testing Workspace (`/app/admin/testing`) | `<existing TestingShell / TestingView path>` | Super/admin-only manual testing playgrounds (presets + custom inputs + dry-run toggle) + Technical X-Ray trace inspector (steps, rules, prompts, state diff, rendered output) |

## Canonical Interaction Patterns (Identical Across Every Module)
> **Rule:** Never invent a one-off CRUD UX on a single screen. Every module reuses these exact patterns:

| Action | Canonical Pattern |
| :--- | :--- |
| **Create / Add** | Single primary top-right CTA (`+ New <Item>`) opening the standard slide-over drawer/modal with only essential fields visible up front (`More options` collapsed by default) |
| **Edit** | Consistent inline edit or right-hand drawer save with clear dirty/saving feedback |
| **Archive / Delete** | Reversible actions (archive/dismiss) run optimistically with an **Undo** toast; irreversible deletes always use the shared confirmation dialog explaining exact impact |
| **Motion, Drag-and-Drop & Live Progress** | Use Framer Motion (`framer-motion` / `motion/react`) for drag-and-drop, status transitions, Wizard guidance, and live `✓ X → ● Y → ○ Z` progress timelines (GPU `transform`/`opacity` only, `<MotionConfig reducedMotion="user">`, peak 60fps); server-persisted jobs survive browser reload and re-attach automatically |
| **Errors & Validation** | Plain-language **what happened + how to fix it** (inline on fields + actionable banner/toast with 1-click retry where possible; never `"Something went wrong"` or raw codes) |

## Anti-Ugly & Anti-Overload Rules (Forbidden Patterns)
- No technical jargon, raw prompts, JSON dumps, or debug controls in client-facing screens (those belong strictly in `/app/admin/testing`)
- No inconsistent CRUD patterns (e.g., different Add button placements or delete modals across pages)
- No cognitive overload — never dump every advanced field, toggle, or setting onto the default screen (use progressive disclosure so a new user understands the screen in <5 seconds)
- No vague or raw errors (`"Something went wrong"`, `"500"`, stack traces) — always explain what happened and how to fix it
- No card-inside-card-inside-card nesting
- No walls of colorful status pills/badges (max 1–2 restrained indicators per row)
- No unstyled default browser scrollbars, clipped labels, or orphan buttons
- No raw spinners replacing whole pages (use calm skeletons or inline pending states)
- No blank empty states (every empty view has a concise 1-line explanation + 1 clear CTA)
```

---

## 3. `docs/product/ROADMAP.md`

```markdown
# Product Roadmap

**Autonomy Mode:** `full-cook` | `milestone`
**Checkpoint Every:** `2` milestones *(default in `full-cook`; set `3` or `unattended` only when explicitly requested)*
**Milestone PR Size Target:** ≤ 1,500 net added lines *(split larger milestones into `M<N>a` / `M<N>b`)*

## [ ] M0: Visual System & Locked Shells
- **Deliverable:** Design tokens + locked client shells (+ polishing existing `/app/admin/testing` workspace) rendered in dev-only `/_design` gallery with realistic data, empty, loading, and error states.
- **Gate:** Founder visual approval on desktop (1440px) + mobile (390px) screenshots.

## [ ] M1: <Milestone Name — e.g., Unified Inbox & Email Logic>
- **Shells used:** App Frame, Split-Pane Inbox, Record Detail Drawer, `/app/admin/testing` (`TestingShell` / `TestingView`)
- **Slices:**
  1. `[ ]` Schema, RLS, seed/bootstrap data, and core RPCs
  2. `[ ]` Clean client-facing UI composed from Split-Pane shell + optimistic actions (plain business language, zero jargon)
  3. `[ ]` `/app/admin/testing` Playground tab (preset + custom inputs, safe dry-run simulation, step-by-step trace/prompts/rules/state diff/rendered output)
  4. `[ ]` Edge states (module OFF, client blocked from `/app/admin/testing` with 404/403, empty, error rollback) + E2E journeys
- **Acceptance Journeys (Playwright + DB):**
  1. Given ..., when ..., then ... (persists after reload)
  2. Given super/admin opens `/app/admin/testing` and runs a scenario in dry-run mode, when execution finishes, then step-by-step technical trace, rule hits, and rendered preview display with zero real side effects (and non-admin users receive 404/403)
  3. Given module is disabled, when visiting route or calling RPC, then hidden in nav and blocked with 403/404
  4. Given 0 items, when opening page, then clean empty state with primary CTA renders

## [ ] M2: <Next Milestone Name>
...
```

---

## 4. `docs/product/STATE.md` *(Local-Only — Gitignored)*

> **Multi-player rule:** Add `docs/product/STATE.md` to `.gitignore` and **never commit it in PRs**. Each developer/coordinator keeps local thread handoff state here; derive shared global progress from `docs/product/ROADMAP.md` (`[x]` shipped) + open GitHub PRs (in-flight).

```markdown
# Local Cooking State (Untracked / Gitignored)

- **Active Milestone:** M0
- **Branch / Worktree:** `feat/m0-design-system`
- **Claimed PR:** `#<num>` *(draft | ready)*
- **Last Completed (Local):** —
- **Batch Progress:** `0 / 2` milestones since last founder checkpoint
- **Verification Commands:**
  - `pnpm typecheck && pnpm lint && pnpm test:unit`
  - `pnpm test:database`
  - `pnpm e2e <spec>`
- **Open Issues / Blockers:** None
```
