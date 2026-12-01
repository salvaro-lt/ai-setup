---
name: council
description: Trigger this if the user says 'council'.
---

# Council

Before an audit, address outstanding PR comments, fix known issues, and run
`pnpm verify:fast` (plus relevant DB/browser checks). Give council the updated
implementation; do not defer known fixes until reviews return. If the user wants
to discard the implementation and explore new ideas, skip fixes to code being
replaced.

Bring in up to three delegates to help with the user's request, usually for
review or feedback. Use one strong model from each of different providers, at
high reasoning effort. If the user's instructions name council members, use
those. Otherwise pick the latest flagship model from each provider, for example
Claude Opus, GPT Sol, and Gemini Pro.

In T3 Code, use `orchestrator_capabilities` to resolve the models, then
`delegate_task` to start one delegate per model in parallel. Elsewhere, use the
harness's subagent tools. If you cannot reach the requested providers, or a
named member is unavailable, report it instead of substituting.

Give each delegate the request, the behavioral contract/spec, and relevant
context. Keep review delegates read-only. Instruct reviewers to report **only**:

1. **Correctness, data-loss, or security bugs** (including missing permission/RLS/module-gating checks)
2. **Contract or scope violations** (missed call sites, disabled-module leaks, unmigrated saved views/data)
3. **Missing verification** (untested failure paths or unverified live UI states)

Explicitly tell reviewers **not** to suggest stylistic refactors, speculative
abstractions, or scope expansion. Do **not** ask for numeric `/10` scores or
chase a target score (such as 9/10) unless the user explicitly asks for numeric
scores.

## Round Cap

- Default: **1 review round**. Fix real blocking findings, re-verify locally, and stop.
- Only run a **2nd (final) recheck round** if Round 1 uncovered a concrete
  correctness, data-loss, or security bug whose fix touched non-trivial logic.
- Never run 3+ review rounds unless the user explicitly requests another round.

If the work ends in a pull request, summarize the review in the PR description
before the model and harness line at the end:

```markdown
## Council review

Rounds: 1

- **Claude Opus:** No blocking issues (or list concrete findings fixed)
- **GPT Sol:** Fixed `<finding>` in `<file>`
- **Gemini Pro:** No blocking issues
```

If the user explicitly requested numeric scores, include the score table instead.
If the PR is open, edit the description; do not post a comment for this.
If there is no PR, put the summary in the final reply only.
