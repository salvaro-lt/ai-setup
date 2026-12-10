# The craft bar

What separates a document people forward from one they skim. Adapted from
award-level site craft (MengTo's `build-awwwards-quality-sites`) for pages
people **read**: the visual idea, type, motion and media all tell the same
story, and every effect earns its place by helping the reader understand
faster. "Award quality" is the bar you hold yourself to, never a claim you
make.

## 1. One art-directed idea

- Write the visual thesis in `STYLE.md` before any code: one sentence
  that links the look to the reader ("an instrument panel for engineers
  who will operate this at 3am").
- If the user gave references, study them for high-level traits only:
  hierarchy, pacing, contrast, image treatment, motion principles. Never
  copy their layout, assets, identity or copy.
- One system per page. Every section uses the same type scale, spacing
  rhythm, radius and accent rule. Variety comes from the visual devices,
  not from new styles.
- Write the direction down: visual thesis, hero focal element, type
  hierarchy, colour system, section sequence, motion narrative, signature
  moment, asset plan. That is `STYLE.md`.

## 2. The first screen

The first viewport is the strongest authored moment and it carries the
thesis on its own.

- Eyebrow (document type, audience, date), the title as a claim, a
  standfirst of at most 45 words, and the proof (KPI row, the ask, or the
  hero diagram).
- It is complete without JavaScript, fonts, animation or images. Motion
  enhances a finished frame; it never assembles an unfinished one.
- Nothing else competes: no navigation clutter, no logos row, no second
  section peeking in with its own headline.
- The signature moment of the style lives here (the oversized serif
  answer, the live diagram, the full-width headline).

## 3. Typography

- Two families plus a mono, never more. Pairings come from the style
  guide.
- A fluid scale with real contrast: display 3-7x body size on desktop.
  Timid scales (headings 1.2x body) are the top tell of a template.
- Measure 60-75 characters for prose. Long lines are the second tell.
- Tight leading for display (0.95-1.1), relaxed for body (1.55-1.7).
- Tabular lining figures for every number that will be compared
  (`font-variant-numeric: tabular-nums`).
- `text-wrap: balance` on headings, `text-wrap: pretty` on paragraphs.
- Hanging punctuation where supported; real quotes (“ ” ‘ ’), en and em
  dashes, the multiplication sign ×, the minus sign −.

## 4. Layout and rhythm

- A grid you could draw. Equal left and right content edges.
- Vertical rhythm from one spacing scale (4 or 8 based). Section padding
  is generous: 96-160px on desktop, 56-80px on phone.
- One idea per section, and the section's visual device next to (or
  directly under) its headline, never three paragraphs down.
- Wide elements (diagrams, tables, charts) may break out of the text
  column; on phones they scroll inside their own frame, never the page.
- Sticky table of contents on desktop for anything longer than three
  screens; a reading-progress bar at the top.

## 5. Honest assets

- Diagrams and charts are inline SVG built from real data and real names.
  They are information, so drawing them is allowed and expected.
- No decorative illustrations drawn in SVG, CSS or canvas (blobs,
  abstract shapes, cartoon people). If the page needs imagery, use real
  product screenshots or photos from the source, or licensed images with
  provenance noted in the page footer.
- No fake people, quotes, customer logos, partner logos, metrics or
  testimonials. Omit a logo row if there is no real, permitted proof.
- Icons: a small consistent set (inline SVG, 1.5px stroke, from one
  family such as Lucide or Phosphor, pasted inline) used only where they
  speed up scanning. No emoji as icons.
- Every image has alt text that says what it shows; decorative ones get
  `alt=""`.
- A sources line in the footer listing what the document was built from.

## 6. Motion

Motion in a document has three jobs: direct attention to the next thing,
show a relationship (this flows into that), and make the page feel cared
for. Anything else is noise.

- **Vanilla first.** IntersectionObserver reveals, CSS transitions,
  SVG stroke animation. The template does all of this with no library.
- **GSAP is optional**, for one signature moment that CSS can't do (a
  scrubbed before → after, a pinned scrollytelling chart). Load it from
  cdnjs at a pinned version, use ScrollTrigger, and destroy it on cleanup.
- **No smooth-scroll hijacking.** Unlike a marketing site, a document is
  read, searched (Ctrl-F), linked to by anchor and printed. Native scroll
  only; no Lenis or Locomotive.
- Reveals: content rises 8-28px (the style's `--reveal-distance`) and
  fades in once, sections staggered 40-90ms internally. Never re-animate
  on scroll back.
- Headline word reveal only on the hero, with the full heading as the
  accessible name and split words `aria-hidden`; never split links or
  inline markup.
- Numbers count up once, and the real final value is in the HTML so it is
  right without JS.
- Hover and focus states on everything interactive: links underline-draw,
  cards lift 2px, buttons press. Visible focus ring in `--accent`.
- `prefers-reduced-motion: reduce`: show final states immediately (not a
  shorter animation), stop looping diagram flows.
- Animate only `transform` and `opacity` (and SVG `stroke-dashoffset`).

## 7. Colour

- Colour from tokens only. No hex values inside components.
- One accent with one job per screen. Status colours only for status, and
  always with a word or a shape, never colour alone.
- Charts: one highlighted series in the accent, the rest muted, direct
  labels. See `charts-and-diagrams.md`.
- Light and dark both designed, not inverted. Test both.

## 8. Reading and access

- Semantic HTML: one `h1`, ordered headings, `<main>`, `<nav>`,
  `<article>`, `<section>` with ids for every TOC entry, `<table>` with
  `<th scope>`, `<figure>` with a caption that states the takeaway.
- Keyboard: everything reachable, visible focus, skip link to content.
- Print: a print stylesheet that drops the chrome (topbar, TOC, toggles),
  forces light colours, opens folds, avoids breaking inside figures and
  tables, and prints link URLs for external links.
- Performance: one HTML file, fonts with `display=swap` and `preconnect`,
  images lazy below the fold with fixed aspect ratios, no layout shift.

## 9. Anti-slop list

Reject on sight:

- Generic gradient blobs, glassmorphism everywhere, ornamental bento
  grids, decorative 3D, neon glows with no meaning.
- Card grids of identical icon + title + two lines ("feature soup").
- Headings that are labels ("Overview", "Background") on a document for
  leadership or product.
- Centred body text, all-caps paragraphs, more than one accent colour
  fighting.
- Filler words: seamless, robust, leverage, cutting-edge, revolutionary,
  game-changing, world-class, best-in-class, unlock, empower, synergy,
  delve, elevate, holistic.
- Diagrams labelled "Service A → Service B", charts without units or
  sources, numbers without a reference point.
- Motion with no narrative job, scroll hijacking, auto-playing carousels,
  timed tabs.
- Calling anything "award-winning".

## 10. Finish checklist

- [ ] The first screen passes the reader's *The test* alone.
- [ ] Every section's visual device is next to its headline.
- [ ] Type scale has real contrast; prose measure 60-75ch.
- [ ] Light, dark and print all designed and checked.
- [ ] 390px: no horizontal page scroll; wide things scroll in their frame.
- [ ] No JS: everything visible. Reduced motion: final states.
- [ ] Keyboard and focus work; one `h1`; headings in order.
- [ ] Every fact traces to the source; no invented assets.
- [ ] `check_doc.py` passes.
