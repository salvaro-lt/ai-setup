# UI Polish Chain — Signal-to-Skill Routing Matrix

Use this matrix in Stage 1 to select the exact skills and `impeccable` sub-commands to run in Stages 2–5. Run only passes backed by real evidence from Stage 1; skip dimensions that already score clean.

## 1. Signal → Skill / Pass Map

| Observed Signal (Baseline / Critique / Audit / Visual Bar) | Stage | Skill / Pass | Key Outcome |
| :--- | :---: | :--- | :--- |
| Marketing, landing, company, product, shop, studio, SaaS, or game site (`Persuade` / `Experience`) | 0 / 2 / 5 | `frontend-design` + `design-taste-frontend` skills | Subject-grounded identity, anti-slop layout, 1 section/screen, real UI/photos, dealt moments |
| Missing `PRODUCT.md` / `DESIGN.md` | 0 / 5 | `impeccable` (`init.md` / `document.md`) | Product truth & visual system documented |
| Full redesign or brand-new surface (`--redesign`) | 0 | `impeccable` (`shape.md` → `new-work.md`) + `frontend-design` + `design-taste-frontend` | Locked direction contract & visual world |
| Need multiple live UI directions to compare (`--variants`) | 0 | `prototype` skill | Interactive multi-variant switcher |
| Adding/replacing toast, drawer, dialog, cmd menu, chart, OTP | 0 | `pick-ui-library` skill (+ `ask-sonner` for Sonner) | Trusted accessible primitive instead of fragile hand-roll |
| Crowded spacing, jagged alignment, weak hierarchy, narrow `max-w-*` data tables | 2 | `impeccable` (`layout.md`) + `nextjs` | Crisp grid, rhythm, optical alignment, full-width data |
| Card-inside-card soup, redundant eyebrows/kickers, modal overuse, visual noise | 2 | `impeccable` (`distill.md`) | Stripped to essence |
| Bland `Persuade`/`Experience` vs noisy `Operate`/`Read` | 2 | `impeccable` (`bolder.md` **OR** `quieter.md`) | Mode-matched ambition *(never run both on same region)* |
| Repeated one-off widgets or inline style duplication | 2 | `impeccable` (`extract.md`) | Consolidated tokens & shared components |
| Flat type scale, missing `tabular-nums`, wide prose, awkward wraps | 3 | `impeccable` (`typeset.md`) | Clear scale, `65–75ch` measure, crisp numerals |
| Hardcoded hex, low contrast (`<4.5:1`), harsh solid borders, broken dark mode | 3 | `impeccable` (`colorize.md`) + `emil-design-eng` | Semantic tokens, soft translucent shadows, dark/light parity |
| Vague errors, raw enum keys (`in_progress`), mixed LT/EN copy | 3 | `impeccable` (`clarify.md`) | Actionable errors, human microcopy, clean i18n |
| Horizontal scroll at `390px`, `100vh` jump, sticky touch hover, iOS input zoom, tiny targets | 3 | `impeccable` (`adapt.md`) + `mobile-native` skill | Native-feeling mobile web, `100dvh`, safe areas, `≥44px` targets |
| Blank empty state, broken long names/emails, huge counts, missing ARIA/focus | 3 | `impeccable` (`harden.md`, `onboard.md`) + `break-ui` skill | All 6 states polished + worst-case data resilience + WCAG AA |
| Page jumps when fonts, images, or async data arrive | 3 | `fix-layout-shift` skill | Root-cause CLS eliminated |
| Static/jarring transitions, `scale(0)` popovers, bad easing, sluggish tooltips | 4 | `emil-design-eng` + `animate` skill *(or `animate-expo`)* | Tactile, interruptible, origin-aware motion with right curves |
| Multiple elements entering or transitioning together | 4 | `choreograph` skill | Coordinated lead/follow/overlap/stillness |
| Draggable cards, swipeable drawers/sheets, physical spring feel | 4 | `gestures` + `apple-design` skills | 1:1 finger tracking, release velocity, mid-motion catch |
| Annoying motion on keyboard shortcuts, high-frequency actions, or every section | 4 | `remove-animations` skill | Fast, zero-friction power-user feel |
| Dropped frames, layout-property animations, heavy blurs/shadows | 4 | `animation-performance` + `review-animations` skills + `impeccable` (`optimize.md`) | Composite-only 60fps + strict Emil animation review |
| Unstyled browser defaults (selection, scrollbars, focus rings), flat micro-interactions | 4 | `impeccable` (`delight.md`, opt-in `overdrive.md`) | Themed browser surfaces & cohesive craft finish |
| Final whole-path sweep, dead CSS cleanup, close critique snapshot | 5 | `impeccable` (`polish.md` + `detect`) | Ship-ready coherence |
| Session design corrections that future agents should obey | 5 | `learn-taste` + `feedback` skills | Durable rules with *why* saved in `DESIGN.md` |

## 2. Mode Calibration Quick Guide

| Surface Mode | Typical Screens | Primary Skills Leading the Chain | Restraint Rule |
| :--- | :--- | :--- | :--- |
| **Operate** | Dashboards, CRUD tables, admin, editors, settings | `impeccable`, `emil-design-eng`, `break-ui`, `fix-layout-shift`, `mobile-native`, `remove-animations`, `animate`, `review-animations`, `cook` visual-bar, `nextjs` | Scanability and speed beat ornament; keep 1 primary CTA, calm surfaces, and zero motion on keyboard/high-frequency actions. |
| **Persuade** | Landing pages, company/product sites, pricing, campaigns | `frontend-design`, `design-taste-frontend`, `impeccable`, `emil-design-eng`, `animate`, `choreograph`, `fix-layout-shift`, `mobile-native`, `review-animations` | Full commitment to visual world; 1 section per screen, equal edges, real product UI/photos, anti-slop discipline. |
| **Read** | Docs, articles, guides, help, changelogs | `impeccable`, `emil-design-eng`, `fix-layout-shift`, `mobile-native`, `remove-animations` | Reading measure `65–75ch`, crisp hierarchy, zero distracting motion. |
| **Experience** | Portfolios, galleries, interactive demos, showcases | `frontend-design`, `design-taste-frontend`, `impeccable`, `emil-design-eng`, `apple-design`, `gestures`, `choreograph`, `animate`, `animation-performance` | Artifact leads from viewport 1; fluid physical motion inside 60fps budget. |

## 3. Connected Skills Inventory

- **Design Direction & Taste:** `impeccable` skill, `frontend-design` skill, `design-taste-frontend` skill, `emil-design-eng` skill, `learn-taste` skill.
- **Motion & Interaction (Emil Kowalski suite):** `animate`, `animate-expo`, `animation-performance`, `animation-vocabulary`, `apple-design`, `ask-emil`, `ask-sonner`, `choreograph`, `find-animation-opportunities`, `gestures`, `improve-animations`, `remove-animations`, `review-animations`.
- **Resilience, Layout & Mobile:** `break-ui`, `fix-layout-shift`, `mobile-native`, `pick-ui-library`, `prototype`.
- **Quality Bar, Stack & Proof:** `cook` skill (`visual-bar.md`), `nextjs` skill, `feedback` skill, `testing` skill, `verification-before-completion` skill.
- **Optional Ship Pipeline (`--ship`):** `code-review`, `definition-of-done`, `file-pr`, `full-send`.
