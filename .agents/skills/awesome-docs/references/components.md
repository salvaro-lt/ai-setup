# Components

Every block below is already styled by `assets/template.html` and takes
its look from the style guide's tokens. Use only the ones the outline in
`STORY.md` calls for. Each entry says when to use it and for which
readers.

Conventions:

- A section is `<section class="sec" id="…" data-reveal>`. Every TOC entry
  points at a section id.
- `data-reveal` makes a block fade and rise once when it enters the view
  (only with JS; it is visible without). Add `style="--d:120"` to delay
  it by 120ms inside a group.
- Colours always come from tokens. Never write a hex value in markup.

## Page frame

```html
<a class="skip" href="#content">Skip to content</a>
<div class="progress" aria-hidden="true"></div>
<header class="topbar">…tag, .doc-title, .theme-toggle…</header>
<main id="content">
  <section class="hero" id="top">…</section>
  <div class="wrap layout">
    <nav class="toc" aria-label="Contents"><p>Contents</p><ol><li><a href="#why">Why now</a></li></ol></nav>
    <article class="doc">…sections…</article>
  </div>
</main>
<footer class="foot">…sources…</footer>
```

Drop the `.toc` (and the `.layout` grid becomes one column) for documents
shorter than three screens.

## Hero

The thesis on one screen. Everyone.

```html
<section class="hero" id="top">
  <div class="wrap">
    <p class="eyebrow"><b>Decision needed</b><span>For the leadership team</span><span>December 2026</span></p>
    <h1 class="display" data-split>Claim with the <em>one phrase that matters</em> highlighted.</h1>
    <p class="standfirst">At most 45 words: the situation, the recommendation, the ask.</p>
    <div class="kpis" data-reveal>…3 .kpi…</div>
    <p class="meta"><span>Prepared by …</span><span>Date</span><span>4 min read</span></p>
  </div>
</section>
```

- `data-split` reveals the headline word by word (accessible; skipped under
  reduced motion). Use it on the hero `h1` only.
- `<em>` inside `.display` takes the accent. One per headline.
- Technical docs: replace the KPI row with the hero diagram
  (`<figure class="figure diagram">`) beside or under the title.

## Section header

```html
<header class="sec-head">
  <span class="sec-num">01</span>
  <h2>Headline that is a claim</h2>
  <p class="lede">One sentence that says the point of the section.</p>
</header>
```

## KPI row

Leadership, board, product, finance. Three is ideal, four at most.

```html
<div class="kpis" data-reveal>
  <div class="kpi">
    <p class="kpi-label">Monthly churn</p>
    <span class="kpi-value" data-count>3.1%</span>
    <span class="kpi-delta down">▲ from 1.6% in Q2</span>
    <span class="kpi-note">Target 1.5%</span>
  </div>
</div>
```

- The real value is in the HTML; `data-count` animates up to it once.
- `.kpi-delta.up` is green, `.down` is red, `.flat` is grey. Choose by
  whether the change is **good**, not by its direction: falling cost is
  `.up` (good) with a ▼ arrow.
- Every KPI has a reference point (delta or note).

## Callout

```html
<div class="callout" data-kind="risk"><span class="callout-label">Main risk</span>Text.</div>
```

Kinds: (none) accent, `note`, `good`, `warn`, `risk`. Use the label to say
what kind of thing it is: `Gotcha`, `Decision`, `Assumption`, `Why this
matters`. At most one per section.

## The ask (decision box)

Any document that needs a decision. Leadership puts it at the top
(hero) and the end.

```html
<div class="ask">
  <span class="callout-label">Decision needed</span>
  <h3>Approve X and name an owner.</h3>
  <dl>
    <div><dt>Decision by</dt><dd>15 January</dd></div>
    <div><dt>Budget</dt><dd>$12k one-off</dd></div>
    <div><dt>If we wait</dt><dd>$33k a month</dd></div>
  </dl>
</div>
```

## Option cards

Leadership, product, architects. Two to four options, same rows in each.

```html
<div class="options">
  <div class="option is-recommended"><span class="badge">Recommended</span>
    <h3>Option name</h3><p class="muted">One line.</p>
    <ul><li><span>Cost</span><span>$8k/mo</span></li><li><span>Time</span><span>6 weeks</span></li></ul>
  </div>
</div>
```

## Data table

Everyone; the main device for risk, finance, engineering.

```html
<div class="table-wrap">
  <table class="data">
    <caption>Risks and controls</caption>
    <thead><tr><th scope="col">Risk</th><th scope="col">Likelihood</th><th scope="col" class="n">Impact ($k)</th><th scope="col">Control</th></tr></thead>
    <tbody><tr><td>Data loss in migration</td><td><span class="chip warn">Medium</span></td><td class="n">240</td><td>Dry run on a copy</td></tr></tbody>
  </table>
</div>
```

- `.n` right-aligns numeric columns with tabular figures.
- Status with `.chip.good|.warn|.bad`: always a word, never only colour.
- Tables scroll inside `.table-wrap` on phones.

## Timeline / milestones

Leadership, product. Three to six milestones.

```html
<ol class="timeline">
  <li class="done"><span class="when">Week 1</span><span class="what">Index built</span><p>Detail.</p></li>
  <li class="now">…</li>
  <li>…</li>
</ol>
```

## Journey (numbered steps across)

Product, customers, onboarding. The connecting line draws on view.

```html
<ol class="journey">
  <li><h3>Invite your team</h3><p>One line.</p></li>
  <li class="is-here"><h3>…</h3><p>…</p></li>
</ol>
```

## Before / after

Product, sales, customers, exec.

```html
<div class="compare">
  <div class="before"><h3>Today</h3><span class="big">2.4 s</span><p>…</p></div>
  <div class="after"><h3>After</h3><span class="big">240 ms</span><p>…</p></div>
</div>
```

> **Prefer `scripts/viz.py`** for every diagram and chart (see `visuals.md`).
> The hand-written patterns below are for one-offs it can't express.

## Diagram (inline SVG)

Engineering, architects, security, ops, onboarding.

```html
<figure class="figure diagram" data-reveal>
  <svg viewBox="0 0 640 200" role="img" aria-labelledby="d1t d1d">
    <title id="d1t">Short title</title>
    <desc id="d1d">One or two sentences describing the flow for screen readers.</desc>
    <defs>…markers #arr and #arr-on (class "on")…</defs>
    <path class="edge" d="M150 70 H250" marker-end="url(#arr)"/>
    <path class="edge active" d="M390 70 H490" marker-end="url(#arr-on)"/>
    <text class="edge-label" x="200" y="60" text-anchor="middle">writes</text>
    <g class="node"><rect x="20" y="40" width="130" height="60" rx="8"/><text x="85" y="68" text-anchor="middle">Web app</text><text class="sub" x="85" y="86" text-anchor="middle">api/search</text></g>
    <g class="node key">…the new or important component…</g>
  </svg>
  <figcaption><b>The takeaway in one sentence.</b> Supporting detail.</figcaption>
</figure>
```

- Draw edges before nodes so arrows tuck under boxes.
- `.edge.active` shows flowing dashes (stops under reduced motion);
  `.node.key` highlights the component the section is about.
- Real names only: modules, services, tables, queues from the source.
- Lay it out on a grid (multiples of 10 or 20) and keep labels at 11-14px
  in the viewBox; the figure scrolls on phones (min-width 560px).
- Security docs: draw trust boundaries as a dashed `rect` with
  `class="edge"` and a label.
- Prefer `scripts/viz.py` for sequence and container diagrams; for
  anything else follow `charts-and-diagrams.md`.

## Chart (inline SVG)

Board, finance, data, exec. Follow `charts-and-diagrams.md`.

```html
<figure class="figure" data-reveal>
  <svg class="chart" viewBox="0 0 640 260" role="img" aria-labelledby="c1t c1d">
    <title id="c1t">…</title><desc id="c1d">…the trend in words…</desc>
    <g class="grid">…lines…</g>
    <line class="target" …/><text class="label" …>Target 1 s</text>
    <rect class="bar" style="--i:0" …/> <rect class="bar key" style="--i:4" …/>
    <g class="value">…direct labels…</g>
    <g class="axis">…</g>
  </svg>
  <figcaption><b>The takeaway.</b> Context.<span class="source">Source: …</span></figcaption>
</figure>
```

- Highlight one series or bar (`.key`, accent); keep the rest muted.
- Label values directly; avoid legends when you can.
- Bars grow on view (`--i` staggers them); static under reduced motion.
- For lines: `<path class="series key" …>`; add the style's line-draw if
  wanted with `stroke-dasharray`/`stroke-dashoffset`.
- Compute coordinates from the real data. Write a tiny script if there
  are many points; never eyeball.

## Code block

Engineering, ops.

```html
<div class="code">
  <div class="code-head"><span>path/to/file.ts</span><button class="copy" type="button">Copy</button></div>
<pre><code>…escaped code…</code></pre>
</div>
```

Escape `<`, `>` and `&`. Optional light highlighting with
`.tok-k` (keyword), `.tok-s` (string), `.tok-c` (comment). Real code from
the source only.

## Numbered procedure

Ops, onboarding, customers.

```html
<ol class="steps">
  <li><h4>Flip the read flag</h4><p>Set <code>search.read_from</code> to <code>postgres</code>.</p></li>
</ol>
```

## Audience switcher

Mixed audiences. Same page, different depth. All panels are visible
without JS and in print.

```html
<div class="switcher" data-tabs>
  <div role="tablist" aria-label="Choose a view">
    <button role="tab" aria-selected="true" aria-controls="v-exec" id="t-exec">Executive</button>
    <button role="tab" aria-selected="false" aria-controls="v-eng" id="t-eng" tabindex="-1">Engineering</button>
  </div>
</div>
<div role="tabpanel" id="v-exec" aria-labelledby="t-exec">…</div>
<div role="tabpanel" id="v-eng" aria-labelledby="t-eng">…</div>
```

Don't put the `hidden` attribute in the markup; the script hides the
inactive panels.

## Fold

Secondary detail for a secondary reader.

```html
<details class="fold"><summary>For engineers: rollback procedure</summary><div class="fold-body">…</div></details>
```

Folds open automatically when printing.

## Open questions

Every gap you could not fill from the source.

```html
<ul class="questions"><li><span>Which team owns the index?</span><span>CTO</span></li></ul>
```

## Quote

Only real, attributed quotes from the source (user research, a customer
email the user provided).

```html
<blockquote class="quote"><p>“Real words.”</p><footer>Name, role (source)</footer></blockquote>
```

## Glossary

Onboarding, engineering, anyone outside the team.

```html
<dl class="glossary"><dt>RLS</dt><dd>Row-level security: Postgres rules that limit which rows a user can read.</dd></dl>
```

## Layout helpers

`.grid-2`, `.grid-3` (responsive columns), `.stack` (vertical rhythm),
`.prose` (measure-limited text), `.muted`, `.num` (tabular figures),
`.sr-only`.

## Style-specific hooks

Some guides add classes in their signature block: `mark`/`.hl` (product
marker highlight), `.block-lime` and `.block-accent` (launch colour
blocks), `.figure.wide` and `.chart .series` (data). Use them only with
their guide.
