# Visual & Usability Quality Bar (10-Point Critique Rubric)

Run this critique against **actual rendered screenshots** (desktop `1440px` + narrow `390px`) side-by-side with `docs/product/references/` and `docs/product/DESIGN.md` before finishing Milestone 0 and every subsequent Milestone.

Never judge visual quality by reading JSX alone.

## The 10-Point Screenshot & Usability Check

| # | Check | Pass Criteria | Instant Fail (Must Fix) |
| :--- | :--- | :--- | :--- |
| **1** | **Shell Compliance** | Screen clearly matches one of the locked shells in `DESIGN.md` | Improvised layout, mismatched sidebar/header heights, inconsistent padding |
| **2** | **Surface & Border Calm** | Clean hierarchy using subtle surface contrast + crisp 1px hairlines | Card-inside-card-inside-card soup, heavy drop shadows, muddy grey-on-grey |
| **3** | **Typography & Hierarchy** | One clear focal point per view; crisp title/body/muted scale; `tabular-nums` on data | Everything looks same weight/size; awkward line wraps; noisy all-caps everywhere |
| **4** | **Color Restraint** | Calm neutrals dominate; single accent color draws eye to the 1 primary CTA | Rainbow badge walls, multiple competing primary buttons on one screen |
| **5** | **Alignment & Truncation** | Columns, baselines, icons, and row heights align; long text truncates gracefully with tooltips | Jagged rows, overflowing text, clipped action buttons, misaligned icon/label pairs |
| **6** | **6-State Polish** | Populated, loading, empty, error, disabled, and optimistic states all look intentional | Blank white box on empty, jarring layout shift on load, silent fail on error |
| **7** | **Copy & Localization** | Crisp, human, concise microcopy in the target language (no dev jargon or mixed LT/EN) | Placeholder text, raw enum keys (`in_progress`), verbose robotic paragraphs |
| **8** | **Narrow / Mobile (`390px`)** | No horizontal overflow; primary action remains reachable; drawers/tables adapt cleanly | Cut-off buttons, squished 4-column tables, horizontal page scroll |
| **9** | **Interaction Consistency** | Add/create, edit, archive/delete, filter, and confirm/Undo patterns match the canonical patterns in `DESIGN.md` across every module | One-off delete modal, inconsistent Add button placement, mixed Undo vs hard-delete patterns |
| **10** | **Instant Clarity & Actionable Errors** | First-time user understands the screen in <5s (essential controls up front, advanced options tucked via progressive disclosure); every error states **what happened + how to fix it** | Wall of complex fields/toggles dumped on screen at once; vague `"Something went wrong"` or raw error codes |

## Runtime Cleanliness & Performance Check (Mandatory Alongside Visual Check)
- **0** browser console errors
- **0** uncaught promise rejections
- **0** unexpected `4xx`/`5xx` network requests during normal flows
- **0** React hydration mismatch warnings
- **Peak 60fps motion:** Framer Motion animations (`drag-and-drop`, status transitions, Wizard spotlights) animate GPU-composited `transform`/`opacity` only, respect `prefers-reduced-motion`, and cause zero scroll/table layout jank
- **Perceived speed & reload-safe progress:** No blank/frozen multi-second waits — slow tasks immediately render animated live step progress (`✓ X → ● Y → ○ Z`) backed by server-persisted state that survives browser reload without canceling work

## Rule on Fixing
Fix all concrete failures in **one focused pass**, re-capture the affected screenshot(s) to confirm the fix visually, and move on. Do not loop endlessly on subjective taste tweaks.
