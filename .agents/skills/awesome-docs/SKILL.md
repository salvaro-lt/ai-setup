---
name: awesome-docs
description: >-
  Turn source material (code, specs, notes, data, a repo, a meeting) into a
  stunning single-file HTML document written for one specific audience: CEO,
  board, product owner, engineers, architects, security, ops, sales, customers,
  new hires, finance or design. Asks who the reader is, extracts the key
  messages that reader needs, locks a style guide before building, then crafts
  an award-quality page and verifies it in a browser. Use when the user says
  "awesome docs", "make documentation for <role>", "explain this to the CEO",
  "write this up for product", "design doc", "exec summary", "one-pager",
  "make a beautiful document", or asks for docs aimed at a particular audience.
  Also use to define a reusable house style guide for documents.
---

# Awesome Docs

Make the document a specific reader would thank you for: it says what they
need in the words they use, in the order they decide, and it looks like
someone cared. Beauty serves the message. A page that is gorgeous but makes
the CEO hunt for the ask has failed.

The work runs in six phases. Each phase writes one file to
`.docs/<slug>/`, and the next phase reads that file, not your memory of the
conversation. Phase 1 settles every decision with the user; after that you
work alone and post a one-line note at each phase boundary.

## Focus: one key idea at a time

The most common failure is not ugliness but too much. A reader holds one
idea at a time; a page that says everything the source knows says nothing.
These limits apply to every mode and every audience:

- **One document, one idea.** One thesis and one action. If the source
  supports several documents (a whole repo, a handbook, a quarter), offer
  them as a series in Phase 1, build the one the user picks, and list the
  rest as follow-ups. Never merge them into one page.
- **One section, one idea.** The headline states the idea; the body
  proves it with **one** visual device and a short paragraph. If you need
  "and" to describe a section in one sentence, split it or cut half.
- **One screen, one thing to look at.** No section stacks a diagram, a
  table and two callouts. Pick the one that proves the point.
- **Few sections.** At most three key messages and at most six sections
  after the hero (messages, the ask, and one for questions or next steps).
- **Cut, don't fold.** Hiding detail in folds still makes a long page. At
  most two folds, only for material the reader will look up later. The
  rest goes to the cut list or a link to the source.
- **Detail lives in the source.** Link to the file, ADR or ticket instead
  of retelling it.

`check_doc.py` enforces the counts; the reader test in Phase 5 checks the
feeling ("how many ideas did you have to hold?").

`<skill>` below means this skill's folder.

| File | What it holds |
| --- | --- |
| `references/audiences.md` | 12 reader profiles: what they decide, time budget, spine, visual devices, kill list, test |
| `references/style-guides.md` | The style guide library and how to define a custom or brand style |
| `references/craft.md` | The quality bar: art direction, typography, layout, motion, honesty, anti-slop |
| `references/components.md` | Markup for every building block the template styles |
| `references/writing.md` | Message extraction, headline craft, plain language |
| `assets/template.html` | The base page: tokens, components, motion, dark mode, print |
| `scripts/check_doc.py` | Static checker run in Phase 5 |
| `scripts/viz.py` | Flowcharts, swimlanes, architecture, sequence, routes, roadmaps and 10 chart types from a JSON spec, as themed inline SVG |
| `references/visuals.md` | Which visual for which message, and every `viz.py` spec key |
| `references/charts-and-diagrams.md` | Rules for correct, readable charts and diagrams, and hand-drawn SVG mechanics |
| `assets/visuals.html` | Gallery of every visual in every style guide (open it to choose); rebuilt by `scripts/gallery.py` |
| `scripts/shoot.mjs` | Browser renders for Phase 5: desktop/phone, light/dark, no-JS, reduced motion, print PDF |

## Companion skills

awesome-docs works on its own. When these skills are installed (they ship
in the same bundle), use them at the step named below. They add craft;
they never override this skill: the reader profile, the focus limits, the
style guide's tokens and the checker win every conflict.

| Phase | Skill | Use it for |
| --- | --- | --- |
| 3 Style | `frontend-design` | Choosing a direction that belongs to this subject and this reader, so a preset style becomes this document's style rather than a template. Then express it as the token contract. |
| 4 Build | `emil-design-eng` | The interactive details: theme toggle, tabs, folds, copy buttons, TOC links. Press, hover and focus states, timing, easing. |
| 4 Build | `animate` | Deciding whether each motion should exist at all, then its property, curve and duration. Documents get little motion. |
| 4 Build | `choreograph` | The hero entrance and staggered reveals, so the first screen moves as one piece. |
| 4 Build | `apple-design` | Typography and restraint details when the style calls for calm, physical polish. |
| 5 Verify | `review-animations` | A strict review of the page's CSS and JS motion. Fix what it flags. |
| 5 Verify | `remove-animations` | When the page feels busy: subtract motion that carries no meaning. |
| 5 Verify | `fix-layout-shift` | Font swaps, count-up numbers and late figures that move the page while it loads. |
| 5 Verify | `mobile-native` | The phone pass: safe areas, tap targets, `100vh`, sticky hover. |
| 5 Verify | `break-ui` | Worst-case content in tables and diagrams: long names, long words in other languages, empty values. |
| 5 Verify | `design-taste-frontend` | Its anti-template ("AI-made look") rules and two of its scripts, `scripts/copy-lint.mjs` and `assets/layout/check.mjs`, as an extra pass. Its website rules (photographs, hero scenes, no section numbers, no mono labels) do not apply to documents; treat those findings as notes, not failures. |
| After | `learn-taste` | Turning the user's corrections ("too much content", "I don't like this theme") into written rules, so the next document starts from them. |

Skip any that are not installed; `craft.md` covers the essentials of each.

## Modes

| Request | Mode |
| --- | --- |
| `awesome docs [source]` (default) | **Full document**: all six phases |
| `awesome docs --style-guide [brand]` | **Define a house style**: Phase 1 (style questions only) and Phase 3, then save the guide to `.docs/styles/<name>.md` for reuse. Stop there. |
| `awesome docs --variants [source]` | Same as default, but Phase 4 builds the hero screen in 2-3 style guides behind a switcher; the user picks, then you finish the chosen one. |
| `awesome docs --audit <file.html>` | Run Phase 5 on an existing document and report; edit only if asked. |

## Setup

1. **Name the work.** `<slug>` is a short kebab-case name for the
   document, plus the audience: `pricing-migration-exec`,
   `auth-redesign-engineering`.
2. **Create `.docs/<slug>/`** in the current project (or the working
   directory if there is no project). The final HTML lands there too, unless
   the user names another place.
3. **Resuming:** if `.docs/<slug>/` exists, read every file in it and
   continue from the first phase whose file is missing or incomplete.
4. **House styles:** if `.docs/styles/` exists, those saved guides join the
   library and are offered first in Phase 1.

## Phase 1: Intake (with the user)

Goal: no open question remains that would change who it is for, what it
must say, or how it must look.

1. **Gather facts yourself first.** Read the source material the user
   pointed at: files, the repo, an issue, a PR, data, links. Note what the
   material can prove (numbers, decisions, dates) and what it can't. Never
   ask the user for something you can look up.
2. **Ask who the reader is.** Use `AskUserQuestion` when available (or
   numbered options in chat). Ask in two rounds so the second can depend
   on the first.

   **Round 1** (one call, up to three questions):
   - **Primary reader**, grouped so it fits four options; "Other" covers
     custom roles:
     - *Leadership*: CEO / founder / exec, board, finance
     - *Product*: product owner / PM, design, onboarding
     - *Technical*: engineers, architects / CTO, security, ops / SRE
     - *External*: sales / CS / partners, customers / end users
   - **What they must do after reading**: decide / approve, understand /
     align, build / operate, adopt / sell / buy in.
   - **Delivery**: local HTML file (default), published shareable page
     (an Artifact, when that tool exists), or both.

   **Round 2** (one call):
   - Narrow the role inside the group if it is ambiguous (for example
     "CEO or the whole board?"). Ask whether there are **secondary
     readers** (see "Mixed audiences" in `audiences.md`).
   - **Style guide**: offer 4 options from `style-guides.md`. Put the one
     the audience profile recommends first, labelled "(Recommended)". If a
     house style exists in `.docs/styles/`, offer it first instead. Use the
     option `preview` field to show each style's mood, fonts and palette in
     a few lines. "Other" lets them name a brand to match.
   - **Focus**, when the source is broad (a repo, a handbook, many
     notes): offer the 3-4 candidate documents it could become, each as
     one idea in one line, recommended first. The page covers only the
     one picked (see "Focus" above).
   - Any content gap that would change the message: the real ask, a
     number you could not find, a deadline, a confidential item to leave
     out.
3. **Load the profile.** Read the chosen reader's full profile in
   `audiences.md`. For a custom role, write its twelve fields yourself and
   ask only what you can't infer.
4. **Write `BRIEF.md`:**
   - **Source**: what you read, with paths or links, and the user's
     original request.
   - **Reader**: primary role and secondary readers, with the profile's
     *They decide*, *Time budget*, *Kill list* and *The test* copied in.
   - **Desired action**: one sentence. "After reading, the CEO approves
     $120k for Q1 and names an owner."
   - **Style guide**: the name chosen (or the brand to match).
   - **Delivery**: file path, Artifact, or both.
   - **Facts you can use** and **facts you must not invent** (gaps).
   - **Decisions**: every question asked and the answer.
   - **Out of scope** and **Assumptions** (short).
5. **Confirm.** Show the reader, the desired action and the style in three
   lines, and ask the user to confirm. Tell them you will post short
   progress notes and only interrupt for a blocker.

**Done when** the user has confirmed `BRIEF.md`.

## Phase 2: Story (alone)

Goal: know exactly what the document says before deciding how it looks.
Follow `references/writing.md`.

1. **Thesis.** One sentence the reader should repeat after reading. For
   leadership it is the answer or the ask; for engineers it is the design
   in one line.
2. **Up to three key messages** (never more) that support the thesis, each a
   full-sentence claim, each with its **evidence** from the source (a
   number, a quote, a test, a diagram). A message without evidence is cut
   or marked as an assumption.
3. **Cut list.** Everything true but useless to this reader. Write it down:
   it is the proof you chose.
4. **Outline**, following the profile's *Spine*. For each section:
   - the headline (a claim, not a label, for leadership and product; a
     clear noun phrase is fine for reference docs),
   - the job it does for the reader,
   - its **visual device** (KPI row, chart, diagram, table, timeline,
     option cards, code; see the profile's *Visual devices*,
     `visuals.md` and `components.md`),
   - its word budget, from the profile's *Density*.
5. **Hero screen.** Write the exact first-screen copy now: eyebrow, title,
   one-paragraph standfirst, and the KPI row or the ask. This screen alone
   must pass the profile's *The test*.
6. **Write `STORY.md`** with the thesis, messages with evidence, cut list,
   outline and hero copy.

**Done when** every section maps to a key message or to a question the
reader will ask, the outline has at most six sections, each with one idea
and one visual device, and the hero copy passes *The test* on its own.

## Phase 3: Style guide (alone; with the user in `--style-guide` mode)

Goal: lock the whole visual system before any HTML exists, so every
section is built from one system and nothing is improvised later.

1. Read the chosen guide in `references/style-guides.md` and the quality
   bar in `references/craft.md`. For a brand match or a custom style, build
   the guide with "Defining a custom style" in `style-guides.md`. If
   `frontend-design` is installed, read it now and let it shape the art
   direction: what in this subject the page should feel like. Keep the
   chosen guide's tokens as the base and change only what the direction
   needs.
2. **Write `STYLE.md`**, complete enough that someone else could build the
   page from it:
   - **Art direction**: the visual thesis in one sentence, tied to the
     reader ("calm, expensive paper; numbers as the heroes").
   - **Type**: display, body and mono families with the Google Fonts URL,
     weights, the type scale, tracking, line heights, measure.
   - **Colour**: the full token block for light and dark (copy from the
     guide), with the accent's one job stated.
   - **Layout**: grid, max width, section rhythm, how the hero is composed.
   - **Components**: how this style renders each visual device from the
     outline (KPI, callout, table, diagram, chart, code).
   - **Motion**: the motion profile and the one signature moment.
   - **Imagery**: what images or diagrams appear and where they come from.
   - **Voice**: tone rules from the profile.
   - **Don'ts** for this style.
3. **Style tile.** Copy `assets/template.html` to `.docs/<slug>/style-tile.html`,
   paste the tokens, and fill it with only a type specimen, the palette,
   one KPI row, one callout, one table and one diagram. Render it at
   desktop and phone width, light and dark. Fix contrast or rhythm problems
   here, where they are cheap. In `--style-guide` mode, show it to the
   user and iterate until they approve, then save the guide to
   `.docs/styles/<name>.md`.

**Done when** `STYLE.md` names a value for every token in the template and
the style tile renders cleanly in both themes.

## Phase 4: Build (alone)

Goal: one self-contained HTML file that delivers `STORY.md` in the system
`STYLE.md` defines.

1. Copy `assets/template.html` to `.docs/<slug>/<slug>.html`. Replace the
   token block and font link with `STYLE.md`'s values. Delete the demo
   content; keep the structure, the script and the print styles.
2. Build section by section in outline order, using the markup in
   `components.md`. Use only components the outline calls for; remove the
   rest of the CSS only if size matters.
3. **Hero first** and best. It is the strongest authored moment: the
   thesis, the ask or the KPI row, and the style's signature. It must be
   complete and readable before any script runs.
4. **Diagrams and charts come from `scripts/viz.py`.** Pick the visual in
   `references/visuals.md`, start from its spec in
   `assets/viz-examples.json`, fill it with real labels and numbers from
   the source, and run `python3 <skill>/scripts/viz.py spec.json` to get a
   `<figure>` to paste. Figures read only tokens, so they follow the style
   guide in light, dark and print, and animate on reveal. Hand-draw SVG
   only for what `viz.py` can't express, following
   `references/charts-and-diagrams.md`. No decorative illustrations drawn
   in SVG or CSS; see `craft.md` section 5.
5. **Copy comes from `STORY.md`.** If a section needs a fact you don't
   have, mark it in the page as an open question; never invent it.
6. Add `<meta name="audience" content="<profile id>">` and
   `<meta name="style-guide" content="<style id>">` so the checker knows
   what to test against.
7. Mixed audience: build the audience switcher or the folds the brief
   chose (see `components.md`, "Audience switcher").
8. **Motion and interaction polish.** With `animate` and `choreograph`
   (when installed), decide the hero entrance and the reveals: keep only
   motion that helps reading. With `emil-design-eng`, finish the
   interactive parts: toggle, tabs, folds, copy buttons, focus states.

**Done when** every outline section exists with its visual device and the
page renders without console errors.

## Phase 5: Verify (alone)

Goal: proof that the page is beautiful, correct, and works for the reader.

1. **Static check:**
   `python3 <skill>/scripts/check_doc.py .docs/<slug>/<slug>.html`
   Fix every error. Fix warnings unless you record why one is intended.
2. **Render it:**
   `node <skill>/scripts/shoot.mjs .docs/<slug>/<slug>.html`
   It saves first-screen and full-page shots for desktop and phone, light
   and dark, JavaScript off and reduced motion, plus `print.pdf`, to
   `.docs/<slug>/shots/`, and reports sideways scroll, console errors,
   content hidden without JS and blocks that never reveal. If Playwright
   is missing, use any browser tool you have (preview or browser MCP
   tools). Then **look at the shots yourself**; the script can't judge
   taste:
   - widths 1440 and 390; light and dark; print preview (or
     `emulateMedia print`);
   - no horizontal scroll at 390; no text over images without contrast;
     every diagram readable on a phone (scrolls inside its frame if wide);
   - JavaScript off: all content visible;
   - reduced motion: final states shown immediately;
   - keyboard: TOC, tabs, folds and copy buttons reachable with visible
     focus.
3. **Companion passes** (each only when installed; see "Companion
   skills"): `review-animations` on the motion, `fix-layout-shift` on
   load, `mobile-native` and `break-ui` on the phone render and worst-case
   content, then `design-taste-frontend`'s
   `node <taste>/scripts/copy-lint.mjs <file>` and
   `node <taste>/assets/layout/check.mjs --url <file> --profile <tmp dir> --sizes 1440x900,390x844 --no-stress`.
   Fix real findings. Record findings you reject, with the reason, in
   `REVIEW.md`.
4. **Fact check.** Every number, name and date in the page traces to the
   source listed in `BRIEF.md`. List any that don't and fix or remove them.
5. **Reader test.** Run the profile's *The test*. If you can spawn a
   subagent, give a fresh one only the HTML file and the reader profile,
   ask it to read as that person within their time budget and answer: what
   is the main point, what do they need to do, what made them stop
   reading, how many separate ideas they had to hold, and what they would
   cut. Compare its answer to the thesis and desired action in
   `STORY.md` and `BRIEF.md`. If they differ, the page is wrong, not the
   reader: fix the hero or headlines and test again (one more round at
   most).
6. **Write `REVIEW.md`**: checker output (trimmed), screenshots list,
   fact-check result, reader-test answer versus intent, fixes made, and
   known limits.

**Done when** the checker passes, the screenshots look right in all
modes, every fact traces to a source, and the reader test returns the
thesis and the action.

## Phase 6: Deliver

1. If the brief says publish and an `Artifact` tool exists, publish the
   HTML (follow any page-design guidance that tool asks you to load
   first) and give the link. Otherwise give the absolute file path.
2. The final message: the link or path, the reader and thesis in two lines,
   one hero screenshot when you can show images, and any open questions or
   gaps from `REVIEW.md` at the top.
3. **When the user corrects the result** (content, style, tone), apply the
   fix, then run `learn-taste` if it is installed. Otherwise add the rule
   to `.docs/styles/` or the brief template yourself, so the next document
   starts from it.

## Working alone

After the brief is confirmed, don't wait on the user for routine choices:
make them, and record them in the phase file.

- Missing fact: show it as an open question in the page (the
  "Open questions" component), never as an invented number.
- Ambiguous emphasis: choose what best serves the desired action in
  `BRIEF.md`, and note it in `REVIEW.md`.
- Confidential or sensitive material: leave it out unless the brief says
  it may go in. Never publish without the brief saying so.

## Rules

- One primary reader per document. Everything else is a layer.
- One key idea at a time: one per document, one per section, one visual
  per section. When in doubt, cut (see "Focus").
- Story before style, style before build. Never write HTML before
  `STORY.md` and `STYLE.md` exist.
- The first screen carries the thesis. If the reader stops there, they
  still got the point.
- Every claim has evidence; every number has a reference point (vs. plan,
  vs. last period, vs. target).
- Honest assets: no fake quotes, logos, customers, metrics or people. See
  `craft.md` section 5.
- One self-contained HTML file: inline CSS and JS, fonts from Google Fonts,
  libraries only from cdnjs / jsdelivr / unpkg at pinned versions. It must
  work offline apart from fonts, in light and dark, on a phone, printed,
  and without JavaScript.
- Never call the result "award-winning". The bar is the quality, not the
  claim.
