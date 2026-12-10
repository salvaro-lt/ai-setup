# Style guide library

A style guide is a complete, locked visual system: type, colour, layout,
components, motion, imagery and voice. Choose one in Phase 1, write it out
in `STYLE.md` in Phase 3, and build only from it in Phase 4. Mixing two
guides on one page is not allowed; the audience switcher changes content,
never style.

Every guide fills the same **token contract**, which `assets/template.html`
reads. Paste a guide's token block over the template's `:root` blocks and
swap the font `<link>`; the components then take on the style. Each guide
also has a short **signature** CSS block: the one or two moves that make it
recognisable. Paste it at the end of the template's `<style>`.

| id | Name | Mood | Best for |
| --- | --- | --- | --- |
| `editorial` | Executive Editorial | Calm, expensive paper. Numbers are the heroes. | CEO, exec, board, strategy memos |
| `swiss` | Swiss Clarity | Strict grid, black and white, one signal red. Nothing hidden. | Security, compliance, legal, finance, policy |
| `technical` | Technical Precision | Dark instrument panel, mono details, living diagrams. | Engineers, architects, SRE, API and design docs |
| `product` | Warm Product | Friendly, rounded, human. Journeys and outcomes. | Product owners, PMs, onboarding, internal launches |
| `launch` | Bold Launch | Huge type, colour blocks, confident motion. | Sales, customers, partners, design showcases |
| `data` | Data Journal | Newsroom graphics. Annotated charts carry the story. | Board, finance, analytics, research, QBRs |
| `harbor` | Harbor | Night-navy hero over parchment chart paper, old-style serif, gold and status flags. | Product and platform docs, roadmaps with status, internal launches, onboarding |

Recommended guide per audience profile (first choice, then alternative):

| Audience | First | Alternative |
| --- | --- | --- |
| exec | editorial | data |
| board | data | editorial |
| product | product | editorial |
| engineering | technical | swiss |
| architect | technical | swiss |
| risk | swiss | technical |
| ops | technical | swiss |
| sales | launch | product |
| customer | launch | product |
| onboarding | product | technical |
| finance | swiss | data |
| design | launch | product |

Offer `harbor` for platform docs and roadmaps that track status (Shipped / Charted / Horizon).

## The token contract

Every guide sets all of these, for light and for dark.

```
Fonts      --font-display --font-body --font-mono
Display    --display-weight --display-tracking --display-leading --display-transform
Surfaces   --bg --bg-alt --surface --surface-2
Text       --ink --ink-2 --muted
Lines      --line --line-strong
Accent     --accent --accent-ink --accent-soft --accent-2
Status     --good --warn --bad --good-soft --warn-soft --bad-soft
Charts     --chart-1 --chart-2 --chart-3 --chart-4 --chart-5
Shape      --radius --radius-sm --shadow
Hero       --hero-bg
Motion     --ease --dur --dur-slow --reveal-distance
```

Contrast floor: `--ink`, `--ink-2` and `--muted` on `--bg` and `--surface`
at least 4.5:1; `--accent` used as text at least 4.5:1 on `--bg`;
`--accent-ink` on `--accent` at least 4.5:1. The values below meet that.
Recheck any colour you change (`check_doc.py` checks the token pairs).

---

## 1. Executive Editorial (`editorial`)

**Thesis**: a page from a serious financial weekly. Warm paper, a confident
serif, oversized numbers, generous margins. Nothing moves that doesn't need
to.

- **Type**: display *Newsreader* (optical sizes, 500, italic for emphasis),
  body *Instrument Sans* 400/500, mono *JetBrains Mono*. Headlines are
  sentence case, tight leading (1.04), slight negative tracking. Body 18px,
  line height 1.6, measure 62ch. Numbers use tabular lining figures.
- **Colour**: warm paper and near-black ink. Accent vermilion has one job:
  marking the ask and the deltas that matter. Navy `--accent-2` for chart
  series two.
- **Layout**: 12-column grid, content in columns 3-10 on desktop, margin
  notes in 11-12. Hero is type only: eyebrow, a 2-3 line serif statement at
  up to 112px, standfirst, a hairline rule, then the KPI row with numbers at
  64px+.
- **Components**: KPI tiles without boxes, separated by hairlines; callouts
  as a left rule with italic label; tables with rules only (no zebra, no
  fills); the decision box as a framed block with a vermilion top rule.
- **Motion**: quiet. Hero headline reveals word by word (40ms stagger, 700ms
  per word), KPI numbers count up once, sections fade up 12px. No parallax.
- **Imagery**: none needed. One chart at most per section. Photos only if
  the source provides real ones.
- **Signature**: oversized serif answer on the first screen + the hairline
  KPI row. Italic serif for the single most important phrase.
- **Don'ts**: no cards with shadows, no gradients, no icons in headings, no
  more than one accent per screen.

```css
/* tokens: editorial */
:root{
  --font-display:"Newsreader",Georgia,serif;
  --font-body:"Instrument Sans",system-ui,sans-serif;
  --font-mono:"JetBrains Mono",ui-monospace,monospace;
  --display-weight:500;--display-tracking:-0.02em;--display-leading:1.04;--display-transform:none;
  --bg:#F5F1EA;--bg-alt:#EDE7DC;--surface:#FBF8F3;--surface-2:#F0EBE2;
  --ink:#17140F;--ink-2:#3B352C;--muted:#655D52;
  --line:#DDD5C7;--line-strong:#B5A994;
  --accent:#B4361C;--accent-ink:#FFF8F2;--accent-soft:#F3DED4;--accent-2:#1F3A5F;
  --good:#2F6B3A;--warn:#8A5A00;--bad:#A32020;
  --good-soft:#E1EDE2;--warn-soft:#F4E8CF;--bad-soft:#F5DCDC;
  --chart-1:#B4361C;--chart-2:#1F3A5F;--chart-3:#7A8B5C;--chart-4:#C49A52;--chart-5:#8C8377;
  --radius:2px;--radius-sm:2px;--shadow:none;
  --hero-bg:var(--bg);
  --ease:cubic-bezier(.22,1,.36,1);--dur:.5s;--dur-slow:.8s;--reveal-distance:12px;
}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){
  --bg:#14120F;--bg-alt:#1B1814;--surface:#1F1C17;--surface-2:#27231D;
  --ink:#F2ECE2;--ink-2:#CFC6B8;--muted:#A0968A;
  --line:#332E27;--line-strong:#5A5246;
  --accent:#F0784F;--accent-ink:#1A0D07;--accent-soft:#3A2017;--accent-2:#9DB7DA;
  --good:#7BC48A;--warn:#E5B158;--bad:#F08A8A;
  --good-soft:#1C2B1F;--warn-soft:#2E2410;--bad-soft:#331717;
  --chart-1:#F0784F;--chart-2:#9DB7DA;--chart-3:#A9B98A;--chart-4:#E0BC7A;--chart-5:#A39A8E;
}}
:root[data-theme="dark"]{
  --bg:#14120F;--bg-alt:#1B1814;--surface:#1F1C17;--surface-2:#27231D;
  --ink:#F2ECE2;--ink-2:#CFC6B8;--muted:#A0968A;
  --line:#332E27;--line-strong:#5A5246;
  --accent:#F0784F;--accent-ink:#1A0D07;--accent-soft:#3A2017;--accent-2:#9DB7DA;
  --good:#7BC48A;--warn:#E5B158;--bad:#F08A8A;
  --good-soft:#1C2B1F;--warn-soft:#2E2410;--bad-soft:#331717;
  --chart-1:#F0784F;--chart-2:#9DB7DA;--chart-3:#A9B98A;--chart-4:#E0BC7A;--chart-5:#A39A8E;
}
```

```css
/* signature: editorial */
.hero .display{font-size:clamp(2.6rem,6.4vw,7rem);max-width:16ch}
.hero .display em{font-style:italic;color:var(--accent)}
.kpis{border-top:1px solid var(--line-strong);gap:0}
.kpi{border:0;border-left:1px solid var(--line);background:none;border-radius:0;padding:1.25rem 1.5rem;box-shadow:none}
.kpi:first-child{border-left:0;padding-left:0}
@media (max-width:640px){.kpi{border-left:0;border-top:1px solid var(--line);padding-left:0}.kpi:first-child{border-top:0}}
.kpi-value{font-family:var(--font-display);font-size:clamp(2.6rem,5vw,4.5rem);font-weight:400}
.sec-head h2{font-size:clamp(1.9rem,3.4vw,3rem)}
```

Google Fonts: `https://fonts.googleapis.com/css2?family=Newsreader:ital,opsz,wght@0,6..72,400..600;1,6..72,400..600&family=Instrument+Sans:wght@400..600&family=JetBrains+Mono:wght@400;500&display=swap`

---

## 2. Swiss Clarity (`swiss`)

**Thesis**: International Typographic Style. A visible grid, numbered
sections, flush-left type, black and white with one signal red. Trust
through order.

- **Type**: *Archivo* for display (700, width 100-112, tracking -0.03em)
  and body (400/500), mono *IBM Plex Mono*. Large section numbers. Body 17px,
  line height 1.55, measure 66ch. All caps only for tiny labels (11-12px,
  +0.08em).
- **Colour**: white, black, grey; red only for status that needs attention
  and for the section numbers. Never red body text.
- **Layout**: strict 12-column grid. Section header spans columns 1-3
  (number + title), content in 4-12. Hero: a huge title set in the grid,
  thin column guides drawn as background lines, metadata in a ruled table.
- **Components**: tables are the main device: full black rules on top and
  bottom, hairlines between rows, mono for codes and IDs. Status shown with
  square markers (■ red, ■ amber, ■ green) plus a word, never colour alone.
  Callouts are boxed with a 2px black border.
- **Motion**: almost none. Rules draw in from left (300ms), content appears
  without travel. Respect the reader.
- **Imagery**: diagrams in black lines with red highlights only.
- **Signature**: the visible grid in the hero and giant `01`, `02` numerals.
- **Don'ts**: no rounded corners, no shadows, no gradients, no centred text.

```css
/* tokens: swiss */
:root{
  --font-display:"Archivo",system-ui,sans-serif;
  --font-body:"Archivo",system-ui,sans-serif;
  --font-mono:"IBM Plex Mono",ui-monospace,monospace;
  --display-weight:700;--display-tracking:-0.035em;--display-leading:.98;--display-transform:none;
  --bg:#FFFFFF;--bg-alt:#F4F4F2;--surface:#FFFFFF;--surface-2:#F4F4F2;
  --ink:#0A0A0A;--ink-2:#2B2B2B;--muted:#5C5C5C;
  --line:#E0E0DD;--line-strong:#0A0A0A;
  --accent:#D10F08;--accent-ink:#FFFFFF;--accent-soft:#FDE7E6;--accent-2:#0A0A0A;
  --good:#1D7A35;--warn:#946200;--bad:#D10F08;
  --good-soft:#E3F2E7;--warn-soft:#FBF0D9;--bad-soft:#FDE7E6;
  --chart-1:#0A0A0A;--chart-2:#D10F08;--chart-3:#7A7A7A;--chart-4:#B8B8B8;--chart-5:#4A4A4A;
  --radius:0;--radius-sm:0;--shadow:none;
  --hero-bg:repeating-linear-gradient(90deg,transparent 0 calc(100%/12 - 1px),var(--line) calc(100%/12 - 1px) calc(100%/12));
  --ease:cubic-bezier(.2,0,0,1);--dur:.3s;--dur-slow:.45s;--reveal-distance:0px;
}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){
  --bg:#0A0A0A;--bg-alt:#121212;--surface:#0F0F0F;--surface-2:#1A1A1A;
  --ink:#F5F5F3;--ink-2:#D6D6D3;--muted:#A3A3A0;
  --line:#262626;--line-strong:#F5F5F3;
  --accent:#FF5A4E;--accent-ink:#0A0A0A;--accent-soft:#2A0F0D;--accent-2:#F5F5F3;
  --good:#5CCB7A;--warn:#E8B04A;--bad:#FF5A4E;
  --good-soft:#0F2416;--warn-soft:#2A1F08;--bad-soft:#2A0F0D;
  --chart-1:#F5F5F3;--chart-2:#FF5A4E;--chart-3:#8F8F8C;--chart-4:#5A5A58;--chart-5:#C4C4C0;
}}
:root[data-theme="dark"]{
  --bg:#0A0A0A;--bg-alt:#121212;--surface:#0F0F0F;--surface-2:#1A1A1A;
  --ink:#F5F5F3;--ink-2:#D6D6D3;--muted:#A3A3A0;
  --line:#262626;--line-strong:#F5F5F3;
  --accent:#FF5A4E;--accent-ink:#0A0A0A;--accent-soft:#2A0F0D;--accent-2:#F5F5F3;
  --good:#5CCB7A;--warn:#E8B04A;--bad:#FF5A4E;
  --good-soft:#0F2416;--warn-soft:#2A1F08;--bad-soft:#2A0F0D;
  --chart-1:#F5F5F3;--chart-2:#FF5A4E;--chart-3:#8F8F8C;--chart-4:#5A5A58;--chart-5:#C4C4C0;
}
```

```css
/* signature: swiss */
.hero{border-bottom:2px solid var(--line-strong)}
@media (max-width:999px){.hero{background:var(--bg)}}
.hero .display{font-size:clamp(3rem,8vw,9rem);max-width:12ch}
.sec-num{font-family:var(--font-display);font-weight:700;font-size:clamp(3rem,6vw,5.5rem);color:var(--accent);line-height:.9;letter-spacing:-.04em}
@media (min-width:1000px){.sec-head{display:grid;grid-template-columns:3fr 9fr;gap:1rem 2rem;align-items:start}.sec-head .lede{grid-column:2}}
table.data thead th{border-bottom:2px solid var(--line-strong)}
table.data{border-top:2px solid var(--line-strong);border-bottom:2px solid var(--line-strong)}
.callout{border:2px solid var(--line-strong);border-radius:0}
```

Google Fonts: `https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@100..125,400..800&family=IBM+Plex+Mono:wght@400;500&display=swap`

---

## 3. Technical Precision (`technical`)

**Thesis**: an instrument panel. Dark by default, mono details, hairline
borders, and the architecture diagram alive with data flowing along its
edges. Precise, never flashy.

- **Type**: *Geist* for display (600, tracking -0.03em) and body (400),
  *Geist Mono* for eyebrows, labels, code, IDs and numbers in tables.
  Eyebrows as `// 02 — DATA FLOW` in mono 12px uppercase. Body 16.5px, line
  height 1.65, measure 72ch.
- **Colour**: near-black blue-grey surfaces, mint accent for the active
  path and links, violet `--accent-2` for the secondary path in diagrams.
  Status colours only for status. Defaults to dark: set
  `<html data-theme="dark">`; the toggle still offers light.
- **Layout**: sticky TOC on the left (desktop), content centre, optional
  right rail for "On this page" notes. Hero: title left, the architecture
  diagram right (or full width below on narrow screens) on a dot grid.
- **Components**: code blocks with file name tab and copy button; API
  tables with method pills (`GET` mint, `POST` violet, `DELETE` red); the
  diagram in a framed panel with a legend; callouts with a mono label
  (`NOTE`, `GOTCHA`, `DECISION`).
- **Motion**: diagram edges show flowing dashes along the active path (CSS
  `stroke-dashoffset`), nodes light up as their section scrolls into view.
  UI transitions 180-240ms. Reduced motion: static diagram, active path
  drawn solid.
- **Imagery**: inline SVG diagrams with real component names; real
  terminal output; no stock imagery.
- **Signature**: the live architecture diagram on the dot grid.
- **Don'ts**: no neon glow everywhere, no glassmorphism, no generic labels
  ("Service A"), no fake terminal animations typing invented output.

```css
/* tokens: technical */
:root{
  --font-display:"Geist",system-ui,sans-serif;
  --font-body:"Geist",system-ui,sans-serif;
  --font-mono:"Geist Mono",ui-monospace,monospace;
  --display-weight:600;--display-tracking:-0.03em;--display-leading:1.05;--display-transform:none;
  --bg:#F7F8FA;--bg-alt:#EEF1F5;--surface:#FFFFFF;--surface-2:#F1F4F8;
  --ink:#0B1220;--ink-2:#2A3547;--muted:#556173;
  --line:#DDE3EA;--line-strong:#B8C2D0;
  --accent:#0F766E;--accent-ink:#FFFFFF;--accent-soft:#D5F2EE;--accent-2:#6D28D9;
  --good:#15803D;--warn:#8A5700;--bad:#B91C1C;
  --good-soft:#DCFCE7;--warn-soft:#FEF3C7;--bad-soft:#FEE2E2;
  --chart-1:#0F766E;--chart-2:#6D28D9;--chart-3:#2563EB;--chart-4:#D97706;--chart-5:#64748B;
  --radius:10px;--radius-sm:6px;--shadow:0 1px 0 rgba(11,18,32,.04),0 8px 24px -12px rgba(11,18,32,.12);
  --hero-bg:radial-gradient(circle at 1px 1px,var(--line) 1px,transparent 0) 0 0/22px 22px,var(--bg);
  --ease:cubic-bezier(.2,.8,.2,1);--dur:.22s;--dur-slow:.5s;--reveal-distance:8px;
}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){
  --bg:#0A0C10;--bg-alt:#0F1218;--surface:#12161D;--surface-2:#181D26;
  --ink:#E8EDF4;--ink-2:#B8C2D0;--muted:#8592A6;
  --line:#1F2630;--line-strong:#2E3846;
  --accent:#5EEAD4;--accent-ink:#04201C;--accent-soft:#0E2A28;--accent-2:#A78BFA;
  --good:#4ADE80;--warn:#FBBF24;--bad:#F87171;
  --good-soft:#0F2A1A;--warn-soft:#2A2108;--bad-soft:#2E1212;
  --chart-1:#5EEAD4;--chart-2:#A78BFA;--chart-3:#60A5FA;--chart-4:#FBBF24;--chart-5:#94A3B8;
  --shadow:0 0 0 1px rgba(255,255,255,.02),0 12px 32px -16px rgba(0,0,0,.6);
}}
:root[data-theme="dark"]{
  --bg:#0A0C10;--bg-alt:#0F1218;--surface:#12161D;--surface-2:#181D26;
  --ink:#E8EDF4;--ink-2:#B8C2D0;--muted:#8592A6;
  --line:#1F2630;--line-strong:#2E3846;
  --accent:#5EEAD4;--accent-ink:#04201C;--accent-soft:#0E2A28;--accent-2:#A78BFA;
  --good:#4ADE80;--warn:#FBBF24;--bad:#F87171;
  --good-soft:#0F2A1A;--warn-soft:#2A2108;--bad-soft:#2E1212;
  --chart-1:#5EEAD4;--chart-2:#A78BFA;--chart-3:#60A5FA;--chart-4:#FBBF24;--chart-5:#94A3B8;
  --shadow:0 0 0 1px rgba(255,255,255,.02),0 12px 32px -16px rgba(0,0,0,.6);
}
```

```css
/* signature: technical */
.eyebrow,.sec-num{font-family:var(--font-mono);text-transform:uppercase;letter-spacing:.08em;font-size:.75rem;color:var(--accent)}
.sec-num::before{content:"// "}
.figure.diagram{background:radial-gradient(circle at 1px 1px,var(--line) 1px,transparent 0) 0 0/18px 18px,var(--surface)}
.diagram .edge.active{stroke:var(--accent);stroke-dasharray:6 8;animation:flow 1.2s linear infinite}
.diagram .edge.alt{stroke:var(--accent-2)}
@keyframes flow{to{stroke-dashoffset:-28}}
@media (prefers-reduced-motion:reduce){.diagram .edge.active{animation:none;stroke-dasharray:none}}
```

Google Fonts: `https://fonts.googleapis.com/css2?family=Geist:wght@400..700&family=Geist+Mono:wght@400;500&display=swap`

---

## 4. Warm Product (`product`)

**Thesis**: a well-made product team's internal launch page. Warm cream,
a characterful grotesk, rounded cards, a journey you can follow with your
finger. Human, outcome-first.

- **Type**: display *Bricolage Grotesque* (700, optical size), body
  *Figtree* 400/500, mono *DM Mono*. Key phrases get a marker highlight
  (accent-soft background swept in). Body 17px, line height 1.6.
- **Colour**: cream background, indigo accent for actions and progress,
  coral `--accent-2` only for highlights and the "you are here" dot.
- **Layout**: centred column (max 1120px) with full-width bands for the
  journey and the roadmap. Hero: title, one-line promise, and a
  before → after pair or the 3-step journey right on the first screen.
- **Components**: 18px-radius cards with a soft border, journey strip with
  numbered circles joined by a line that draws as you scroll, scope table
  with In / Out / Later columns as coloured chips, now / next / later
  roadmap columns, metric cards with target bars.
- **Motion**: cards rise 16px with a 60ms stagger, the journey line draws,
  the marker highlight sweeps once. Ease-out, 450ms.
- **Imagery**: real product screenshots in a soft frame when the source has
  them; otherwise simple wireframe-level diagrams. No cartoon illustrations.
- **Signature**: the drawn journey strip and the marker highlight.
- **Don'ts**: no emoji as icons, no pastel rainbow, no generic SaaS
  gradient blobs.

```css
/* tokens: product */
:root{
  --font-display:"Bricolage Grotesque",system-ui,sans-serif;
  --font-body:"Figtree",system-ui,sans-serif;
  --font-mono:"DM Mono",ui-monospace,monospace;
  --display-weight:700;--display-tracking:-0.025em;--display-leading:1.02;--display-transform:none;
  --bg:#FBF7F2;--bg-alt:#F4EDE3;--surface:#FFFFFF;--surface-2:#F7F1E9;
  --ink:#1D1A24;--ink-2:#423C4D;--muted:#665F70;
  --line:#E8DFD3;--line-strong:#CFC3B3;
  --accent:#5B4BDB;--accent-ink:#FFFFFF;--accent-soft:#E9E5FB;--accent-2:#E86A3E;
  --good:#237A4B;--warn:#855400;--bad:#B42E2E;
  --good-soft:#E0F2E7;--warn-soft:#FBEED3;--bad-soft:#FBE3E3;
  --chart-1:#5B4BDB;--chart-2:#E86A3E;--chart-3:#2F9E8F;--chart-4:#D9A400;--chart-5:#8B8496;
  --radius:18px;--radius-sm:10px;--shadow:0 1px 2px rgba(29,26,36,.04),0 10px 30px -18px rgba(29,26,36,.18);
  --hero-bg:radial-gradient(60% 50% at 85% 0%,var(--accent-soft),transparent 70%),var(--bg);
  --ease:cubic-bezier(.22,1,.36,1);--dur:.45s;--dur-slow:.7s;--reveal-distance:16px;
}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){
  --bg:#15131A;--bg-alt:#1B1822;--surface:#201D28;--surface-2:#282431;
  --ink:#F3EFF8;--ink-2:#D2CBDD;--muted:#A49CB0;
  --line:#2F2A3A;--line-strong:#463F55;
  --accent:#A99BFF;--accent-ink:#15131A;--accent-soft:#2B2550;--accent-2:#FF9A73;
  --good:#6FD39B;--warn:#F0C062;--bad:#F28B8B;
  --good-soft:#132A1E;--warn-soft:#2C2310;--bad-soft:#321818;
  --chart-1:#A99BFF;--chart-2:#FF9A73;--chart-3:#5FD3C2;--chart-4:#F0C94A;--chart-5:#A49CB0;
  --shadow:0 12px 32px -18px rgba(0,0,0,.6);
}}
:root[data-theme="dark"]{
  --bg:#15131A;--bg-alt:#1B1822;--surface:#201D28;--surface-2:#282431;
  --ink:#F3EFF8;--ink-2:#D2CBDD;--muted:#A49CB0;
  --line:#2F2A3A;--line-strong:#463F55;
  --accent:#A99BFF;--accent-ink:#15131A;--accent-soft:#2B2550;--accent-2:#FF9A73;
  --good:#6FD39B;--warn:#F0C062;--bad:#F28B8B;
  --good-soft:#132A1E;--warn-soft:#2C2310;--bad-soft:#321818;
  --chart-1:#A99BFF;--chart-2:#FF9A73;--chart-3:#5FD3C2;--chart-4:#F0C94A;--chart-5:#A49CB0;
  --shadow:0 12px 32px -18px rgba(0,0,0,.6);
}
```

```css
/* signature: product */
mark,.hl{background:linear-gradient(var(--accent-soft),var(--accent-soft)) no-repeat 0 85%/100% 45%;color:inherit;padding:0 .1em}
html.js .is-in mark{animation:mark var(--dur-slow) var(--ease) both}
@keyframes mark{from{background-size:0 45%}}
.journey li::before{background:var(--accent);color:var(--accent-ink)}
.journey li.is-here::before{background:var(--accent-2)}
.kpi,.option,.card{border-radius:var(--radius)}
```

Google Fonts: `https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,400..800&family=Figtree:wght@400..700&family=DM+Mono:wght@400;500&display=swap`

---

## 5. Bold Launch (`launch`)

**Thesis**: a launch page that happens to be a document. Display type as
big as the screen allows, full-bleed colour blocks, one electric accent,
confident motion. Made to be shown on a big screen and forwarded.

- **Type**: display *Unbounded* (700-800, wide, tight leading 0.95,
  tracking -0.02em), body *Manrope* 400/600, mono *JetBrains Mono*. Hero
  type fills the width (up to 9.5rem on desktop), so the hero title must
  be short: **six words or fewer** ("Search, ten times faster."). The
  full claim goes in the standfirst.
- **Colour**: off-white and black, electric blue accent, acid lime
  `--accent-2` used only as a background block with black text (never as
  text colour).
- **Layout**: full-bleed sections alternating `--bg` and colour blocks.
  Each key message gets its own screen: one headline, one proof, one
  visual. Benefit cards in a 3-up grid. Before/after as a split screen.
- **Components**: benefit cards with large numbers, quote blocks only with
  real attributed quotes, before/after split, "say this / not this" panel,
  FAQ as folds.
- **Motion**: hero words rise with a mask (90ms stagger, 900ms expo-out),
  colour blocks wipe in, one scrubbed moment allowed (GSAP ScrollTrigger
  from cdnjs, pinned version) for the before → after. Reduced motion: all
  final.
- **Imagery**: real product screenshots large and crisp, in a device-free
  frame with a 1px border. No mockup PNG devices.
- **Signature**: the full-width headline and the lime block.
- **Don'ts**: no logo walls without real permission, no fake testimonials,
  no "revolutionary".

```css
/* tokens: launch */
:root{
  --font-display:"Unbounded",system-ui,sans-serif;
  --font-body:"Manrope",system-ui,sans-serif;
  --font-mono:"JetBrains Mono",ui-monospace,monospace;
  --display-weight:700;--display-tracking:-0.02em;--display-leading:.95;--display-transform:none;
  --bg:#F2F0EB;--bg-alt:#E8E5DD;--surface:#FFFFFF;--surface-2:#ECE9E2;
  --ink:#0D0D0D;--ink-2:#2E2E2E;--muted:#5A5853;
  --line:#D9D5CC;--line-strong:#0D0D0D;
  --accent:#2B44FF;--accent-ink:#FFFFFF;--accent-soft:#DDE2FF;--accent-2:#D7FF3A;--accent-2-ink:#0D0D0D;
  --good:#1E7B3C;--warn:#946000;--bad:#C0262D;
  --good-soft:#DFF3E5;--warn-soft:#F7EBCF;--bad-soft:#FADDDF;
  --chart-1:#2B44FF;--chart-2:#0D0D0D;--chart-3:#8FA800;--chart-4:#FF6B3D;--chart-5:#8A877F;
  --radius:14px;--radius-sm:8px;--shadow:none;
  --hero-bg:var(--bg);
  --ease:cubic-bezier(.16,1,.3,1);--dur:.6s;--dur-slow:.9s;--reveal-distance:28px;
}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){
  --bg:#0D0D0D;--bg-alt:#151515;--surface:#171717;--surface-2:#202020;
  --ink:#F4F2EC;--ink-2:#CFCBC2;--muted:#9A968D;
  --line:#262626;--line-strong:#F4F2EC;
  --accent:#8291FF;--accent-ink:#0D0D0D;--accent-soft:#1E2350;--accent-2:#D7FF3A;--accent-2-ink:#0D0D0D;
  --good:#5ED47F;--warn:#F0BC4E;--bad:#FF7A80;
  --good-soft:#102616;--warn-soft:#2B210A;--bad-soft:#2E1214;
  --chart-1:#8291FF;--chart-2:#F4F2EC;--chart-3:#D7FF3A;--chart-4:#FF8A5C;--chart-5:#9A968D;
}}
:root[data-theme="dark"]{
  --bg:#0D0D0D;--bg-alt:#151515;--surface:#171717;--surface-2:#202020;
  --ink:#F4F2EC;--ink-2:#CFCBC2;--muted:#9A968D;
  --line:#262626;--line-strong:#F4F2EC;
  --accent:#8291FF;--accent-ink:#0D0D0D;--accent-soft:#1E2350;--accent-2:#D7FF3A;--accent-2-ink:#0D0D0D;
  --good:#5ED47F;--warn:#F0BC4E;--bad:#FF7A80;
  --good-soft:#102616;--warn-soft:#2B210A;--bad-soft:#2E1214;
  --chart-1:#8291FF;--chart-2:#F4F2EC;--chart-3:#D7FF3A;--chart-4:#FF8A5C;--chart-5:#9A968D;
}
```

```css
/* signature: launch */
.hero .display{font-size:clamp(2.6rem,8.5vw,9.5rem);max-width:14ch}
.block-lime{background:var(--accent-2);color:var(--accent-2-ink)}
.block-lime .muted,.block-lime .lede{color:var(--accent-2-ink);opacity:.82}
.block-accent{background:var(--accent);color:var(--accent-ink)}
.kpi-value{font-family:var(--font-display);font-size:clamp(2.5rem,6vw,5rem)}
```

Google Fonts: `https://fonts.googleapis.com/css2?family=Unbounded:wght@500..800&family=Manrope:wght@400..700&family=JetBrains+Mono:wght@400;500&display=swap`

---

## 6. Data Journal (`data`)

**Thesis**: a newsroom graphics desk. The charts are the story: directly
labelled, annotated, with the one line that matters highlighted and
everything else grey. Prose is short and sits between charts.

- **Type**: headlines *Libre Franklin* (800, tight), body *Source Serif 4*
  (400, 18px, line height 1.6), labels and numbers *Libre Franklin* with
  tabular figures, mono *IBM Plex Mono* for data notes.
- **Colour**: white and ink, one blue for the series that matters, orange
  `--accent-2` for the comparison, every other series grey.
- **Layout**: narrow text column (620px) with charts breaking out wider
  (960-1200px). Hero: headline, dek, and the lead chart on the first
  screen. Optional scrollytelling: sticky chart with steps that change
  the highlight.
- **Components**: annotated line and bar charts (direct labels, no
  legends when avoidable, a target or plan line dashed), small multiples,
  scorecard table with on/off-track markers and sparklines, source line
  under every chart.
- **Motion**: lines draw once when in view (800ms), annotations fade in
  after. Nothing loops.
- **Imagery**: charts only. Follow `charts-and-diagrams.md`.
- **Signature**: the annotated lead chart with the highlighted series.
- **Don'ts**: no pie charts beyond two slices, no 3D, no dual axes, no
  chart without a source line.

```css
/* tokens: data */
:root{
  --font-display:"Libre Franklin",system-ui,sans-serif;
  --font-body:"Source Serif 4",Georgia,serif;
  --font-mono:"IBM Plex Mono",ui-monospace,monospace;
  --display-weight:800;--display-tracking:-0.02em;--display-leading:1.05;--display-transform:none;
  --bg:#FFFFFF;--bg-alt:#F6F6F4;--surface:#FFFFFF;--surface-2:#F3F3F0;
  --ink:#121212;--ink-2:#333333;--muted:#5F5F5F;
  --line:#E5E5E2;--line-strong:#121212;
  --accent:#0B5FA5;--accent-ink:#FFFFFF;--accent-soft:#E1EEF9;--accent-2:#C2410C;
  --good:#2B7A3D;--warn:#9A5B00;--bad:#B3261E;
  --good-soft:#E3F1E6;--warn-soft:#F8ECD6;--bad-soft:#F9E0DE;
  --chart-1:#0B5FA5;--chart-2:#C2410C;--chart-3:#A3A3A0;--chart-4:#C9C9C5;--chart-5:#6B6B68;
  --radius:4px;--radius-sm:2px;--shadow:none;
  --hero-bg:var(--bg);
  --ease:cubic-bezier(.33,1,.68,1);--dur:.4s;--dur-slow:.8s;--reveal-distance:8px;
}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){
  --bg:#111214;--bg-alt:#17181B;--surface:#18191C;--surface-2:#202125;
  --ink:#EDEDEB;--ink-2:#CACAC6;--muted:#9E9E9A;
  --line:#2A2B2F;--line-strong:#EDEDEB;
  --accent:#5AA9F0;--accent-ink:#0B1622;--accent-soft:#11263A;--accent-2:#FF8A4C;
  --good:#6CCB84;--warn:#E9B45C;--bad:#F2837C;
  --good-soft:#12261A;--warn-soft:#2A200E;--bad-soft:#2E1513;
  --chart-1:#5AA9F0;--chart-2:#FF8A4C;--chart-3:#6E6E6B;--chart-4:#4A4A48;--chart-5:#9E9E9A;
}}
:root[data-theme="dark"]{
  --bg:#111214;--bg-alt:#17181B;--surface:#18191C;--surface-2:#202125;
  --ink:#EDEDEB;--ink-2:#CACAC6;--muted:#9E9E9A;
  --line:#2A2B2F;--line-strong:#EDEDEB;
  --accent:#5AA9F0;--accent-ink:#0B1622;--accent-soft:#11263A;--accent-2:#FF8A4C;
  --good:#6CCB84;--warn:#E9B45C;--bad:#F2837C;
  --good-soft:#12261A;--warn-soft:#2A200E;--bad-soft:#2E1513;
  --chart-1:#5AA9F0;--chart-2:#FF8A4C;--chart-3:#6E6E6B;--chart-4:#4A4A48;--chart-5:#9E9E9A;
}
```

```css
/* signature: data */
.doc{--measure:62ch}
.figure.wide{margin-inline:calc(50% - min(48vw,600px))}
.figure .source{font-family:var(--font-display);font-size:.78rem;color:var(--muted)}
.chart .series{stroke:var(--chart-3)} .chart .series.key{stroke:var(--chart-1);stroke-width:3}
.chart .annot{font-family:var(--font-display);font-size:12px;fill:var(--ink-2)}
```

Google Fonts: `https://fonts.googleapis.com/css2?family=Libre+Franklin:wght@400..800&family=Source+Serif+4:opsz,wght@8..60,400..600&family=IBM+Plex+Mono:wght@400;500&display=swap`

---

## 7. Harbor (`harbor`)

**Thesis**: a captain's chart. A night-navy hero with faint contour lines
opens onto parchment pages ruled like chart paper. An old-style serif for
headlines, mono capitals for labels, gold for the one thing that matters,
and status shown as flags: *Shipped*, *Charted*, *Horizon*. Calm,
crafted, a little nautical.

- **Type**: display *Iowan Old Style* (system on Apple devices) with
  *Crimson Pro* from Google Fonts as the fallback elsewhere, 400-500,
  tracking -0.02em; body *DM Sans* 400/500; mono *JetBrains Mono* for
  eyebrows, flags, table keys and section numbers (uppercase, +0.1em).
  Body 17px, line height 1.65.
- **Colour**: parchment `--bg` with a 56px chart-paper grid, navy ink, a
  dark-gold accent for text and the brighter `--gold` for fills and the
  hero; coral `--accent-2` for moving dots. Dark mode is the night sea:
  navy surfaces, gold accent. The hero is always night navy, in both
  themes (`--night-*` tokens).
- **Layout**: centred hero with eyebrow, serif title, standfirst and KPI
  row; content in bordered parchment cards (14px radius) on the grid.
  Status legend (flags) above any roadmap or feature list.
- **Components**: `.flag.shipped|charted|horizon` on cards and roadmap
  rows; `dl.spec` tables with mono uppercase keys; `route` diagrams for
  plans and playbooks; `arcs` diagrams with dotted message arcs inside
  labelled panels for systems.
- **Motion**: unhurried. Words rise in the hero, travellers glide along
  dotted routes and arcs, cards fade up. Reduced motion: static routes.
- **Imagery**: dotted routes, arcs and contour lines are the decoration;
  they are diagrams, so they carry real information. No drawn boats,
  mascots or illustrations.
- **Signature**: the night hero with contour lines + the dotted route
  with numbered gold waypoints.
- **Don'ts**: no nautical puns in every heading (one, at most), no
  clip-art, no gold body text, no more than three flag states.

```css
/* tokens: harbor */
:root{
  --font-display:"Iowan Old Style","Palatino Linotype",Palatino,"Crimson Pro",Georgia,serif;
  --font-body:"DM Sans",system-ui,sans-serif;
  --font-mono:"JetBrains Mono",ui-monospace,monospace;
  --display-weight:400;--display-tracking:-0.02em;--display-leading:1.08;--display-transform:none;
  --bg:#F4EFE4;--bg-alt:#EBE4D4;--surface:#FAF7F0;--surface-2:#EFE8DA;
  --ink:#12202F;--ink-2:#2E3D4D;--muted:#5A6571;
  --line:#DDD4C2;--line-strong:#B5AA94;
  --accent:#7D5E16;--accent-ink:#FFFFFF;--accent-soft:#F0E4C4;--accent-2:#E0735C;
  --good:#256548;--warn:#80570A;--bad:#A63A28;
  --good-soft:#DCEDE3;--warn-soft:#F3E6C8;--bad-soft:#F6DED7;
  --chart-1:#B8892E;--chart-2:#12304D;--chart-3:#A3ACB4;--chart-4:#2F7D5B;--chart-5:#E0735C;
  --radius:14px;--radius-sm:8px;--shadow:0 1px 0 rgba(18,32,47,.04),0 12px 30px -20px rgba(18,32,47,.25);
  --night:#061220;--night-2:#0E2238;--night-glow:#163A5F;--night-ink:#DFE9EE;--night-muted:#9FB0BE;--night-line:#1F3550;--night-good:#4FB98A;--gold:#D4AE57;
  --hero-bg:radial-gradient(70% 60% at 50% 0%,var(--night-glow),transparent 70%),repeating-radial-gradient(ellipse 130% 70% at 50% 135%,transparent 0 46px,var(--night-line) 46px 47px),var(--night);
  --ease:cubic-bezier(.22,1,.36,1);--dur:.5s;--dur-slow:.85s;--reveal-distance:14px;
}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){
  --bg:#061220;--bg-alt:#0A1828;--surface:#0D1D30;--surface-2:#12263D;
  --ink:#DFE9EE;--ink-2:#B7C5CF;--muted:#8B9BAA;
  --line:#182B42;--line-strong:#2E4762;
  --accent:#D9B45E;--accent-ink:#061220;--accent-soft:#2A2818;--accent-2:#E8836F;
  --good:#4FB98A;--warn:#E3B24F;--bad:#EF8E7A;
  --good-soft:#0F2A22;--warn-soft:#2A2210;--bad-soft:#2E1714;
  --chart-1:#D9B45E;--chart-2:#7FB2E0;--chart-3:#4F6378;--chart-4:#4FB98A;--chart-5:#E8836F;
  --shadow:0 14px 34px -20px rgba(0,0,0,.7);
}}
:root[data-theme="dark"]{
  --bg:#061220;--bg-alt:#0A1828;--surface:#0D1D30;--surface-2:#12263D;
  --ink:#DFE9EE;--ink-2:#B7C5CF;--muted:#8B9BAA;
  --line:#182B42;--line-strong:#2E4762;
  --accent:#D9B45E;--accent-ink:#061220;--accent-soft:#2A2818;--accent-2:#E8836F;
  --good:#4FB98A;--warn:#E3B24F;--bad:#EF8E7A;
  --good-soft:#0F2A22;--warn-soft:#2A2210;--bad-soft:#2E1714;
  --chart-1:#D9B45E;--chart-2:#7FB2E0;--chart-3:#4F6378;--chart-4:#4FB98A;--chart-5:#E8836F;
  --shadow:0 14px 34px -20px rgba(0,0,0,.7);
}
```

```css
/* signature: harbor */
body{background:linear-gradient(color-mix(in srgb,var(--line) 50%,transparent) 1px,transparent 1px) 0 0/56px 56px,linear-gradient(90deg,color-mix(in srgb,var(--line) 50%,transparent) 1px,transparent 1px) 0 0/56px 56px,var(--bg)}
.hero{color:var(--night-ink);border-bottom:1px solid var(--night-line);text-align:center}
.hero .eyebrow,.hero .meta{justify-content:center;color:var(--night-muted)}
.hero .eyebrow b,.hero .display em{color:var(--gold)}
.hero .display{color:var(--night-ink);font-size:clamp(2.6rem,5.8vw,5.4rem);max-width:20ch;margin-inline:auto}
.hero .standfirst{color:var(--night-muted);margin-inline:auto}
.hero .kpi{background:color-mix(in srgb,var(--night-ink) 4%,transparent);border-color:var(--night-line);text-align:left;box-shadow:none}
.hero .kpi-value{color:var(--night-ink)} .hero .kpi-label,.hero .kpi-note{color:var(--night-muted)}
.hero .kpi-delta.up{color:var(--night-good)}
.topbar{background:color-mix(in srgb,var(--night) 88%,transparent);border-bottom-color:var(--night-line);color:var(--night-ink)}
.topbar .tag{color:var(--night-muted)} .topbar .theme-toggle{background:transparent;border-color:var(--night-line);color:var(--night-ink)}
.sec-num,.eyebrow{font-family:var(--font-mono);letter-spacing:.12em;text-transform:uppercase}
.sec{border-top:0}
.figure,.option,.compare>div,.ask,details.fold{background:var(--surface);border-radius:var(--radius)}
table.data thead th{font-family:var(--font-mono);font-weight:500}
```

Google Fonts: `https://fonts.googleapis.com/css2?family=Crimson+Pro:ital,wght@0,400..600;1,400..600&family=DM+Sans:opsz,wght@9..40,400..700&family=JetBrains+Mono:wght@400;500;600&display=swap`

---

## Defining a custom style

Use this for `--style-guide` mode, for "match our brand", or when none of
the seven fits. When the `frontend-design` skill is installed, read it
first for choosing a distinctive direction; then come back here to turn
that direction into the token contract.

1. **Collect the brand truth.** Ask for, or find in the repo: logo files,
   brand colours, fonts, an existing site or deck. If the user gives a
   website, fetch it and note its colours and type, but take only
   high-level traits (hierarchy, pacing, contrast, palette): never copy
   its layout, assets or copy.
2. **Start from the closest library guide** and change only what the
   brand demands. A brand is usually: one or two colours, one typeface, a
   corner radius, and a tone. Everything else (scale, rhythm, components)
   stays from the base guide, which is why it still looks designed.
3. **Derive the palette.** Brand primary becomes `--accent` only if it
   passes 4.5:1 on `--bg`; otherwise darken it for text and keep the pure
   brand colour for fills (`--accent-2`). Build neutrals by tinting greys
   slightly toward the brand hue. Make a dark set: lighten the accent until
   it passes on the dark `--bg`.
4. **Fonts.** Use the brand font if it is on Google Fonts. If it isn't,
   pick the nearest Google Font and say so in `STYLE.md`. Never link font
   files from a brand's own servers.
5. **Write the guide** in the same shape as the six above: thesis, type,
   colour, layout, components, motion, imagery, signature, don'ts, the
   full token block for light and dark, a signature CSS block, and the
   Google Fonts URL.
6. **Prove it** with the style tile (Phase 3, step 3) in both themes.
7. **Save it** to `.docs/styles/<name>.md` so later documents offer it
   first. Give it an `id`, and a "Best for" line.
