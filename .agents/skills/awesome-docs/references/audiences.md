# Audience profiles

Each profile answers the same twelve questions, so you can compare them and
blend two when the user picks a mixed audience. Read the profile the user
picked in full before Phase 2. Never write for "everyone": if the user
names several roles, pick a **primary** reader (the one who must act) and
treat the others as secondary layers (an appendix, a "for engineers" fold).

The twelve fields:

- **They decide**: the action the document should make them take.
- **Time budget**: how long they will really spend.
- **Reading mode**: how their eyes move through the page.
- **They care about** / **They ignore**
- **Vocabulary**: words to use, words to translate.
- **Spine**: the section order that works for them.
- **Visual devices**: what carries the message better than prose.
- **Density**: words per screen, numbers per screen.
- **Tone**
- **Style guide**: the recommended guide id from `style-guides.md`.
- **Kill list**: what makes this reader stop reading.
- **The test**: one check you run in Phase 6.

---

## 1. CEO / Founder / Executive (`exec`)

- **They decide**: go / no-go, fund / don't, which option, who owns it.
- **Time budget**: 90 seconds on the first screen, 5 minutes if hooked.
- **Reading mode**: the first screen, then the bold lines, then the numbers.
  They read the top of every section and skip the rest.
- **They care about**: outcome, money, risk, time, competitive position,
  what you need from them, what happens if they do nothing.
- **They ignore**: how it works, implementation detail, process, jargon,
  history of how you got here.
- **Vocabulary**: revenue, cost, margin, customers, risk, weeks, quarter,
  owner. Translate every technical term into its business effect
  ("migrate to Postgres 16" → "cut database cost 30% and remove the outage
  risk from March").
- **Spine** (Pyramid / SCQA, answer first):
  1. The ask or the answer, in one sentence, on the first screen.
  2. Three numbers that prove it (KPI row).
  3. Why now (the cost of waiting).
  4. Options considered, with the recommended one marked (2-3 cards).
  5. Risks and how they are contained (a short risk table: risk, likelihood,
     impact, mitigation).
  6. Timeline and owner (a 3-5 milestone strip).
  7. The decision needed, restated, with a deadline.
  8. Appendix fold: detail for whoever they forward it to.
- **Visual devices**: KPI tiles with deltas, one strong chart (before /
  after, trend with a target line), option cards, a milestone strip, a
  decision box.
- **Density**: low. At most 60 words and 3 numbers per screen. Every
  heading is a full-sentence claim, not a label ("We lose $40k a month to
  churn in onboarding", not "Churn analysis").
- **Tone**: calm, confident, direct. No hedging, no hype. Bad news early.
- **Style guide**: `editorial` (alt: `data`).
- **Kill list**: an introduction before the point, acronyms, more than one
  "ask", screenshots of code, walls of bullets, adjectives without numbers.
- **The test**: cover everything below the first screen. Can they say the
  ask, the cost and the deadline? If not, rewrite the first screen.

## 2. Board / Investors (`board`)

- **They decide**: confidence in the team, support a strategic bet,
  approve budget.
- **Time budget**: read before the meeting, 10 minutes, often on a phone or
  tablet. Printed sometimes.
- **Reading mode**: skims headings for trajectory, studies charts.
- **They care about**: trajectory against plan, market, moat, capital
  efficiency, key risks, governance, team.
- **They ignore**: product detail, operational noise.
- **Vocabulary**: ARR, burn, runway, CAC/LTV, retention cohorts, TAM,
  milestones vs. plan. Always show the comparison (vs. plan, vs. last
  quarter).
- **Spine**: headline (one line on the state of the business) → scorecard
  vs. plan → what went well → what didn't and why → strategic question for
  the board → plan for next period → appendix.
- **Visual devices**: scorecard table with on/off-track markers, trend lines
  with plan overlay, cohort chart, a single strategic 2x2.
- **Density**: medium. Numbers do the talking.
- **Tone**: candid, measured. Owning misses builds trust.
- **Style guide**: `data` (alt: `editorial`).
- **Kill list**: vanity metrics, missing comparisons, hiding misses at the
  bottom.
- **The test**: is every number shown against a reference (plan, prior
  period, benchmark)?

## 3. Product owner / Product manager (`product`)

- **They decide**: scope, priority, sequencing, trade-offs, what ships.
- **Time budget**: 10-20 minutes, will come back to it.
- **Reading mode**: reads the problem and the user stories carefully, scans
  the rest, returns to look things up.
- **They care about**: the user problem, user outcomes, scope and
  out-of-scope, trade-offs, dependencies, dates, success metrics, open
  questions.
- **They ignore**: implementation internals unless they change scope or
  dates.
- **Vocabulary**: user, job-to-be-done, outcome, metric, MVP, scope,
  dependency, milestone, acceptance criteria.
- **Spine**: problem and who has it (with evidence) → goal and success
  metrics → the proposal (user journey, before → after) → scope / out of
  scope → trade-offs and alternatives → dependencies and risks → rollout
  plan → open questions with owners.
- **Visual devices**: user journey strip, before/after comparison,
  scope table (in / out / later), a dependency diagram, a now-next-later
  roadmap, metric cards with targets, a decision log.
- **Density**: medium. Tables and lists over paragraphs.
- **Tone**: clear, user-centred, honest about trade-offs.
- **Style guide**: `product` (alt: `editorial`).
- **Kill list**: solutions without a problem, no metrics, unclear scope,
  architecture diagrams as the main content.
- **The test**: can they write the ticket titles and the success metric
  from this document alone?

## 4. Engineers / Technical team (`engineering`)

- **They decide**: how to build, whether the design is sound, what to
  review, how to operate it.
- **Time budget**: as long as it takes, but they hate wasted time. Reads
  on a wide screen next to the code.
- **Reading mode**: reads the overview, jumps via the table of contents,
  copies code, comes back as reference.
- **They care about**: the architecture, interfaces and contracts, data
  flow, failure modes, edge cases, performance, security, how to run and
  test it, what was rejected and why.
- **They ignore**: marketing, business framing beyond one paragraph of
  context.
- **Vocabulary**: precise and technical. Name the real modules, endpoints,
  tables and flags. Define project-specific terms once in a glossary.
- **Spine** (design doc / RFC shape): context and goals / non-goals →
  architecture overview (one diagram) → components and interfaces → data
  model → key flows (sequence) → failure modes and edge cases → security
  and performance → alternatives considered → rollout / migration → testing
  → open questions → glossary.
- **Visual devices**: architecture diagram (inline SVG, boxes and arrows
  with real names), sequence diagram, data model table, API tables
  (method, path, auth, request, response), annotated code blocks with copy
  buttons, a "gotchas" callout.
- **Density**: high is fine, as long as it is scannable: short paragraphs,
  real code, tables.
- **Tone**: precise, neutral, no hype. "Fast" must be a number.
- **Style guide**: `technical` (alt: `swiss`).
- **Kill list**: vague words ("seamless", "robust"), diagrams with generic
  labels ("Service A"), missing failure modes, no alternatives.
- **The test**: could a new engineer implement or debug this from the
  document without asking the author a question?

## 5. Architect / Tech lead / CTO (`architect`)

- **They decide**: approve the design, accept the risk, set standards.
- **Time budget**: 15 minutes for the overview, deep dives on demand.
- **Reading mode**: overview diagram first, then trade-offs and risks.
- **They care about**: system boundaries, coupling, scalability, cost of
  ownership, security posture, migration path, reversibility, standards
  compliance, team impact.
- **Spine**: one-paragraph summary and recommendation → context diagram →
  key decisions (ADR style: decision, options, consequences) → quality
  attributes (perf, availability, security, cost) with targets → risks and
  reversibility → migration plan → deep-dive folds.
- **Visual devices**: C4-style context and container diagrams, a decision
  matrix scored against criteria, quality-attribute table with targets,
  migration phases.
- **Density**: medium-high.
- **Tone**: rigorous, opinionated with reasons.
- **Style guide**: `technical` (alt: `swiss`).
- **Kill list**: decisions without alternatives, no cost or reversibility
  view.
- **The test**: is every major decision shown with the options it beat and
  the consequence it accepts?

## 6. Security / Compliance / Legal (`risk`)

- **They decide**: approve, approve with conditions, block.
- **Time budget**: thorough, checklist-driven.
- **Reading mode**: hunts for data flows, trust boundaries and controls.
- **They care about**: what data, where it flows, who can access it, threat
  model, controls, residual risk, regulatory mapping (GDPR, SOC 2, ISO
  27001, HIPAA), audit trail, incident response.
- **Spine**: scope and data classification → data-flow diagram with trust
  boundaries → threats and controls table → residual risks and owners →
  compliance mapping → monitoring and incident response → sign-off box.
- **Visual devices**: data-flow diagram with marked boundaries, a
  threat / control matrix, RACI table, compliance checklist with status.
- **Density**: high, exhaustive, referenced.
- **Tone**: factual, exact, no softening.
- **Style guide**: `swiss` (alt: `technical`).
- **Kill list**: "secure by design" without controls, missing data
  inventory, unowned risks.
- **The test**: can every data element be traced from entry to storage to
  deletion?

## 7. Operations / SRE / Support (`ops`)

- **They decide**: how to run it, when to page, how to fix it at 3am.
- **Time budget**: seconds, under stress. Reads on a laptop during an
  incident.
- **Reading mode**: search, jump, copy the command.
- **They care about**: symptoms → cause → fix, commands, dashboards, alerts,
  escalation, rollback.
- **Spine** (runbook): what this is in two lines → health checks and
  dashboards → alerts and what each means → procedures (numbered, copyable
  commands) → rollback → escalation contacts → known issues.
- **Visual devices**: symptom → action decision tree, numbered steps with
  copy buttons, status tables, a big rollback box.
- **Density**: terse. Imperative sentences.
- **Tone**: calm, imperative, zero ambiguity.
- **Style guide**: `technical` (alt: `swiss`).
- **Kill list**: prose before commands, steps that depend on unstated
  context.
- **The test**: can someone who has never seen the system follow the
  rollback procedure without asking?

## 8. Sales / Customer success / Partners (`sales`)

- **They decide**: how to pitch it, which customers to tell, how to answer
  objections.
- **Time budget**: 5 minutes, then reused in calls.
- **Reading mode**: wants lines they can say out loud.
- **They care about**: what's new in customer words, who it's for, the
  value, proof (quotes, numbers), objections and answers, pricing and
  availability, what not to promise.
- **Spine**: the one-liner → who it's for → three benefits with proof →
  demo story (before / after) → objection handling → availability, pricing,
  limits → FAQ.
- **Visual devices**: benefit cards, customer quote blocks, before/after,
  an objection / answer table, a "say this / not this" panel.
- **Density**: low-medium.
- **Tone**: confident, customer-centred, no internal jargon.
- **Style guide**: `launch` (alt: `product`).
- **Kill list**: internal code names, roadmap promises, features without
  benefits.
- **The test**: could they explain the value in one sentence on a call
  after reading only the first screen?

## 9. Customers / End users (`customer`)

- **They decide**: adopt, upgrade, trust.
- **Time budget**: under 2 minutes unless it's a guide.
- **Reading mode**: scan for "what does this mean for me".
- **They care about**: what changes for them, why it's better, what they
  need to do, when, and where to get help.
- **Spine**: what's new in one line → why it matters to you → how it works
  (3 steps with visuals) → what you need to do → FAQ → help.
- **Visual devices**: big product screenshots or illustrations, 3-step
  strip, short FAQ accordion.
- **Density**: low.
- **Tone**: warm, plain, second person.
- **Style guide**: `launch` (alt: `product`).
- **Kill list**: internal language, blame, legalese in the body.
- **The test**: does a non-expert know exactly what to do next?

## 10. New hire / Onboarding (`onboarding`)

- **They decide**: where to start, who to ask.
- **Time budget**: an hour, spread over days.
- **Reading mode**: linear the first time, reference afterwards.
- **They care about**: the big picture, the map of the system and people,
  the first tasks, conventions, where things live, glossary.
- **Spine**: welcome and the mission in one paragraph → the map (system or
  org diagram) → how work flows → first week checklist → conventions →
  who to ask for what → glossary.
- **Visual devices**: a map diagram, a checklist with progress, people /
  ownership table, glossary cards.
- **Density**: medium, generous whitespace.
- **Tone**: welcoming, concrete.
- **Style guide**: `product` (alt: `technical`).
- **Kill list**: assumed context, undefined acronyms.
- **The test**: does every acronym have a definition, and does the first
  task have a link?

## 11. Finance / CFO / Procurement (`finance`)

- **They decide**: budget approval, vendor choice, cost controls.
- **Spine**: cost summary → total cost of ownership (one-off vs.
  recurring) → ROI and payback period → assumptions and sensitivity →
  alternatives with costs → contract terms and risks.
- **Visual devices**: cost tables, a waterfall or stacked bar, a
  sensitivity table, payback chart.
- **Tone**: exact, assumptions explicit.
- **Style guide**: `swiss` (alt: `data`).
- **Kill list**: unstated assumptions, mixed currencies or periods.
- **The test**: can they rebuild the total from the numbers shown?

## 12. Design / UX (`design`)

- **They decide**: the experience direction, consistency with the system.
- **Spine**: user problem and research → principles → flows → screens and
  states (empty, loading, error) → components used → accessibility →
  open questions.
- **Visual devices**: large screenshots or mockups, flow diagrams, state
  grids, component specs.
- **Style guide**: `launch` (alt: `product`); let the work be the hero.
- **Kill list**: low-resolution images, missing states.
- **The test**: is every state of every screen shown?

---

## Mixed audiences

When the user picks several roles:

1. Ask which one must **act** on the document. That is the primary reader;
   their spine and art direction win.
2. Add secondary readers as layers, never as interleaved sentences:
   - an **audience switcher** (tabs or a segmented control at the top that
     shows "Executive summary / Product view / Technical detail"; all views
     share one design system), or
   - **progressive disclosure**: the exec layer on top, `<details>` folds
     labelled "For engineers: …" further down, or
   - an **appendix** per secondary reader.
3. Never raise the density of the primary layer to serve a secondary one.

## Custom roles

If the user names a role not listed (a regulator, a school board, a
journalist), build a profile with the twelve fields above in `BRIEF.md`
before writing. Ask the user only the fields you cannot infer.
