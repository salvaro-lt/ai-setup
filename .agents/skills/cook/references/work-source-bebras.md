# Work source: Bebras (GitHub Projects)

Use this mode when `.agents/cook.config.md` contains `work_source: bebras`. The
work queue is the repository's GitHub Project, served by Bebras. `ROADMAP.md`
is no longer the queue. `PRODUCT.md` and `DESIGN.md` remain the blueprint.

Contract: `bebras work` in salvaro-lt/bebras (issue #95, milestone M21). Every
command is called with `--json`. Read `ok`, `data` and `error.code/message/fix`.
Never parse human output.

## Unit of work

One **issue** is one unit of work and one PR. Its milestone is context, not the
unit. The issue body (goal, acceptance criteria, out of scope) and the milestone
description (outcome, scope, acceptance journeys, dependencies) together replace
the `ROADMAP.md` milestone section.

## Coordinator loop

1. **Preflight** (Phase 3.0 still applies: fetch, prune, CI and `dev` health).
   Then check that `bebras whoami --json` and `bebras work --help` work. If
   `bebras work` is missing, stop. Tell the user that Bebras M21 is required, and
   do not fall back to `ROADMAP.md`.
   Then run `bebras machine status --json`. This machine must be registered and
   approved by the founder before it can claim work. If `error.code` is
   `machine_not_registered`, run `bebras machine register --json` (name from
   `BEBRAS_MACHINE` or the short hostname), then stop and ask the founder to
   approve it in Bebras. If it is `machine_not_approved`, stop and ask for
   approval. Never work around it.
2. **Pick.** Run `bebras work next --claim --agent "<this T3 thread link>" --json`.
   - `data: null` means the queue is empty. Report it and stop.
   - Otherwise, `data.claim.id` and `data.item` describe the claimed work. Bebras
     has already moved it to `In Progress`, filled `Agent` and `Machine`, and
     commented on the issue.
3. **Parallelism.** Up to 2 claims at once, but only when the two items cannot
   overlap (files, locked shells, sequential migrations). The milestone and the
   issue text decide this. If in doubt, run them one at a time. Claim the next
   item only after dispatching the previous one. Bebras also enforces
   limits per repository and per machine; when a claim is refused for a limit,
   `data` is `null` with a `reason`. Report it and wait, do not retry in a loop.
4. **Dispatch** each claimed item via `delegate_task` (`isolation: "worktree"`).
   Pass the issue URL, `data.item.body`, `data.item.milestone.description`,
   `data.claim.id`, and the files listed in Phase 3.1. End the coordinator turn.
5. **Merge and verify** as in Phase 3.3. The agent merges (squash) only when
   both gates pass: CI is green on the latest head with no required check
   pending, and an independent review round (a fresh reviewer, not the author)
   leaves no unresolved important findings and no GitHub "changes requested".
   The PR body must contain `Closes <owner>/<repo>#<n>`; after the merge, check
   that the issue closed and the project item is `Done`. With red CI or an open
   blocking finding, do not merge: fix it or comment on the PR.
6. **Checkpoint** every `checkpoint_every` merged items, as in Phase 3.3 step 4.

## Inside the worker

- Branch `feat/<repo>-<n>-<slug>`. Open the draft PR with
  `Closes <owner>/<repo>#<n>` in the body.
- **Heartbeat** with `bebras work heartbeat <repo>#<n> --claim <id> --json` at
  least every `data.claim.heartbeatEverySec`: before long test runs, after each
  verification layer, and before the review round.
- `error.code == "claim_expired"` means the claim is gone. Stop immediately: do
  not push, comment on the PR that the work was released, and end with the
  standard final line.
- **Blocked** (a missing secret, an undecided product question, an external
  account): run `bebras work release <repo>#<n> --claim <id> --reason "<what>" --blocked "<question or missing thing>" --json`
  and end. Never guess past a blocker.
- **Done.** After the PR is ready for review (Phase 3.2 step 7), run
  `bebras work done <repo>#<n> --claim <id> --pr <url> --json`. Do not edit
  `ROADMAP.md` checkboxes in this mode.

## New or changed work

New scope found while working, follow-ups or bugs are created with
`bebras work create --repo <repo> --milestone "<existing title>" --priority <P0-P3> --title "<outcome>" --body-file <spec.md> --status Backlog --json`.
Never create a milestone. If no existing milestone fits, comment on the current
issue and propose one; the founder creates milestones. Only a person moves work
to `Ready` unless the repo adapter allows otherwise.
