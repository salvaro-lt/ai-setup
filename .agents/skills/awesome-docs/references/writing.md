# Writing for one reader

The design can only carry what the words decide. Write `STORY.md` with
these rules before any HTML.

## 1. Find the thesis

Ask: *if the reader remembers one sentence, which one makes them do the
desired action in `BRIEF.md`?* That is the thesis.

- Leadership: the answer or the ask, with the number. "Moving billing to
  Stripe saves $310k a year and removes our biggest outage risk; we need a
  yes by 15 January."
- Product: the user problem and the outcome. "New teams abandon setup at
  the invite step; a one-click invite should lift activation from 41% to
  55%."
- Engineering: the design in one line. "We replace the polling worker
  with Postgres LISTEN/NOTIFY and an outbox table, keeping exactly-once
  delivery."
- External: the benefit in their words. "Your reports now load in under a
  second, even for ten years of data."

If you can't write it, you don't understand the material yet. Go back to
the source, or ask the user one question.

## 2. Structure: answer first

Use the Pyramid principle: the answer on top, the supporting messages
under it, the evidence under each message. For a decision document, open
with SCQA in four sentences:

- **Situation**: what the reader already agrees with.
- **Complication**: what changed or what is at stake.
- **Question**: the question that raises (often unstated).
- **Answer**: your recommendation. This becomes the hero.

Reference documents (runbooks, API docs) skip SCQA: the first screen says
what the thing is and where to start.

## 3. Key messages

- Three, at most five. Each is a full sentence with a verb and, wherever
  possible, a number.
- Each one has evidence from the source: a metric, a test result, a quote,
  a diagram, a decision record. No evidence: cut it or label it as an
  assumption.
- Mutually exclusive, collectively exhaustive: together they prove the
  thesis, and they don't overlap.

## 4. Headlines

For leadership, product and external readers, every section headline is
a claim the reader could accept or dispute:

| Label (no) | Claim (yes) |
| --- | --- |
| Background | Churn doubled after the March pricing change |
| Options | Three paths; only one ships before the renewal wave |
| Risks | The main risk is data migration, and a dry run contains it |
| Timeline | Live for all customers in six weeks |

For engineers and ops, clear noun phrases are fine for navigation
("Data model", "Rollback"), but the first sentence under each must still
say the point.

Read only the headlines in order. They should tell the whole story. If
they don't, rewrite them before anything else.

## 5. Translate for the reader

Use the profile's *Vocabulary*. For non-technical readers, translate every
technical item into its effect:

| Source says | Exec reads | Product reads |
| --- | --- | --- |
| p99 latency 1.8s → 240ms | Pages load instantly, even at peak | Search feels instant; fewer drop-offs at step 2 |
| Migrate to Postgres 16 | Cuts database cost 30% | No user change; unblocks the reporting feature |
| Add idempotency keys | No more double charges | Removes the #2 support ticket type |

## 6. Numbers

- Every number has a reference point: vs. plan, vs. last period, vs.
  target, vs. competitor. "41%" means nothing; "41%, down from 55% in Q2"
  means something.
- Round to what the reader needs: $312,480 → $310k for an exec, exact
  for finance.
- Same unit and period throughout. State currency and period once in the
  KPI label.
- Never invent a number. A gap becomes an open question.

## 7. Plain language

- Short sentences (average under 20 words). One idea each.
- Active voice, concrete subjects: "The billing team owns the
  migration", not "Ownership of the migration will be assumed".
- Cut hedges ("might potentially", "it seems that"), intensifiers
  ("very", "extremely") and throat-clearing ("It is worth noting that").
- No filler words from the anti-slop list in `craft.md`.
- Define every acronym on first use, or in the glossary for long docs.
- Bad news early and plainly. Readers trust a document that names its
  own risks.

## 8. The ask

Any document that needs a decision ends (and, for leadership, starts)
with an explicit ask: what decision, by whom, by when, and what happens
if there is no decision. Use the decision box component.

## 9. Self-test before building

- [ ] The thesis fits in one sentence and names the action or outcome.
- [ ] The headlines alone tell the story.
- [ ] Every message has evidence; every number has a reference point.
- [ ] Nothing in the cut list sneaked back in.
- [ ] Word budgets per section match the profile's density.
