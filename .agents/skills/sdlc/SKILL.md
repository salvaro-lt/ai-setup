---
name: sdlc
description: >-
  Use when the user says "sdlc", requests the full development lifecycle,
  or asks to take a feature, a repository-local ticket, or a GitHub issue
  ("sdlc #123", "take the next issue") through implementation to a merged PR.
---

# SDLC

Take one feature from a vague request to a merged PR in five phases. Write
the phase artifacts to `.sdlc/<name>/` and use them to resume the work.

Phase 1 is the only one where you talk to the user. After the user confirms
the intake, do not contact them again until you send the final report: no
questions, no check-ins, no progress updates that wait for a reply. See
"Working alone". Since you cannot ask later, Phase 1 must settle everything
up front.

## Work source: a GitHub issue through Bebras

Use this mode when `.agents/cook.config.md` has `work_source: bebras`, or when
the user asks to take a GitHub issue ("sdlc #123", "take the next issue"). The
issue replaces the user's request and the repository-local ticket. Follow
[references/work-source-bebras.md](references/work-source-bebras.md) for the
commands: claim with `bebras work next --claim`, heartbeat while you work, and
`bebras work done` when the PR is filed. Never claim work outside Bebras.

A person moved the issue to `Ready`, and that is the confirmation Phase 1
normally asks for, so do not wait for a reply in the thread. Where a phase says
to ask the user, ask on the issue instead: comment, then
`bebras work release --blocked`, and stop. The exception is the person who
started this thread: when they asked for this issue and are still there, ask
them once with the question tool, record the answer on the issue, and continue.
If the tool returns no answer, take the blocked path.

What changes in this mode:

- **Setup:** run the preflight, then claim. The claim decides the issue, and
  everything else in Setup follows it. Name the work `<repo>-<n>-<slug>` (for
  example `bebras-107-app-field`) and branch `feat/<repo>-<n>-<slug>` from the
  default branch.
- **Source:** the issue body and its milestone description (outcome, scope,
  acceptance journeys, dependencies) are the request and its acceptance
  criteria. `INTAKE.md` cites the issue URL.
- **Open questions:** anything that would change the result becomes a blocked
  release on the issue, never a guess.
- **PR:** the description contains `Closes <owner>/<repo>#<n>`, so the merge
  closes the issue.
- **Tracking:** `bebras work done <repo>#<n> --claim <id> --pr <url> --json`
  replaces "update the repository-local ticket".
- **New scope:** create a `Backlog` issue with `bebras work create`; never
  widen this PR.

## Setup

1. **Name the work.** Use an existing repository-local ticket ID plus a short
   slug, for example `PW-004-projects-home`. If the request has no ticket,
   use a descriptive slug such as `export-csv`; the intake records its source
   and acceptance criteria. No external tracker or tracker CLI is required.
   Do not create external issues or update tracker states unless the user
   explicitly requests it. Local source references also satisfy tracking
   requirements in downstream skills used by this workflow. In issue mode, the
   issue's number names the work; see "Work source".
2. **Create a worktree.** Every feature starts in its own worktree on a new
   branch from the latest default branch:

   ```sh
   git fetch origin
   git worktree add ../<repo>-<name> -b feature/<name> origin/develop
   ```

   In T3 Code, start the thread in worktree mode instead. Never work on the
   default branch, and never reuse a worktree that has someone else's changes.
3. **Create `.sdlc/<name>/`** at the worktree root. Keep it out of Git by
   adding `.sdlc/` to `.git/info/exclude`, unless the repo already commits
   these artifacts.

### Resuming

If `.sdlc/<name>/` already exists, read every artifact in it and continue
from the first phase whose artifact is missing or incomplete. Do not redo
finished phases unless the user asks.

## Phase 1: Intake (with the user)

Goal: no open question remains that would change the result.

1. **Gather facts yourself.** Read the user's request, the repository-local
   ticket or plan, its dependencies and acceptance criteria, and the code
   it touches. Read the relevant entries in the repository's `LESSONS.md`
   when it exists. Reuse existing planning artifacts instead of creating
   a second backlog. Never ask the user for something you can look up.
2. **Grill the user.** Use the `grilling` skill on the decisions the facts
   leave open: scope, edge cases, UX, data, rollout, what "done" means.
   Give a recommended answer with each question.
3. **Clear future blockers now.** Find out what would stop you later and
   ask about it while the user is still here:
   - **Proof:** how each acceptance criterion can be proven in this
     environment. Check that you can run the app, the tests, and any
     simulator or browser you need.
   - **Access:** credentials, env vars, test accounts, seed data, and
     third-party sandboxes. Check that they work, don't just ask about them.
   - **Risky actions:** migrations, feature flags, config outside the repo,
     anything that touches shared or production systems. Get a yes or no
     for each one.
   - **Fallbacks:** if a criterion can't be proven here, agree on what
     counts as enough proof before merge, such as a fake or a recorded
     fixture. Record any post-merge checks as follow-up.
4. **Write `INTAKE.md`** with these sections:
   - **Source**: repository-local ticket or plan path and ID, when present,
     plus the user's original request. A direct request needs no ticket ID.
   - **Goal**: one or two sentences, from the user's point of view.
   - **Acceptance criteria**: a checklist that can be tested.
   - **Proof and access**: how each criterion will be proven, and the
     access and fallbacks agreed in step 3.
   - **Decisions**: every question asked and the answer given.
   - **Out of scope**
   - **Assumptions**: anything you decided without the user. Keep this
     short.
5. **Confirm and hand off.** Show the user the acceptance criteria and the
   proof plan, and ask them to confirm. Tell them you won't contact them
   again until you report the finished PR.

**Done when** the user has confirmed `INTAKE.md`. Never start Phase 2
without that confirmation. In issue mode, the issue's `Ready` status is that
confirmation; see "Work source".

## Phase 2: Plan (alone)

Goal: decide how to build it and how you will prove it works.

1. Read `INTAKE.md` and explore the code it touches.
2. Use the `codebase-design` skill to design the modules: which modules
   change, what their interfaces are, and where the seams go. Prefer
   existing seams. Use as few new ones as you can.
3. Plan the testing before the code with the `testing` skill. Answer these
   in the plan:
   - Which seam and test tier (unit, database, integration, browser) each
     acceptance criterion is tested at.
   - Which commands prove it (the repo's CI checks, the test runner, running
     the app).
   - **Testing limits.** What you cannot test here: missing credentials,
     third-party services, devices, production-only data. For each limit,
     use the fallback agreed in `INTAKE.md`. If none was agreed, pick the
     strongest proof you can get and record the gap.
4. **UI work goes through `impeccable`.** If the change adds or alters any
   screen, component, state or copy the user sees, run the `impeccable`
   skill: its `shape` command for a new surface or flow, otherwise note
   which command (`polish`, `layout`, `harden`, `clarify`, `adapt`…) Phase 4
   will run on which route. Record the surface's mode (usually Operate) and
   the design decisions in the plan.
5. **Plan proof for changed boundaries.** Add the relevant cases to the test
   plan so they carry through to the spec, evidence, and review briefs:
   - For changes to access, sensitive data, or external inputs or outputs,
     name the boundary, the data or action it protects, and the server-side
     control. Plan both an allowed case and a rejected case through the
     affected entry point. For object access, include a caller from another
     team or project where that boundary applies, and check for disclosure
     or writes on rejection. Use the `auth` and `postgres` skills where they
     apply.
   - For schema changes, use the `postgres` skill. Plan how to test the
     upgrade with representative existing rows in a disposable database.
     Check the data after migration and whether the previous release still
     works on the new schema where app rollback depends on it. Record the
     rollout order and any irreversible steps in the risks.
6. **Write `PLAN.md`** with these sections: approach, modules and
   interfaces, implementation steps, UI design (from step 4, or "no UI
   change"), test plan, testing limits, and risks. For each implementation
   step, record its prerequisites, acceptance criteria, owned files or
   directories, and focused checks. Identify which steps can run together
   after their prerequisites land.

**Done when** every acceptance criterion maps to a step and to a test.

## Phase 3: Spec (alone)

Goal: one document a reviewer can check the PR against.

Follow the `to-spec` template and rules for content, with these overrides:

- Base the spec on `INTAKE.md` and `PLAN.md`, not on a new interview.
- Do not check the seams with the user. They were settled in Phase 2.
- Write the spec to `.sdlc/<name>/SPEC.md`. Do not publish it externally
  unless the user asked for that.

**Done when** each acceptance criterion in `INTAKE.md` appears in the spec's
user stories or testing decisions, and nothing in the spec contradicts the
intake. If you find a contradiction, the intake wins. Fix the spec.

## Phase 4: Implement

Goal: working code, with evidence for every change.

1. Work through the steps in `PLAN.md` in dependency order. Use parallel
   implementation agents for independent steps as described below. Make
   small commits.
2. For each behavior, write the test first when the repo has a test setup.
   Watch it fail for the reason the test targets, then make it pass. Follow
   the `testing` skill's rules. Wait for states and own the test's data.
   Never raise timeouts or retries to make a test pass.
3. Run the checks the repo's CI runs: typecheck, lint, tests. Iterate with
   focused test commands and run the full suite once at the end
   (`pnpm ci:test` and `pnpm ci:e2e` where the repo has them), as the `testing`
   skill describes. Never run several full suites in parallel.
4. For UI or runtime behavior, run the app and look at the result. Passing
   mocked tests do not prove the user experience works.
   **Every UI change uses the `impeccable` skill**, every time, however small:
   run its context step, follow its craft floor while editing (shadcn/ui
   only, theme tokens, light and dark), finish with its `polish` pass and its
   detector on the changed files, and look at the rendered result at desktop
   and phone widths. Put the screenshots and the detector result in
   `EVIDENCE.md`.
5. If the code has to differ from the plan, update `PLAN.md` or `SPEC.md`
   first, and add a line saying why.
6. **Write `EVIDENCE.md`** with one entry per acceptance criterion and any
   boundary or migration checks from `PLAN.md` alongside the criterion they
   support. Record the checked revision, relevant environment and fixture,
   command or observation, and result. Redact secrets. Phase 5 copies this
   into the PR, so write it in the shape "PR evidence" asks for.

**Done when** every acceptance criterion has verified evidence and all
applicable CI checks pass locally. If a criterion or check remains blocked
after diagnosis, record the gap and continue under `full-stop`.

### Parallel implementation

When two or more steps are ready and can be implemented and tested
independently, dispatch them concurrently. Settle shared interfaces first.
Give each agent exclusive write ownership and isolate mutable test state.
Keep steps with overlapping edits or unresolved dependencies sequential.
If isolation or delegation is unavailable, implement those steps yourself.

- Start each implementer from the same committed feature revision for that
  batch. In T3 Code, use `delegate_task` with `isolation: "worktree"`. Elsewhere,
  use the harness's isolated subagent worktrees.
- Give each agent its scope, relevant excerpts from `INTAKE.md`, `PLAN.md`,
  and `SPEC.md`, and the focused checks to run. The phase artifacts may be
  ignored by Git, so include the needed context in the brief. Tell agents to
  commit in their own worktree and return commit SHAs, checks and results,
  and blockers. The coordinator owns the phase artifacts, integration,
  and all pushes and PR actions.
- Review each returned diff and check result before applying its commits.
  Run the affected checks on the integrated branch and resolve interactions
  there. Record integrated commits and blocked steps in `PLAN.md` for resume.
  Run the full suite on the combined change before handing it to the Phase 5
  reviewers.

### Repeated failures

If two consecutive fixes leave the same symptom, or a focused test passes
while the real path still fails, pause edits and use `diagnosing-bugs`.
Reproduce the original failure through the affected entry point. Record the
revision, input, command and result, and what each attempt changed in
`EVIDENCE.md` so a resume starts from the same observations. Before another
edit, identify a different cause to test and an observation that would
distinguish it. Make sure the check fails for the original symptom, then
rerun it on the fix. If you cannot reproduce the failure or find a useful
next probe, record the gap and continue independent work. Apply the same
rule to failures found during review or CI.

## Phase 5: Ship (alone)

Use the `full-send` skill to take the branch to a merged PR. Running `sdlc`
gives the same permission as "full send". If the user asked you to stop
before merging or a proof, review, or merge gate remains blocked, use
`full-stop` instead. The review and evidence rules below apply in either
mode.

- Phase 4 already covers full-send's "Finish the change" and "Prove it"
  steps. In place of its "Get feedback" step, run the two reviews in
  "Review" below. Then continue from "File the PR".
- The PR description must include the evidence. See "PR evidence" below.
  This replaces full-send's one-line proof note.
- For a UI change, the PR evidence includes the screenshots (desktop and
  phone, light and dark where it differs) and the `impeccable` detector
  result.
- After the pre-PR rebase and after each later rebase or fix, compare the
  candidate with the revision recorded in `EVIDENCE.md` and the diff recorded
  in `REVIEW.md`. Keep results whose tested inputs, environment, and reviewed
  scope still apply. Rerun checks affected by changes to behavior,
  dependencies, migrations, fixtures, or test configuration and refresh
  the affected review within the review rules below. Record the verified
  revision and update the PR evidence. Before merging, verify that the PR
  head is the verified revision and that its required checks and reviews
  satisfy the merge gate.
- Update the repository-local ticket with the PR link, review outcome,
  evidence and actual merge/deployment status. If no ticket exists, record
  these in `EVIDENCE.md` and the final report. In issue mode, `bebras work
  done` and the PR's `Closes` line record this; see "Work source". A merged PR
  is not proof of deployment; record a release only after observing the target
  environment.

**Done when** the PR is merged (or handed off under `full-stop`), reusable
learnings are recorded as described below, and you have sent the final
report from `full-send`, with a link to `.sdlc/<name>/`.

### Review

Commit all of the work first. Record the merge-base and head SHA in
`REVIEW.md` so both reviewers see the same diff. Give both the relevant
boundary and migration risks from `PLAN.md`. Start two reviews at the same
time, each in its own agent with a fresh context. Neither agent sees your
conversation.

1. **`sol-loop`**: GPT Sol reviews for bugs. Follow the `sol-loop` skill.
   Its reviewer runs as a separate delegate (`delegate_task` in T3 Code,
   a native Sol subagent elsewhere). In the brief, take the intent and
   out-of-scope from `INTAKE.md`.
2. **`code-review`**: checks the code against the repo's standards and
   the spec. Start a separate read-only agent that follows the
   `code-review` skill, with:
   - **Fixed point:** the merge-base with the PR's base branch, the same
     base Sol gets.
   - **Spec:** `.sdlc/<name>/SPEC.md`. Do not let it look elsewhere for a
     spec or ask the user for one.

   Tell it not to edit, commit, push, or comment.

Finish integrating the implementation agents' work before review starts.
Keep the reviewed diff fixed while either reviewer is running. When both
report back:

- Check each finding yourself, using the rules in sol-loop's "Answer
  findings". Fix the findings that are real with the smallest change, and
  prove each fix before the next round.
- Use sol-loop's later rounds for affected bug review, within its budget.
  Run a focused `code-review` follow-up when a fix or rebase makes a standards
  or spec conclusion stale. Keep the existing review for unaffected scope.
- Record every finding in `.sdlc/<name>/REVIEW.md`, with the reviewer,
  severity, and outcome (fixed, declined with a reason, or disputed).
  Before marking a blocker fixed, verify the original scenario on the fix
  and check other in-scope callers that can reach the same cause. Link the
  fix commit and proof. If coverage of the blocker is still incomplete,
  record what remains open. Apply this to blockers from PR babysitting too.

These replace the steps in `sol-loop` and `code-review` that ask the user:

- If a finding is still disputed after two replies, decide it yourself
  and record both sides. If the disputed finding is a blocker, do not
  merge. Leave the PR open, as in `full-stop`.
- If Sol is unavailable, do not swap in another model. Finish with
  `code-review` alone, note it in the report, and do not merge.
- Running `sdlc` counts as permission to push once the reviews end.

In the PR description, add the sol-loop line (`Reviewed with sol-loop:
...`) and one line for code-review: findings per axis and how each was
resolved.

### PR evidence

Write the description with the `file-pr` skill: a short problem and
solution first. Then add an `## Evidence` section built from `EVIDENCE.md`,
before the line that credits the model:

```md
## Evidence

Source: <repository-local ticket or plan path and ID, the issue URL, or the user's request>

| Acceptance criterion | Proof | Result |
| --- | --- | --- |
| Export button downloads a CSV | `ExportButton.test.tsx` "downloads csv"; ran app, screenshot below | ✅ |
| Empty table shows a message | `export.test.ts` "empty state" | ✅ |

**Checks run locally:** `pnpm typecheck`, `pnpm lint`, `pnpm test` (all passed)

<details><summary>Test output</summary>

<trimmed output>

</details>

<screenshots, when the change is visible>
```

- One row per acceptance criterion in `INTAKE.md`. Do not leave any out.
- Inspect the check output or observation yourself. On resume, use recorded
  results only when their revision, inputs, and environment still support the
  claim. Mark missing or stale proof ⚠️ until you can verify it.
- Trim the output to the lines that show the result. Redact secrets and
  private data.
- Attach screenshots for UI changes when you can upload them. Otherwise
  name the screenshot files in the table.
- If a criterion is not fully proven, mark it ⚠️ and say what is missing
  and why. Do not merge while any row is ⚠️. Use the `full-stop` behavior
  for that PR.
- When a review fix changes behavior, update the table and the output
  before you push, so the description always matches the latest commit.

### Capture lessons

At the end of shipping, before merge or handoff, review the plan, evidence,
review findings, and CI fixes for reusable lessons. Add each verified lesson
to the repository-root `LESSONS.md` in the same PR. State when it applies,
what to do next time, and what demonstrated it. Update a matching entry
when one exists. Keep routine progress, unverified conclusions, and private
data out of the file. If nothing reusable surfaced, leave the file as it is.
If this changes the PR head, confirm the merge gate on that head.

## Working alone

After Phase 1 confirmation, do not message or ask the user anything until
the final report. This overrides "Asking the user" in `full-send`.

- Make every decision yourself with sensible defaults, and record it in
  the artifact for that phase.
- If you are blocked, take the safe path and keep going where you can:
  - Never take a risky action the user did not approve in `INTAKE.md`.
    Deleting data, touching production, and changing things outside the
    repo count as risky.
  - If you can't prove a criterion, or the merge gate can't pass, finish
    everything else. Leave the PR open and unmerged, with the gaps marked
    ⚠️ in the evidence table.
  - If the goal turns out to be ambiguous, choose the reading that best
    fits `INTAKE.md` and list it as a decision in the report.
- In issue mode, never leave a claim to go stale. Before the final report the
  claim must have ended: `bebras work done` with the PR, or `bebras work
  release` (with `--blocked` when a person has to unblock it).
- Put every blocker and open question at the top of the final report, with
  your recommendation for each.
- Harness approval prompts are outside your control. If one appears, it is
  not a question from you.

## Rules

- Write each artifact before you start the next phase. If an artifact and
  your memory disagree, trust the artifact.
- Any UI work, in any phase or outside `sdlc`, uses the `impeccable` skill.
- Any test work, in any phase, follows the `testing` skill.
- Keep scope to `INTAKE.md`. If you find something unrelated, note it in the
  final report. Do not fix it.
